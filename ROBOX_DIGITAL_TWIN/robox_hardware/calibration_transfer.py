#!/usr/bin/env python3
"""Phase 12: from measurements of the REAL robot to settings for the robot program AND for the simulation, and a comparison.

    python3 robox_hardware/calibration_transfer.py                         uses data/calibration/measurements.json
    python3 robox_hardware/calibration_transfer.py my_measurements.json
    python3 robox_hardware/calibration_transfer.py --log robot_output.txt  compare what the robot printed with the simulation

1. Fill in data/calibration/measurements.json (robox_hardware/micropython/measure.py on the robot helps; a ruler does the rest).
   A value left at null is NOT MEASURED and is reported as such: nothing is guessed.
2. Run this file. It writes data/calibration/transfer_<time>.md and .json with
   - the lines for robot_programs/competition_robot_full/settings.py,
   - the same values for the simulations: ROBOX_SET for Gazebo, --robot for fast_check.py,
   - a table: real value, value the simulation uses now, difference, and whether that difference matters.
3. Put the settings on the robot, start the simulations with the printed overrides and run the tests again.

Do not assume that a simulation success guarantees physical success: the table shows only the parts that were measured.
"""
import json
import math
import re
import statistics as st
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
DEFAULT = ROOT / "data" / "calibration" / "measurements.json"
SETTINGS = ROOT / "robot_programs" / "competition_robot_full" / "settings.py"


def program_settings():
    out = {}
    for line in SETTINGS.read_text().splitlines():
        m = re.match(r"([A-Z_]+)\s*=\s*([-\d.]+)", line)
        if m:
            out[m.group(1)] = float(m.group(2))
        m = re.match(r"DEADBAND_L, DEADBAND_R\s*=\s*([\d.]+),\s*([\d.]+)", line)
        if m:
            out["DEADBAND_L"], out["DEADBAND_R"] = float(m.group(1)), float(m.group(2))
    return out


def sim_settings():
    try:
        from robox_simulation import params
        return params.load("")
    except Exception as e:                       # yaml missing on Windows, for example
        print("simulation settings not readable:", e)
        return None


