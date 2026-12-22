"""Drives a robot program over many fields in Gazebo and writes the results down.

    bash scripts/robot.sh try-fields [--program robot|new|old] [--fields N] [--first SEED] [--level N ...] [--workers N]
                                     [--robot "NAME=VALUE ..."] [--name FOLDER]

  robot   the competition robot (robot_programs/competition_robot) on a simulated robot with its measured wheel size,
          wheel distance and gyro error                                                        (used if you say nothing)
  new     the same program with the values of the normal simulated robot
  old     LineFollowerV2, to compare
--robot makes the robot different from what the program believes, see sim_start.py: "SENSOR_AHEAD=80 yaw=1.03 sonar_ms=30"

  maze    robot_programs/competition_robot_maze (phase 7), use it with --parts M or W
  full    robot_programs/competition_robot_full, the whole mission; add --robot "BASKET=1" for the basket. --level 1 --parts basket: pick up and deliver

The parts of a field:
  A  from the start to the roadblock      B  from the maze exit to the finish
The results go to robot_programs/phase6_line_and_gaps/results/.
"""
import argparse
import csv
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "robox_testing")]
from competition_arena import build, layout  # noqa: E402
from competition_arena.make_arena import make  # noqa: E402

PROGRAMS = {"robot": (HERE / "sim_start.py", (str(ROOT / "robot_programs" / "competition_robot" / "main.py"),)),
            "maze": (HERE / "sim_start.py", (str(ROOT / "robot_programs" / "competition_robot_maze" / "main.py"),)),
            "full": (HERE / "sim_start.py", (os.environ.get("ROBOX_FULL", str(ROOT / "robot_programs" / "competition_robot_full")) + "/main.py",)),
            "new": (HERE / "sim_start.py", (str(HERE / "run_me.py"),)),
            "old": (ROOT / "scripts" / "follow_line_v2.py", ("120",))}
# the simulated robot gets the values that were measured on the real one; the gyro then reads 91.36 for 90 degrees
REAL = {"robot": ("wheel.diameter=58.79 wheel.track=149.98", "yaw=1.01513")}
REAL["maze"] = REAL["full"] = REAL["robot"]


def corners(x, y, yaw, front=0.1457, back=-0.0469, half=0.0952):
    c, s = math.cos(yaw), math.sin(yaw)
    return [(x + c * a - s * b, y + s * a + c * b) for a, b in ((front, half), (front, -half), (back, -half), (back, half))]


def overlap(p, q):
    """Do two convex shapes overlap? (separating axis)"""
    for shape in (p, q):
        for (ax, ay), (bx, by) in zip(shape, shape[1:] + shape[:1]):
            nx, ny = by - ay, ax - bx
            a, b = [nx * x + ny * y for x, y in p], [nx * x + ny * y for x, y in q]
            if max(a) <= min(b) or max(b) <= min(a):
                return False
    return True


def box_corners(b):
    c, s, l, w = math.cos(b["yaw"]), math.sin(b["yaw"]), b["size"][0] / 2, b["size"][1] / 2
    return [(b["x"] + c * i - s * j, b["y"] + s * i + c * j) for i, j in ((l, w), (l, -w), (-l, -w), (-l, w))]


def where(info, pose):
    """The true place seen from the nearest maze cell or junction, in the direction that the robot points."""
    x, y, a = pose[0], pose[1], math.degrees(pose[3])
    spots = [(tuple(c), f"cell {i} {j}") for i, column in enumerate(info["maze"]["cells"]) for j, c in enumerate(column)] if info["maze"] else []
    spots += [(tuple(j["at"]), k) for k, j in info["junctions"].items()]
    if not spots:
        return ""
    (u, v), name = min(spots, key=lambda c: math.dist(c[0], (x, y)))
    off = (a + 45) % 90 - 45
    b, dx, dy = math.radians(a - off), 1000 * (x - u), 1000 * (y - v)
    return f"{name}: ahead {dx * math.cos(b) + dy * math.sin(b):.0f} left {dy * math.cos(b) - dx * math.sin(b):.0f} angle {off:.1f}"


def carried(basket, pose):
    """The basket seen from the robot: mm behind the axle, mm to the left, height of its bottom, 1 = upright."""
    if not basket:
        return ""
    x, y, z, up = basket[-1]
    c, s, dx, dy = math.cos(pose[3]), math.sin(pose[3]), 1000 * (x - pose[0]), 1000 * (y - pose[1])
    return f" basket {-dx * c - dy * s:.0f} {dy * c - dx * s:.0f} z {1000 * z:.0f} up {up:.2f}" if math.hypot(dx, dy) < 450 else ""


