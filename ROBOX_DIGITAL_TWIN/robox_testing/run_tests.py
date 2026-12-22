#!/usr/bin/env python3
"""Phase 11: the automated tests A to M in one command, with a report.

    python3 robox_testing/run_tests.py                     all groups, fast simulation (a few minutes)
    python3 robox_testing/run_tests.py --groups A F L      only these groups
    python3 robox_testing/run_tests.py --fields 12 --first 700 --level 2 3 4
    python3 robox_testing/run_tests.py --gazebo            also the Gazebo sensor tests (slow, about 10 minutes)

    A sensors   B motors   C encoders   D speed control (PID)   E turning   F line following   G junctions
    H gaps      I roadblock   J basket pick-up   K basket delivery   L maze   M full mission

A to D use the model unit tests (robox_testing/unit_tests/test_models.py). E runs the competition program's own turn in the
fast simulation. F to M drive the competition program (robot_programs/competition_robot_full) over generated competition
fields in the fast 2-D simulation (robot_programs/phase7_maze/fast_check.py): every field once, and every group reads its
result from the same runs. Extra runs with wrong settings test what happens when the real robot differs from the settings
(missed handle, wrong arm angle, false roadblock, more skid).

Every test has: ID, configuration, expected, actual, time, position or orientation error where one can be measured, sensor
faults that were switched on, collisions, maze cell entries, passed or failed. The same arguments give the same fields and
the same random numbers, so a run can be repeated. Report: robox_testing/reports/<date_time>/report.md and report.json.

A pass is a pass in the SIMULATION. It does not prove that the real robot can do it.
"""
import argparse
import io
import json
import math
import os
import random
import subprocess
import sys
import time
import types
import unittest
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROGRAM = ROOT / "robot_programs" / "competition_robot_full"
sys.path[:0] = [str(ROOT), str(ROOT / "robot_programs" / "phase7_maze"), str(PROGRAM)]
sys.dont_write_bytecode = True
os.environ.setdefault("ROBOX_FULL", str(PROGRAM))

GROUPS = {"A": "Sensors", "B": "Motors", "C": "Encoders", "D": "Speed control (PID)", "E": "Turning", "F": "Line following",
          "G": "Junctions and stations", "H": "Gaps", "I": "Roadblock", "J": "Basket pick-up", "K": "Basket delivery",
          "L": "Maze", "M": "Full mission"}
UNIT = {"A": ["ImuModel", "UltrasonicModel", "LineSensorModel"], "B": ["MotorModel", "BatteryModel", "ServoModel"],
        "C": ["EncoderModel"], "D": ["SpeedController"]}
# Extra runs with settings that do not match the robot: (name, settings, robot, what should happen)
FAULTS = [
    ("hook 20 mm off", {"BASKET": "1", "HOOK_BEHIND": "86.5"}, {}, "J", "handle missed; the robot goes on and still finishes"),
    ("left wheel skids 40 %", {"BASKET": "1"}, {"slip": .40}, "M", "still finishes"),
    ("gyro reads 3 % too much", {"BASKET": "1"}, {"yaw": 1.045}, "M", "still finishes"),
    ("line sensors 8 mm further ahead", {"BASKET": "1"}, {"ahead": 78.5}, "M", "still finishes"),
    ("sonar 15 mm further back", {"BASKET": "1"}, {"sonar": 100}, "I", "stops 100 to 300 mm before the roadblock"),
]


