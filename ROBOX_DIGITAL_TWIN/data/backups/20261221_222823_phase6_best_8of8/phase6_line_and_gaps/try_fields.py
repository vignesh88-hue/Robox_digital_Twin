"""Drives a robot program over many fields in Gazebo and writes the results down.

    bash scripts/robot.sh try-fields [FIELDS PER LEVEL] [--old] [--only NAME]

Every full field is driven in two parts, because solving the maze is a later phase:
  A  from the start to the roadblock      B  from the maze exit to the finish
"""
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

PROGRAMS = {"dbg": (Path("/mnt/c/Users/yadar/.claude/jobs/357f7e46/tmp/dbg_run.py"), ()), "new": (HERE / "run_me.py", ()), "old": (ROOT / "scripts" / "follow_line_v2.py", ("120",))}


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


def drive(job, number):
    from simulation_rig import Rig
    from gz.msgs10.pose_v_pb2 import Pose_V
    from gz.transport13 import Node
    with tempfile.TemporaryDirectory(prefix="robox_try_") as d:
        folder, info, _ = make(job["level"], job["seed"], piece=job.get("piece"), folder=None)
        field = (layout.practice(job["piece"], job["seed"]) if job.get("piece") else layout.draw(job["level"], job["seed"]))
        _, boxes = build.make(field)
        solid = [box_corners(b) for b in boxes if b["kind"] in ("wall", "maze", "roadblock")]
        route, world = info["route"], os.path.basename(folder)
        track, stones = [], {}
        with Rig(number, world, settings=job.get("settings", ""), seed=job.get("noise", 1), extra=("arena:=" + folder,)) as rig:
            def look(msg):
                for p in msg.pose:
                    if p.name.startswith("obstacle"):
                        stones.setdefault(p.name, []).append((p.position.x, p.position.y))
            node = Node()
            node.subscribe(Pose_V, f"/world/{world}/dynamic_pose/info", look)
            first, goal, end = 0, len(route) - 1, "finish"
            if info["maze"] and not job.get("piece"):
                i_in, i_out = (route.index(info["junctions"][k]["at"]) for k in ("entrance", "exit"))
                if job["part"] == "A":
                    goal, end = i_in, "blocked"
                else:
                    first = i_out
                    a, b = route[first], route[first + 1]
                    yaw = math.atan2(b[1] - a[1], b[0] - a[0])
                    rig.place(a[0] + 0.1 * math.cos(yaw), a[1] + 0.1 * math.sin(yaw), math.degrees(yaw), settle=0.5)
            program, arguments = PROGRAMS[job["program"]]
            p = subprocess.Popen([sys.executable, "-m", "robox_simulation.run_code", str(program), *arguments], cwd=ROOT,
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env={**os.environ, "TRACE": name(job), "PYTHONUNBUFFERED": "1"})
            began = time.monotonic()
            t0 = rig.pose_time
            moved, here = began, (0, 0)                         # give up after 40 s within the same 25 cm
            while p.poll() is None and time.monotonic() - moved < 40 and time.monotonic() - began < 300:
                if math.dist(here, rig.pose[:2]) > 0.25:
                    moved, here = time.monotonic(), rig.pose[:2]
                track.append((rig.pose_time - t0, rig.pose[0], rig.pose[1], rig.pose[3]))
                time.sleep(0.05)
            p.kill()
            out, err = p.communicate()
            track.append((rig.pose_time - t0, rig.pose[0], rig.pose[1], rig.pose[3]))
    # judge from the true position, which the robot program never sees
    reached = first
    gaps = [route.index(g["from"]) for g in info["gaps"]]
    for _, x, y, yaw in track:
        sx, sy = x + 0.0705 * math.cos(yaw), y + 0.0705 * math.sin(yaw)
        for k in [reached + 1] + [g + n for g in gaps if g <= reached < g + 2 for n in (2, 3)]:
            if k <= goal and math.dist((sx, sy), route[k]) < 0.13:
                reached = k
    t, x, y, yaw = track[-1]
    walls = [b for b in boxes if b["kind"] in ("wall", "maze", "roadblock")]
    hits = [(round(when, 1), b["name"], round(a, 3), round(c, 3), round(math.degrees(e))) for when, a, c, e in track
            for b, s in zip(walls, solid) if overlap(corners(a, c, e), s)]
    touched = bool(hits)
    pushed = max([math.dist(s[0], s[-1]) for s in stones.values()] or [0]) > 0.003
    m = re.findall(r"result: (\w+)", out)
    said = m[-1] if m else "LineFollowerV2 " + (re.findall(r"state (\w+)", out) or ["stopped"])[-1]
    place_ok = reached == goal
    room = None
    if end == "blocked" and said == "blocked":
        block = next(b for b in boxes if b["kind"] == "roadblock")
        across = math.cos(block["yaw"]), math.sin(block["yaw"])
        room = 1000 * min(abs(-(cx - block["x"]) * across[1] + (cy - block["y"]) * across[0]) - 0.06 for cx, cy in corners(x, y, yaw))
    ok = place_ok and said == end and not touched and not pushed
    passed = sum(first <= g and g + 2 <= reached for g in gaps)
    here = sum(first <= g and g + 2 <= goal for g in gaps)
    skid = re.findall(r"lost (-?[\d.]+) %", out)
    return {**job, "ok": ok, "said": said, "cells": f"{reached - first}/{goal - first}", "gaps": f"{passed}/{here}", "touched_wall": touched, "hits": hits[:40:8],
            "pushed_obstacle": pushed, "seconds": round(t, 1), "roadblock_mm": room and round(room), "skid": float(skid[-1]) if skid else None,
            "used": info["settings"] + " " + job.get("settings", ""), "world": world, "log": out + (err[-1500:] if p.returncode else ""),
            "track": [(round(b, 3), round(c, 3), round(math.degrees(e), 1), round(a, 2)) for a, b, c, e in track[::3]]}


def name(job):
    return "_".join(str(v) for v in (job["program"], f"level{job['level']}", job.get("piece") or f"field{job['seed']}", job.get("part"), job.get("tag")) if v)


def run_all(jobs, workers=6):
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
        print(f"{'OK  ' if r['ok'] else 'FAIL'} {name(job):40} {r['said']:22} cells {r['cells']:6} gaps {r['gaps']} {r['seconds']:6.1f} s"
              + (" TOUCHED WALL" if r.get("touched_wall") else "") + (" PUSHED OBSTACLE" if r.get("pushed_obstacle") else "")
              + (f" roadblock {r['roadblock_mm']} mm" if r.get("roadblock_mm") else "") + (f" skid {r['skid']}" if r.get("skid") is not None else ""), flush=True)
        return r
    with ThreadPoolExecutor(workers) as pool:
        return list(pool.map(one, enumerate(jobs)))


if __name__ == "__main__" and sys.argv[1:2] == ["--worker"]:
    result = drive(json.loads(sys.argv[2]), int(sys.argv[3]))
    Path(sys.argv[4]).write_text(json.dumps(result))
    sys.exit(0)