def drive(job, number):
    from simulation_rig import Rig
    from gz.msgs10.pose_v_pb2 import Pose_V
    from gz.transport13 import Node
    same, extra = REAL.get(job["program"], ("", ""))
    job["settings"] = (same + " " + job.get("settings", "")).strip()
    with tempfile.TemporaryDirectory(prefix="robox_try_") as d:
        folder, info, _ = make(job["level"], job["seed"], piece=job.get("piece"), folder=None)
        field = (layout.practice(job["piece"], job["seed"]) if job.get("piece") else layout.draw(job["level"], job["seed"]))
        _, boxes = build.make(field)
        solid = [box_corners(b) for b in boxes if b["kind"] in ("wall", "maze", "roadblock")]
        route, world = info["route"], os.path.basename(folder)
        track, stones, basket = [], {}, []
        with Rig(number, world, settings=job.get("settings", ""), seed=job.get("noise", 1), extra=("arena:=" + folder,)) as rig:
            def look(msg):
                for p in msg.pose:
                    if p.name == "basket":
                        basket.append((p.position.x, p.position.y, p.position.z, 1 - 2 * (p.orientation.x ** 2 + p.orientation.y ** 2)))
                    if p.name.startswith("obstacle"):
                        stones.setdefault(p.name, []).append((p.position.x, p.position.y))
            node = Node()
            node.subscribe(Pose_V, f"/world/{world}/dynamic_pose/info", look)
            first, goal, end = 0, len(route) - 1, "finish"
            if info["maze"] and not job.get("piece"):
                i_in, i_out = (route.index(info["junctions"][k]["at"]) for k in ("entrance", "exit"))
                if job["part"] == "W":
                    pass
                elif job["part"] == "M":
                    first, goal, end = i_in - 1, i_out + 1, "through"
                    a, b = route[first], route[i_in]
                    yaw = math.atan2(b[1] - a[1], b[0] - a[0])
                    rig.place(a[0] + 0.05 * math.cos(yaw), a[1] + 0.05 * math.sin(yaw), math.degrees(yaw), settle=0.5)
                elif job["part"] == "A":
                    goal, end = i_in, "blocked"
                else:
                    first = i_out
                    a, b = route[first], route[first + 1]
                    yaw = math.atan2(b[1] - a[1], b[0] - a[0])
                    rig.place(a[0] + 0.1 * math.cos(yaw), a[1] + 0.1 * math.sin(yaw), math.degrees(yaw), settle=0.5)
            program, arguments = PROGRAMS[job["program"]]
            said_file, errors = Path(d, "out.txt"), Path(d, "err.txt")
            with open(said_file, "w") as f, open(errors, "w") as g:
                p = subprocess.Popen([sys.executable, "-m", "robox_simulation.run_code", str(program), *arguments], cwd=ROOT, stdout=f, stderr=g,
                                     env={**os.environ, "TRY_ROBOT": (extra + " " + job.get("robot", "")).strip(), "PYTHONUNBUFFERED": "1"})
            began = time.monotonic()
            t0 = rig.pose_time
            truth = []                                          # with TRY_DEBUG: where the robot really was at every line of the program
            moved, here = began, (0, 0)                         # give up after 90 s within the same 25 cm
            while p.poll() is None and time.monotonic() - moved < 90 and time.monotonic() - began < (560 if job.get("part") == "W" else 300):
                if "\n" in said_file.read_text().partition("result: ")[2]:       # the competition program waits for the next start
                    time.sleep(0.5)
                    break
                if end == "through" and math.dist(rig.pose[:2], route[goal]) < 0.12:
                    break
                if math.dist(here, rig.pose[:2]) > 0.25:
                    moved, here = time.monotonic(), rig.pose[:2]
                track.append((rig.pose_time - t0, rig.pose[0], rig.pose[1], rig.pose[3]))
                if os.environ.get("TRY_DEBUG"):
                    lines = said_file.read_text().count("\n")
                    truth += [f"{where(info, rig.pose)} t {rig.pose_time - t0:.1f}{carried(basket, rig.pose)}"] * (lines - len(truth))
                time.sleep(0.05)
            crashed = p.poll()
            p.kill()
            p.wait()
            out, err = said_file.read_text(), errors.read_text()
            if truth:
                out = "\n".join(f"{a:100} | {b}" for a, b in zip(out.split("\n"), truth + [""] * 999)) + "\n"
            track.append((rig.pose_time - t0, rig.pose[0], rig.pose[1], rig.pose[3]))
            pace = (rig.pose_time - t0) / (time.monotonic() - began)        # below 0.9 the computer is overloaded and the result worth nothing
    # judge from the true position, which the robot program never sees
    reached = first
    gaps = [route.index(g["from"]) for g in info["gaps"]]
    jump, entries, cell = [], 0, None
    if job.get("part") in ("M", "W"):
        jump = [i_in, i_out]
        spots = [c for column in info["maze"]["cells"] for c in column]
    for _, x, y, yaw in track:
        if jump:                                                # the judge counts when the middle of the body enters a cell
            bx, by = x + 0.049 * math.cos(yaw), y + 0.049 * math.sin(yaw)
            now = next((k for k, c in enumerate(spots) if max(abs(bx - c[0]), abs(by - c[1])) < 0.17), None)
            if now is not None and now != cell:
                entries, cell = entries + 1, now
        sx, sy = x + 0.0705 * math.cos(yaw), y + 0.0705 * math.sin(yaw)
        for k in [reached + 1] + [g + n for g in gaps if g <= reached < g + 2 for n in (2, 3)] + ([jump[1]] if jump and jump[0] <= reached < jump[1] and entries else []):
            if k <= goal and math.dist((sx, sy), route[k]) < 0.13:
                reached = k
    t, x, y, yaw = track[-1]
    walls = [b for b in boxes if b["kind"] in ("wall", "maze", "roadblock")]
    hits = [(round(when, 1), b["name"], round(a, 3), round(c, 3), round(math.degrees(e))) for when, a, c, e in track
            for b, s in zip(walls, solid) if overlap(corners(a, c, e), s)]
    touched = bool(hits)
    pushed = max([math.dist(s[0], s[-1]) for s in stones.values()] or [0]) > 0.003
    m = re.findall(r"result: (\w+)", out)
    said = m[-1] if m else "gave up" if job["program"] != "old" else "stopped"
    place_ok = reached == goal
    if end == "through" and place_ok:
        said = "through"
    room = None
    if end == "blocked" and said == "blocked":
        block = next(b for b in boxes if b["kind"] == "roadblock")
        across = math.cos(block["yaw"]), math.sin(block["yaw"])
        room = 1000 * min(abs(-(cx - block["x"]) * across[1] + (cy - block["y"]) * across[0]) - 0.06 for cx, cy in corners(x, y, yaw))
    basket_says = judge_basket(basket, info, (x, y)) if basket and "BASKET=1" in job.get("robot", "") else ""
    ok = place_ok and said == end and not touched and not pushed and (not basket_says or basket_says.startswith("delivered fully") or end != "finish")
    passed = sum(first <= g and g + 2 <= reached for g in gaps)
    here = sum(first <= g and g + 2 <= goal for g in gaps)
    skid = re.findall(r"lost (-?[\d.]+) %", out)
    return {**job, "ok": ok, "said": said, "cells": f"{reached - first}/{goal - first}", "gaps": f"{passed}/{here}", "touched_wall": touched, "hits": hits[:40:8],
            "pushed_obstacle": pushed, "seconds": round(t, 1), "pace": round(pace, 2), "basket": basket_says, "roadblock_mm": room and round(room), "entries": entries, "shortest": info["maze"]["shortest_moves"] + 1 if jump else 0, "skid": float(skid[-1]) if skid else None,
            "used": info["settings"] + " " + job["settings"] + (" / " + job["robot"] if job.get("robot") else ""), "world": world, "log": out + (err[-1500:] if crashed or "result:" not in out else ""),
            "track": [(round(b, 3), round(c, 3), round(math.degrees(e), 1), round(a, 2)) for a, b, c, e in track[::3]]}