def unit_group(letter):
    """Runs the model unit tests of one group; one result per test method."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("test_models", ROOT / "robox_testing" / "unit_tests" / "test_models.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    out = []
    for cls in UNIT[letter]:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(getattr(mod, cls))
        for case in suite:
            t = time.time()
            r = unittest.TestResult()
            case.run(r)
            bad = r.failures + r.errors
            out.append(row(letter, case.id().split(".", 1)[1], "model settings", "behaves like its settings and data sheet",
                           "as expected" if not bad else bad[0][1].strip().splitlines()[-1][:200], not bad, time.time() - t))
    return out


def turning():
    """E: the program's own turn (gyro and encoders, skidding left wheel) in the fast simulation; true angle against the goal."""
    import fast_check as fc
    import route_follower
    out = []
    for seed, robot in ((1, {}), (2, {"slip": .4}), (3, {"yaw": 1.045})):
        w = fc.World({}, [], seed, robot)
        clock, parts = fc.devices(w)
        route_follower.time = clock
        r = route_follower.RouteFollower(*parts, seconds=60)
        errors = []
        t = w.t
        with io.StringIO() as quiet:
            sys.stdout, keep = quiet, sys.stdout
            try:
                r.rest()
                goal = 0.0
                for step in (90, 90, -90, 180, -90, -180):
                    goal += step
                    r.turn(r.th + step)
                    r.stop()
                    w.advance(300)
                    errors.append(math.degrees(w.a) - goal)
            finally:
                sys.stdout = keep
        worst = max(map(abs, errors))
        conf = "robot " + (", ".join(f"{k}={v}" for k, v in robot.items()) or "as the settings say")
        out.append(row("E", f"turns 90/180 deg, {conf}", conf, "every turn within 4 deg of the goal",
                       "errors " + ", ".join(f"{e:+.1f}" for e in errors) + " deg", worst < 4, (w.t - t) / 1000, orientation=worst))
    return out


def row(group, name, config, expected, actual, ok, seconds, position=None, orientation=None, faults="", collisions=0, cells=None):
    return {"group": group, "name": name, "config": config, "expected": expected, "actual": actual, "ok": bool(ok),
            "seconds": round(seconds, 1), "position_mm": None if position is None else round(position, 1),
            "orientation_deg": None if orientation is None else round(orientation, 1), "sensor_faults": faults,
            "collisions": collisions, "cells": cells}


def run_field(job):
    import fast_check as fc
    r = fc.field(job)
    r.pop("track", None)
    return job, r