def derive(m, now, sim):
    """Returns rows (name, real, simulation, robot setting now, new robot setting, note) and the override texts."""
    rows, robot, gz, fast = [], {}, {}, {}

    def add(name, real, simv, setting=None, new=None, unit="", tolerance=None, note=""):
        diff = ""
        if real is not None and simv is not None:
            d = real - simv
            diff = f"{d:+.3g}{unit}" if abs(d) > 1e-9 else "0"
            if tolerance is not None:
                note = ("matches" if abs(d) <= tolerance else "DIFFERS: simulate with the real value") + ("; " + note if note else "")
        elif real is None:
            note = "NOT MEASURED" + ("; " + note if note else "")
        rows.append([name, real, simv, setting, new, diff, note])

    s = m.get("straight", {})
    if s.get("ruler_mm") and s.get("encoder_mm"):
        new = now["MM_PER_COUNT_WHEEL"] * s["ruler_mm"] / s["encoder_mm"]
        robot["MM_PER_COUNT_WHEEL"] = round(new, 2)
        fast["wheel"] = robot["MM_PER_COUNT_WHEEL"]
        add("wheel: mm per wheel turn", new, math.pi * sim["wheel"]["diameter"] if sim else None, now["MM_PER_COUNT_WHEEL"], robot["MM_PER_COUNT_WHEEL"], " mm",
            note="from the straight run: ruler / encoders")
        if s.get("left_mm") and s.get("right_mm"):
            skid = 100 * (1 - min(s["left_mm"], s["right_mm"]) / max(s["left_mm"], s["right_mm"]))
            add("wheels: difference left/right on a straight run", skid, None, unit=" %", note="large values: the skidding wheel; GOOD_WHEEL = the one that turned less")
    else:
        add("wheel: mm per wheel turn", None, math.pi * sim["wheel"]["diameter"] if sim else None, now["MM_PER_COUNT_WHEEL"])

    t = m.get("turn", {})
    if t.get("true_deg") and t.get("gyro_raw_deg") and not 0.8 < t["true_deg"] / t["gyro_raw_deg"] < 1.25:
        print("IGNORED: gyro turn reading %s for %s degrees is not believable, measure again" % (t["gyro_raw_deg"], t["true_deg"]))
        t = {}
    if t.get("true_deg") and t.get("gyro_raw_deg"):
        scale = t["true_deg"] / t["gyro_raw_deg"]
        robot["GYRO_SCALE"] = round(scale, 4)
        fast["yaw"] = round(1 / scale, 4)
        add("gyro: true turn / gyro reading", scale, 1.0, now["GYRO_SCALE"], robot["GYRO_SCALE"], tolerance=0.005,
            note="the simulation adds a random 1.5 % on top; the robot program uses GYRO_SCALE")
    else:
        add("gyro: true turn / gyro reading", None, 1.0, now["GYRO_SCALE"])
    if t.get("true_deg") and t.get("left_mm") is not None and t.get("right_mm") is not None:
        track = (abs(t["left_mm"]) + abs(t["right_mm"])) / math.radians(abs(t["true_deg"]))
        add("wheel track from encoders while turning (includes skid)", track, sim["wheel"]["track"] if sim else None, now["WHEEL_TRACK"], unit=" mm",
            note="larger than the ruler value = the wheels skid while turning")
    if m.get("wheel_track_ruler_mm"):
        robot["WHEEL_TRACK"] = m["wheel_track_ruler_mm"]
        fast["track"] = m["wheel_track_ruler_mm"]
        gz["wheel.track"] = m["wheel_track_ruler_mm"]
        add("wheel track, ruler", m["wheel_track_ruler_mm"], sim["wheel"]["track"] if sim else None, now["WHEEL_TRACK"], m["wheel_track_ruler_mm"], " mm", 2)
    if m.get("gyro_drift_deg_per_s") is not None:
        add("gyro drift at rest", m["gyro_drift_deg_per_s"], sim["imu"]["gyro_drift_dps"] if sim else None, unit=" deg/s",
            note="the program learns the drift while standing; above 0.3 deg/s it does not trust it")

    u = [(t, r) for t, r in m.get("ultrasonic", []) if abs(r - t) < 100]
    if len(u) < len(m.get("ultrasonic", [])):
        print("IGNORED: ultrasonic readings more than 100 mm off (no echo?): %s" % [p for p in m["ultrasonic"] if p not in u and list(p) not in [list(x) for x in u]])
    if u:
        err = [r - t for t, r in u]
        off = st.mean(err)
        robot["SONAR_OFFSET"] = round(off, 1)
        gz["ultrasonic.offset_cm"] = round(off / 10, 2)
        add("sonar: reads too far by", off, 10 * sim["ultrasonic"]["offset_cm"] if sim else None, now["SONAR_OFFSET"], robot["SONAR_OFFSET"], " mm", 3,
            note=f"{len(u)} distances, spread {st.pstdev(err):.1f} mm")
    else:
        add("sonar: reads too far by", None, 10 * sim["ultrasonic"]["offset_cm"] if sim else None, now["SONAR_OFFSET"])

    ln = m.get("line", {})
    if ln.get("floor") and ln.get("tape"):
        floor, tape = st.mean(ln["floor"]), st.mean(ln["tape"])
        gz["line_sensor.white"], gz["line_sensor.black"] = round(floor, 4), round(tape, 4)
        add("line sensor on the floor", floor, sim["line_sensor"]["white"] if sim else None, tolerance=0.01)
        add("line sensor on the tape", tape, sim["line_sensor"]["black"] if sim else None, tolerance=0.01,
            note="the program learns floor and tape at the start; contrast %.3f%s" % (tape - floor, " is small: check the sensor height" if tape - floor < 0.04 else ""))
    else:
        add("line sensor floor / tape", None, None)

    d = m.get("deadband", {})
    if d.get("left") is not None and d.get("right") is not None:
        robot["DEADBAND_L"], robot["DEADBAND_R"] = d["left"], d["right"]
        gz["motor.friction_effort"] = round((d["left"] + d["right"]) / 2, 3)
        add("motor dead band left", d["left"], sim["motor"]["friction_effort"] if sim else None, now.get("DEADBAND_L"), d["left"], tolerance=0.02)
        add("motor dead band right", d["right"], sim["motor"]["friction_effort"] / sim["motor"]["gain_right"] if sim else None, now.get("DEADBAND_R"), d["right"], tolerance=0.02)
    for key, setting, simv, fkey, gkey in (("sensor_ahead_mm", "SENSOR_AHEAD", sim and sim["line_sensor"]["x"], "ahead", "line_sensor.x"),
                                            ("sensors_apart_mm", "SENSORS_APART", sim and sim["line_sensor"]["spacing"], "apart", "line_sensor.spacing"),
                                            ("sonar_ahead_mm", "SONAR_AHEAD", sim and sim["ultrasonic"]["x_face"], "sonar", "ultrasonic.x_face"),
                                            ("corner_mm", "CORNER", sim and math.hypot(sim["frame"]["x_front"], sim["frame"]["width"] / 2), None, None),
                                            ("hook_behind_mm", "HOOK_BEHIND", None, None, None)):
        v = m.get("ruler", {}).get(key)
        if v is not None:
            robot[setting] = v
            if fkey:
                fast[fkey] = v
            if gkey:
                gz[gkey] = v
        add(f"ruler: {key}", v, simv, now.get(setting), v, " mm", 3)
    srv = m.get("servo", {})
    for name in ("stow", "pick", "carry", "release"):
        v = srv.get(name)
        if v is not None:
            robot["ARM_" + name.upper()] = v
        add(f"servo angle {name} (arm_test.py)", v, None, now.get("ARM_" + name.upper()), v, note="the simulated arm uses its own model angles")
    if m.get("battery_v") is not None:
        add("battery at the start", m["battery_v"], sim["battery"]["curve_volts"][0] if sim else None, unit=" V", note="below 5.5 V everything is slower: charge")
    return rows, robot, gz, fast