def judge_basket(seen, info, robot):
    """What happened to the basket, from its true position (x, y, height of its bottom, 1 = upright)."""
    x0, y0, z0, _ = seen[0]
    x, y, z, up = seen[-1]
    lifted = max(s[2] for s in seen) - z0 > 0.008
    way = math.dist((x0, y0), (x, y))
    lowest = min(s[3] for s in seen)
    text = "picked up" if lifted and way > 0.15 else "lifted but lost" if lifted else "pushed %.0f mm" % (1000 * way) if way > 0.004 else "not touched"
    drop = info["junctions"].get("drop")
    if text == "picked up" and drop:
        c, s = math.cos(drop["yaw"]), math.sin(drop["yaw"])
        dx, dy = x - drop["at"][0] - 0.35 * c, y - drop["at"][1] - 0.35 * s
        a, b = 1000 * (dx * c + dy * s), 1000 * (dy * c - dx * s)
        if z - z0 > 0.004:
            text = "picked up, still on the arm"
        elif max(abs(a), abs(b)) < 58:                          # basket 80 mm wide, turned a little, in a zone of 200 mm
            text = f"delivered fully ({a:.0f}, {b:.0f} mm from the middle)"
        elif max(abs(a), abs(b)) < 140:
            text = f"delivered partly ({a:.0f}, {b:.0f} mm from the middle)"
        else:
            text = f"lost {a:.0f}, {b:.0f} mm from the drop zone"
    return text + (", FELL OVER" if lowest < 0.7 else "")