def judge(job, r, fault=None):
    """Turns one field run into rows for the groups F to M."""
    level, seed, _, values, robot = job
    log = r["log"]
    conf = f"level {level} field {seed}" + (f", {fault[0]}" if fault else "") + (", basket" if values.get("BASKET") == "1" else ", no basket")
    faults = "ultrasonic noise, lost and false echoes; line sensor noise; gyro drift and scale error; left wheel skid %.0f %%" % (100 * robot.get("slip", .25))
    hits = r["hits"]
    kinds = lambda *k: sum(1 for h in hits if h.split("_")[0] in k)  # noqa: E731
    t = r["seconds"]
    rows = []
    add = lambda g, name, expected, actual, ok, **kw: rows.append(row(g, name, conf, expected, actual, ok, t, faults=faults, **kw))  # noqa: E731
    reached_maze = "STATE MAZE_ENTRANCE" in log
    add("F", "follows the line to the maze", "reaches the maze entrance without leaving the line for good",
        "reached the maze" if reached_maze else "did not reach the maze: " + r["said"], reached_maze, collisions=kinds("wall"))
    branch = "maze branch" in log
    add("G", "finds the maze entrance branch", "turns into the right branch after the roadblock", "found" if branch else "not found", branch)
    again = log.count("on the line again")
    n = r.get("gaps") or 0
    add("H", f"crosses {n} gaps", f"back on the line after each of the {n} gaps, obstacle not touched",
        f"{again} times back on the line, obstacle touched {kinds('obstacle')} times", again >= n and not kinds("obstacle") and r["ok"], collisions=kinds("obstacle"))
    on = [a for a, b in zip(r["leds"], r["leds"][1:]) if a[1] == 1 and b[1] == 0]
    led = max((b[0] - a[0] for a, b in zip(r["leds"], r["leds"][1:]) if a[1] == 1 and b[1] == 0), default=0) / 1000
    stop = r.get("at_led")
    ok = "roadblock;" in log and stop is not None and 100 <= stop <= 300 and led >= 1 and not kinds("roadblock")
    add("I", "stops at the roadblock and shows the LED", "stops 100 to 300 mm before it, LED on at least 1 s, does not touch it",
        f"stopped {stop:.0f} mm before it (closest {r['near_block']:.0f}), LED {led:.1f} s, touched {kinds('roadblock')}" if stop else
        f"no stop seen ({len(on)} LED signals)", ok, position=stop, collisions=kinds("roadblock"))
    if values.get("BASKET") == "1":
        b = r["basket"]
        picked = not b.startswith(("missed", "not touched"))
        add("J", "lifts the basket", "hook goes through the handle and lifts it", b, picked)
        parts = b.split()
        err = math.hypot(float(parts[-2]), float(parts[-1])) if b.startswith(("delivered", "beside")) else None
        add("K", "delivers the basket", "basket fully inside the 200 x 200 mm drop zone", b, b.startswith("delivered"), position=err)
    if reached_maze:
        maze_hits = kinds("maze")
        add("L", "maps and leaves the maze", "leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched",
            f"{r['entries']} entries, shortest {r['shortest']}, walls touched {maze_hits}, " + ("left the maze" if "STATE MAZE_EXIT" in log or r["ok"] else "did not leave"),
            ("STATE MAZE_EXIT" in log or r["ok"]) and r["entries"] <= r["shortest"] + 2 and not maze_hits, collisions=maze_hits, cells=r["entries"])
    add("M", "whole mission", "finish reached within the run time, nothing touched", f"{r['said']} after {t:.0f} s, touched {sum(hits.values()) and len(hits)}",
        r["ok"] and not hits, collisions=len(hits), cells=r["entries"])
    if fault:
        g, want = fault[3], fault[4]
        if g == "J":
            ok = r["ok"]
            actual = f"{r['basket']}; mission {r['said']}"
        elif g == "I":
            ok = stop is not None and 100 <= stop <= 300
            actual = f"stopped {stop:.0f} mm before the roadblock" if stop else "no stop seen"
        else:
            ok = r["ok"]
            actual = f"{r['said']} after {t:.0f} s, touched {len(hits)}"
        rows = [x for x in rows if x["group"] != g] if g != "M" else rows
        rows.append(row(g, "fault: " + fault[0], conf, want, actual, ok, t, faults=faults, collisions=len(hits), position=stop if g == "I" else None))
        for x in rows:
            x["fault"] = fault[0]
    return rows