LOG_CHECKS = [  # what the competition program prints, what the simulation gives, what to do when it differs
    (r"floor ([\d.]+) ([\d.]+), tape ([\d.]+) ([\d.]+)", "line sensors floor/tape", lambda g: float(g[2]) - float(g[0]), 0.07, 0.035,
     "contrast tape-floor; simulation 0.075. Below 0.035: sensor too high or the floor too dark"),
    (r"rest: creep (-?[\d.]+)", "gyro creep at rest deg/s", lambda g: abs(float(g[0])), 0.1, 0.3, "simulation below 0.3 deg/s"),
    (r"lost (-?[\d.]+) %", "left wheel skid %", lambda g: float(g[0]), 25, 45, "simulation 25 %; above 45 % set GOOD_WHEEL and lower SPEED"),
    (r"station: (\d+) deep", "station: depth seen mm", lambda g: float(g[0]), 250, 40, "about 250 in the simulation"),
    (r"roadblock; branches", "roadblock found", lambda g: 1, 1, 0, "the roadblock must be seen once"),
]


def compare_log(path):
    text = Path(path).read_text(errors="replace")
    out = ["| Quantity | Robot | Simulation | Note |", "|---|---|---|---|"]
    for pat, name, f, simv, limit, note in LOG_CHECKS:
        got = [f(m.groups()) for m in re.finditer(pat, text)]
        if not got:
            out.append(f"| {name} | not in the log | {simv} | {note} |")
            continue
        v = st.mean(got)
        out.append(f"| {name} | {v:.3g} ({len(got)}x) | {simv} | {note} |")
    states = re.findall(r"STATE (\w+)", text)
    out.append(f"| states reached | {' > '.join(dict.fromkeys(states))} | | the simulation reaches MISSION_COMPLETE |")
    return "\n".join(out)


def main():
    args = sys.argv[1:]
    if args[:1] == ["--log"]:
        print(compare_log(args[1]))
        return
    path = Path(args[0]) if args else DEFAULT
    m = json.loads(path.read_text())
    now, sim = program_settings(), sim_settings()
    rows, robot, gz, fast = derive(m, now, sim)
    fmt = lambda v: "" if v is None else f"{v:.4g}" if isinstance(v, float) else str(v)  # noqa: E731
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    lines = [f"# Calibration transfer {stamp}", "", f"Measurements: `{path.name}`" + (f" ({m.get('note')})" if m.get("note") else ""), "",
             "| Quantity | Real robot | Simulation now | Robot setting now | New robot setting | Real - simulation | Note |", "|---|---|---|---|---|---|---|"]
    lines += ["| " + " | ".join(fmt(v) for v in r) + " |" for r in rows]
    lines += ["", "## For settings.py on the robot", "", "```python"] + [f"{k} = {v}" for k, v in robot.items()] + ["```", "",
              "## For the simulations", "", "Gazebo (any `scripts/robot.sh` command):", "", "```bash", "export ROBOX_SET=\"" + " ".join(f"{k}={v}" for k, v in gz.items()) + "\"", "```", "",
              "Fast simulation:", "", "```bash", "python3 robot_programs/phase7_maze/fast_check.py --part W --robot \"" + " ".join(f"{k}={v}" for k, v in fast.items()) + "\"", "```", "",
              "Then run `python3 robox_testing/run_tests.py` again. Missing measurements stay at the estimate: see NOT MEASURED above.",
              "A simulation success does not guarantee success on the real robot."]
    folder = ROOT / "data" / "calibration"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"transfer_{stamp}.md").write_text("\n".join(lines) + "\n")
    (folder / f"transfer_{stamp}.json").write_text(json.dumps({"rows": rows, "robot": robot, "gazebo": gz, "fast": fast}, indent=1))
    print("\n".join(lines))
    print(f"\nWritten: data/calibration/transfer_{stamp}.md")


if __name__ == "__main__":
    main()