def name(job):
    return "_".join(str(v) for v in (job["program"], f"level{job['level']}", f"{job.get('piece', 'field')}{job['seed']}", job.get("part"), job.get("tag")) if v)


def run_all(jobs, workers=6, folder=None):
    free, results = list(range(1, workers + 1)), []
    lock = threading.Lock()

    def one(item):
        i, job = item
        time.sleep(4 * i if i < workers else 0)             # starting all at once overloads the computer
        with lock:
            number = free.pop()
        with tempfile.TemporaryDirectory() as d:
            out = Path(d, "r.json")
            p = subprocess.run([sys.executable, __file__, "--worker", json.dumps(job), str(number), str(out)], capture_output=True, text=True)
            r = json.loads(out.read_text()) if out.exists() else {**job, "ok": False, "said": "NOT RUN", "cells": "-", "gaps": "-",
                                                                   "seconds": 0, "log": p.stderr[-1500:], "track": [], "world": ""}
        with lock:
            free.append(number)
        print(f"{'OK  ' if r['ok'] else 'FAIL'} {name(job):40} {r['said']:22} cells {r['cells']:6} gaps {r['gaps']} {r['seconds']:6.1f} s pace {r.get('pace')}"
              + (" TOUCHED WALL " + ", ".join(f"{h[1]} at {h[0]} s" for h in r["hits"][:2]) if r.get("touched_wall") else "") + (" PUSHED OBSTACLE" if r.get("pushed_obstacle") else "")
              + (f" maze {r['entries']} cells, shortest {r['shortest']}" if r.get("shortest") else "")
              + (f" basket {r['basket']}" if r.get("basket") else "") + (f" roadblock {r['roadblock_mm']} mm" if r.get("roadblock_mm") else "") + (f" skid {r['skid']}" if r.get("skid") is not None else ""), flush=True)
        if folder and r["track"]:                               # kept even if the whole run is stopped
            folder.mkdir(parents=True, exist_ok=True)
            (folder / (name(r) + ".txt")).write_text(r["log"], encoding="utf8")
        return r
    with ThreadPoolExecutor(workers) as pool:
        return list(pool.map(one, enumerate(jobs)))


if __name__ == "__main__" and sys.argv[1:2] == ["--worker"]:
    result = drive(json.loads(sys.argv[2]), int(sys.argv[3]))
    Path(sys.argv[4]).write_text(json.dumps(result))
    os._exit(0)                                             # the Gazebo library sometimes hangs while closing


# --------------------------------------------------------------------------------------------- results
def picture(r, folder):
    """The map of the field with the way of the robot (line sensors) in red."""
    make(r["level"], r["seed"], piece=r.get("piece"), folder=folder)
    svg = Path(folder, "map.svg").read_text(encoding="utf8")
    way = " ".join(f"{1000 * x + 70.5 * math.cos(math.radians(a)):.0f},{-1000 * y - 70.5 * math.sin(math.radians(a)):.0f}" for x, y, a, _ in r["track"])
    text = f"{'PASSED' if r['ok'] else 'FAILED'}: {r['said']}, cells {r['cells']}, gaps {r['gaps']}, {r['seconds']} s"
    return svg.replace("</svg>", f'<polyline points="{way}" fill="none" stroke="red" stroke-width="9"/>'
                                 f'<text x="-1600" y="-1560" font-size="65" font-family="sans-serif" fill="red">{text}</text></svg>')