def gazebo():
    """The Gazebo sensor tests (test_sensors.py) as group A rows."""
    t = time.time()
    p = subprocess.run([sys.executable, str(ROOT / "robox_testing" / "simulation_tests" / "test_sensors.py")], capture_output=True, text=True, timeout=1500)
    logs = sorted((ROOT / "data" / "logs").glob("sensors_*.json"))
    out = []
    if logs and logs[-1].stat().st_mtime > t:
        for r in json.loads(logs[-1].read_text()):
            out.append(row("A", f"Gazebo {r['id']}: {r['name']}", "Gazebo, robot model settings", "as the settings say", r["detail"], r["status"] == "PASS",
                           0))
            out[-1]["status"] = r["status"]
    else:
        out.append(row("A", "Gazebo sensor tests", "Gazebo", "run", p.stdout[-300:] + p.stderr[-300:], False, time.time() - t))
        out[-1]["status"] = "NOT RUN"
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--groups", nargs="*", default=list(GROUPS))
    p.add_argument("--level", type=int, nargs="*", default=[2, 3, 4])
    p.add_argument("--fields", type=int, default=8)
    p.add_argument("--first", type=int, default=700)
    p.add_argument("--workers", type=int, default=max(2, min(12, (os.cpu_count() or 4) // 2)))
    p.add_argument("--no-faults", action="store_true")
    p.add_argument("--gazebo", action="store_true")
    a = p.parse_args()
    groups = [g.upper() for g in a.groups]
    start, stamp = time.time(), datetime.now().strftime("%Y%m%d_%H%M%S")
    rows = []
    for g in "ABCD":
        if g in groups:
            rows += unit_group(g)
    if "E" in groups:
        rows += turning()
    if a.gazebo:
        rows += gazebo()
    if set(groups) & set("FGHIJKLM"):
        jobs = [((l, s, "W", {"BASKET": "1"}, {}), None) for l in a.level for s in range(a.first, a.first + a.fields)]
        jobs += [((l, a.first + 100 + s, "W", {"BASKET": "0"}, {}), None) for l in a.level for s in range(max(1, a.fields // 4))]
        if not a.no_faults:
            rnd = random.Random(a.first)
            jobs += [((rnd.choice(a.level), a.first + 200 + k, "W", f[1], f[2]), f) for k, f in enumerate(FAULTS)]
        print(f"{len(jobs)} simulated competition runs on {a.workers} cores ...", flush=True)
        with ProcessPoolExecutor(a.workers) as pool:
            done = list(pool.map(run_field, [j for j, _ in jobs]))
        for (job, r), (_, fault) in zip(done, jobs):
            rows += [x for x in judge(job, r, fault) if x["group"] in groups]
    for k, x in enumerate(rows):
        x["id"] = f"{x['group']}-{k + 1:03d}"
        x.setdefault("status", "PASS" if x["ok"] else "FAIL")
    write(rows, stamp, a, time.time() - start)


def write(rows, stamp, a, took):
    folder = ROOT / "robox_testing" / "reports" / stamp
    folder.mkdir(parents=True, exist_ok=True)
    summary = {g: [sum(x["ok"] for x in rows if x["group"] == g), sum(x["group"] == g for x in rows)] for g in GROUPS}
    report = {"name": f"Automated tests A-M ({stamp})", "time": time.time(), "seconds": round(took), "args": vars(a),
              "program": str(PROGRAM.relative_to(ROOT)), "summary": summary, "tests": rows,
              "note": "Simulation only. A pass does not prove that the real robot can do it."}
    (folder / "report.json").write_text(json.dumps(report, indent=1))
    lines = [f"# Automated tests A-M, {stamp}", "", "Simulation only: a pass does not prove that the real robot can do it.",
             f"Program: `{report['program']}`. Command: `python3 robox_testing/run_tests.py " + " ".join(sys.argv[1:]) + f"`. Took {took:.0f} s.", "",
             "| Group | | Passed |", "|---|---|---|"]
    for g, (ok, n) in summary.items():
        if n:
            lines.append(f"| {g} | {GROUPS[g]} | {ok} of {n} |")
    lines += ["", "| ID | Test | Configuration | Expected | Actual | Sim. time s | Position error mm | Angle error deg | Collisions | Cells | Result |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
    clean = lambda v: "" if v is None else str(v).replace("|", "/").replace("\n", " ")  # noqa: E731
    for x in rows:
        lines.append("| " + " | ".join(clean(x[k]) for k in ("id", "name", "config", "expected", "actual", "seconds", "position_mm", "orientation_deg", "collisions", "cells"))
                     + f" | **{x['status']}** |")
    lines += ["", "Sensor faults switched on in every fast-simulation run: " + (rows[-1]["sensor_faults"] if rows else "")]
    (folder / "report.md").write_text("\n".join(lines) + "\n")
    for g, (ok, n) in summary.items():
        if n:
            print(f"{g} {GROUPS[g]:24} {ok:3} of {n:3} passed")
    bad = [x for x in rows if not x["ok"]]
    for x in bad[:30]:
        print(f"  {x['status']} {x['id']} {x['name']} | {x['config']} | {x['actual']}")
    print(f"Report: {folder / 'report.md'}")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