def write(results, folder):
    folder.mkdir(parents=True, exist_ok=True)
    columns = ("program", "level", "field", "part", "ok", "said", "cells", "gaps", "seconds", "touched_wall", "pushed_obstacle", "roadblock_mm", "skid", "basket", "used")
    with open(folder / "results.csv", "w", newline="", encoding="utf8") as f:
        out = csv.writer(f)
        out.writerow(columns)
        for r in results:
            out.writerow([(r.get("piece", "") + " " + str(r["seed"])).strip() if c == "field" else r.get(c, "") for c in columns])
    lines = ["# Simulated results", "", f"{datetime.now():%d %B %Y %H:%M}. Gazebo simulation, not the real robot. {sum(r['ok'] for r in results)} of {len(results)} runs passed.", "",
             "A run passes when the robot reaches the end, says so itself, and touches no wall and pushes no obstacle.",
             "Part A = start to roadblock, part B = maze exit to finish. M = through the maze only, W = whole field with the maze, without the basket. `.svg` = map with the robot's way in red, `.txt` = what the program printed.", "",
             "| Program | Level | Passed | Touched a wall | Pushed an obstacle |", "|---|---|---|---|---|"]
    for key in sorted({(r["program"], r["level"]) for r in results}):
        some = [r for r in results if (r["program"], r["level"]) == key]
        lines.append(f"| {key[0]} | {key[1]} | {sum(r['ok'] for r in some)} of {len(some)} | {sum(bool(r.get('touched_wall')) for r in some)} | {sum(bool(r.get('pushed_obstacle')) for r in some)} |")
    lines += ["", "| Run | Result | Ended with | Cells | Gaps | Seconds | Notes |", "|---|---|---|---|---|---|---|"]
    for r in results:
        notes = ", ".join(t for t, on in (("touched a wall", r.get("touched_wall")), (f"maze {r.get('entries')} cells, shortest way {r.get('shortest')}", r.get("shortest")), ("pushed an obstacle", r.get("pushed_obstacle")), ("basket " + str(r.get("basket")), r.get("basket")),
                                          (f"{r.get('roadblock_mm')} mm from the roadblock", r.get("roadblock_mm")), (r.get("robot"), r.get("robot"))) if on)
        lines.append(f"| [{name(r)}]({name(r)}.svg) | {'passed' if r['ok'] else '**failed**'} | {r['said']} | {r['cells']} | {r['gaps']} | {r['seconds']} | {notes} |")
        (folder / (name(r) + ".txt")).write_text(r["log"], encoding="utf8")
        if r["track"]:
            with tempfile.TemporaryDirectory() as d:
                (folder / (name(r) + ".svg")).write_text(picture(r, d), encoding="utf8")
    (folder / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf8")
    (folder / "results.json").write_text(json.dumps([{k: v for k, v in r.items() if k not in ("track", "log")} for r in results], indent=1))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--program", choices=PROGRAMS, default="robot")
    p.add_argument("--fields", type=int, default=2)
    p.add_argument("--first", type=int, default=1)
    p.add_argument("--level", type=int, nargs="*", default=[1, 2, 3, 4])
    p.add_argument("--workers", type=int, default=6)
    p.add_argument("--robot", default="")
    p.add_argument("--name")
    p.add_argument("--pieces", nargs="*", default=["line", "corner", "junction", "gap"], help="for level 1; basket = pick up and deliver")
    p.add_argument("--parts", default="AB", help="A, B, M = maze only, W = whole field")
    a = p.parse_args()
    jobs = []
    for level in a.level:
        for seed in range(a.first, a.first + a.fields):
            job = {"program": a.program, "level": level, "seed": seed, **({"robot": a.robot} if a.robot else {})}
            if level == 1:
                jobs += [{**job, "piece": piece} for piece in a.pieces]
            else:
                jobs += [{**job, "part": part} for part in a.parts]
    folder = (HERE.parent / "phase7_maze" if a.program == "maze" else HERE.parent / "phase10_mission" if a.program == "full" else HERE) / "results" / (a.name or f"{datetime.now():%Y%m%d_%H%M}_{a.program}")
    results = run_all(jobs, a.workers, folder)
    write(results, folder)
    print(f"{sum(r['ok'] for r in results)} of {len(results)} passed. {folder}/summary.md")


if __name__ == "__main__":
    main()
