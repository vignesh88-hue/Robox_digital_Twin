"""Checks the competition fields.

    bash scripts/robot.sh test-arena [rules] [gazebo]

rules   many fields of every level against the arena rules, and wrong fields that must be refused
gazebo  one field of each level in Gazebo: robot, sensors, walls, obstacles, left wheel, program runner

It checks the simulator. It does not judge the robot program: how far LineFollowerV2 gets is only written down.
"""
import json
import math
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "robox_testing")]
from competition_arena import rules  # noqa: E402
from competition_arena.levels import PIECES  # noqa: E402
from competition_arena.make_arena import make  # noqa: E402
from robox_simulation import params  # noqa: E402

RESULTS = []
FIELDS = {1: 20, 2: 60, 3: 60, 4: 40}


def check(id_, name, ok, detail):
    RESULTS.append({"id": id_, "name": name, "status": "PASS" if ok else "FAIL", "detail": detail})


# ------------------------------------------------------------------------------------ rules, no Gazebo
def one_field(job):
    level, seed = job
    with tempfile.TemporaryDirectory() as d:
        _, info, results = make(level, seed, folder=d)
        text = Path(d, "world.sdf").read_text() + Path(d, "arena.yaml").read_text()
    return level, seed, len(results), [f"{a}: {b}" for a, b, ok in results if not ok], hash(text), info["maze"] and info["maze"]["shortest_moves"], len(info["route"])


def test_rules():
    jobs = [(level, seed) for level, n in FIELDS.items() for seed in range(1, n + 1)]
    with ProcessPoolExecutor(4) as pool:
        done = list(pool.map(one_field, jobs[::-1]))
    for level, n in FIELDS.items():
        mine = [r for r in done if r[0] == level]
        bad = [f"field {r[1]} {r[3]}" for r in mine if r[3]]
        check(f"ARE-0{level}", f"Level {level}: {n} fields follow the arena rules", len(mine) == n and not bad,
              f"{sum(r[2] for r in mine)} rule checks, {len(bad)} fields refused {bad[:2] or ''}; route {min(r[6] for r in mine)} to {max(r[6] for r in mine)} cells"
              + (f"; shortest maze way {min(r[5] for r in mine)} to {max(r[5] for r in mine)} moves" if level > 1 else ""))
        if level > 1:
            check(f"ARE-1{level}", f"Level {level}: every number gives another field", len({r[4] for r in mine}) == n, f"{len({r[4] for r in mine})} different of {n}")
    with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
        make(4, 7, folder=a), make(4, 7, folder=b)
        same = all(Path(a, f).read_bytes() == Path(b, f).read_bytes() for f in ("world.sdf", "arena.yaml", "map.svg"))
    check("ARE-15", "The same number gives exactly the same field", same, "level 4 field 7 made twice, files " + ("equal" if same else "different"))

    # the checker must refuse wrong fields
    with tempfile.TemporaryDirectory() as d:
        make(3, 1, folder=d)
        _, info, _ = make(3, 1, folder=d)
        world, good = Path(d, "world.sdf"), Path(d, "world.sdf").read_text()
        part = lambda name: re.search(rf'      <visual name="{name}">.*\n', good).group(0)
        obstacle = re.search(r'    <model name="obstacle_0"><pose>(\S+) (\S+)', good)
        shifted = good.replace(obstacle.group(0), f'    <model name="obstacle_0"><pose>{float(obstacle.group(1)) + 0.13} {float(obstacle.group(2)) + 0.13}')
        wrong = {"tape across an empty cell": (good.replace(part("tape_finish"), part("tape_finish") + re.sub(r"<pose>\S+ \S+", "<pose>0.17 0.17", part("tape_finish"))), "C1"),
                 "no finish square": (good.replace(part("tape_finish"), ""), "C20"),
                 "obstacle 18 cm out of place": (shifted, "C7"),
                 "one bar of the maze entrance missing": (good.replace(part("tape_entrance_bar_2"), ""), "C16"),
                 "no stop bar at the pick station": (good.replace(part("tape_pick_bar"), ""), "C12"),
                 "roadblock missing": (good.replace(part("roadblock_0"), ""), "C13"),
                 "maze outer wall missing": (good.replace(part(r"maze_x5_0"), ""), "C15"),
                 "maze walls 100 mm high": (good.replace(" 0.15</size>", " 0.1</size>"), "C14")}
        missed = []
        for what, (text, rule) in wrong.items():
            world.write_text(text)
            if text == good or rule not in {r for r, _, ok in rules.check(str(world), info) if not ok}:
                missed.append(what)
    check("ARE-16", "The rule check refuses wrong fields", not missed, f"{len(wrong) - len(missed)} of {len(wrong)} faults found" + (f"; missed: {missed}" if missed else ""))


# ------------------------------------------------------------------------------------------ in Gazebo
def place_ahead(rig, p, d, back):
    """Robot axle `back` metres before point p, facing direction d."""
    rig.place(p[0] - d[0] * back, p[1] - d[1] * back, math.degrees(math.atan2(d[1], d[0])), settle=0.4)


def median_cm(rig):
    values = []
    for _ in range(15):
        values.append(rig.robot.rangefinder.distance())
        rig.robot.sleep(0.05)
    return sorted(values)[7]


def field_in_gazebo(level, number):
    from simulation_rig import Rig
    folder, info, _ = make(level, 1)
    s = params.load(info["settings"])
    ls, mid = s["line_sensor"], (s["line_sensor"]["white"] + s["line_sensor"]["black"]) / 2
    tag = f"L{level}"
    with Rig(number, os.path.basename(folder), extra=("arena:=" + folder,)) as rig:
        b = rig.robot
        b.sleep(1)
        x, y, _, yaw = rig.pose
        turn = abs(math.atan2(math.sin(yaw - info["start"][2]), math.cos(yaw - info["start"][2])))
        check(tag + "-01", f"Level {level}: robot stands at the start, facing along the line", math.dist((x, y), info["start"][:2]) < 0.005 and turn < 0.03,
              f"{1000 * math.dist((x, y), info['start'][:2]):.1f} mm and {math.degrees(turn):.1f} deg away")
        volts = b.board.get_battery_voltage()
        check(tag + "-02", f"Level {level}: battery starts as used as the level says", (volts > 6.1) if level == 2 and s["battery"]["used"] < 0.02 else 4.0 < volts < 6.3,
              f"{volts:.2f} V with {100 * s['battery']['used']:.0f} % used")
        route = info["route"]
        for k, g in enumerate(info["gaps"], 1):
            d = [(q - p) / 0.7 for p, q in zip(g["from"], g["to"])]
            true = math.dist(g["from"], g["obstacle"]) - 0.06 + 0.0605 - 0.1145
            place_ahead(rig, g["from"], d, 0.0605)
            got = median_cm(rig)
            check(f"{tag}-0{2 + k}", f"Level {level}: sonar sees the obstacle from the start of gap {k}", abs(got - 100 * true) < 2.5, f"{got:.1f} cm, true {100 * true:.1f} cm")
        for name, j in info["junctions"].items():
            d = (round(math.cos(j["yaw"])), round(math.sin(j["yaw"])))
            along = 0.175 if name in ("pick", "drop") else 0.126
            place_ahead(rig, (j["at"][0] + d[0] * along, j["at"][1] + d[1] * along), d, 0.0705)
            left, right = [], []
            for _ in range(20):
                left.append(b.reflectance.get_left())
                right.append(b.reflectance.get_right())
                b.sleep(0.01)
            left, right = sum(left) / 20, sum(right) / 20
            allowed = ls["glare_share"] > 0 and min(left, right) > ls["white"]      # a shiny patch may lie here
            check(f"{tag}-{name}", f"Level {level}: both sensors see the bar of the {name} branch", min(left, right) > mid or allowed,
                  f"left {left:.3f}, right {right:.3f} (white {ls['white']:.3f}, black {ls['black']:.3f})")
        j = info["junctions"]["entrance"]
        i = route.index(j["at"])
        d = [round((q - p) / 0.35) for p, q in zip(route[i], route[i + 1])]
        place_ahead(rig, route[i], d, 0.0705)
        got = median_cm(rig)
        check(tag + "-08", f"Level {level}: sonar sees the roadblock from the maze entrance branch", 15 < got < 105, f"{got:.1f} cm")
    follow(level, number, folder, 30)


def follow(level, number, folder, seconds):
    from simulation_rig import Rig
    with Rig(number, os.path.basename(folder), extra=("arena:=" + folder,)):
        p = subprocess.run([sys.executable, "-m", "robox_simulation.run_code", "scripts/follow_line_v2.py", str(seconds)],
                           cwd=ROOT, capture_output=True, text=True, timeout=240)
    last = p.stdout.strip().splitlines()[-2:]
    check(f"RUN-0{level}", f"{os.path.basename(folder)}: LineFollowerV2 runs unchanged and the referee follows it", p.returncode == 0 and "route cells" in p.stdout,
          " / ".join(last) + (p.stderr[-300:] if p.returncode else ""))


def practice(number):
    from simulation_rig import Rig
    folder, info, _ = make(1, 1, piece="line")
    for name, settings in (("with the left wheel problem", ""), ("without it", "wheel.friction_left=0.9 wheel.slip_left=0 motor.gain_right=1.0")):
        with Rig(number, os.path.basename(folder), settings=settings, extra=("arena:=" + folder,)) as rig:
            b, d, p = rig.robot, rig.robot.drivetrain, rig.pose
            d.reset_encoder_position()
            d.set_effort(0.6, 0.6)
            b.sleep(1.5)
            d.stop()
            b.sleep(0.5)
            q = rig.pose
            left, right = d.get_left_encoder_position(), d.get_right_encoder_position()
            half = 7.75
            bend = math.atan2(math.sin(q[3] - p[3]), math.cos(q[3] - p[3]))
            path = 100 * math.dist(p[:2], q[:2])
            skid = 100 * (left - (path - bend * half)) / left, 100 * (right - (path + bend * half)) / right
            if not settings:
                first = skid
                check("SKID-01", "Same effort on both motors: the left wheel skids more than the right", skid[0] > skid[1] + 1,
                      f"left wheel turned {left:.1f} cm, right {right:.1f} cm, robot moved {path:.1f} cm and turned {math.degrees(bend):.1f} deg; lost by skidding: left {skid[0]:.1f} %, right {skid[1]:.1f} %")
            else:
                check("SKID-02", "Without the problem both wheels skid the same", abs(skid[0] - skid[1]) < 1 and skid[0] < first[0],
                      f"lost by skidding: left {skid[0]:.1f} %, right {skid[1]:.1f} %, robot turned {math.degrees(bend):.1f} deg")
    run = lambda *a: subprocess.run([sys.executable, "-m", "robox_simulation.run_code", *a], cwd=ROOT, capture_output=True, text=True, timeout=120)
    with Rig(number, os.path.basename(folder), extra=("arena:=" + folder,)) as rig:
        p = run("robox_testing/simulation_tests/sample_program.py")
        check("RUN-05", "A program with XRPLib, machine and time runs unchanged", p.returncode == 0 and "SAMPLE OK" in p.stdout, (p.stdout + p.stderr)[-250:])
        away = 100 * math.dist(rig.pose[:2], info["start"][:2])
        p = run("--restart")
        import time
        time.sleep(1)
        back = 100 * math.dist(rig.pose[:2], info["start"][:2])
        check("RUN-06", "The restart command puts the robot back to the start", p.returncode == 0 and away > 20 and back < 0.5, f"{away:.1f} cm away before, {back:.1f} cm after")
    follow(1, number, folder, 15)


WORKERS = {"practice": practice, **{f"level{k}": (lambda n, k=k: field_in_gazebo(k, n)) for k in (2, 3, 4)}}


def test_gazebo():
    def start(item):
        i, name = item
        import time
        time.sleep(5 * i)                       # starting all at once overloads the computer
        with tempfile.TemporaryDirectory(prefix="robox_arena_") as d:
            out = Path(d) / "r.json"
            p = subprocess.run([sys.executable, __file__, "--worker", name, str(i + 1), str(out)], capture_output=True, text=True, timeout=400)
            got = json.loads(out.read_text()) if out.exists() else []
        if p.returncode:
            got.append({"id": name, "name": f"{name}: test program ended early", "status": "NOT RUN", "detail": p.stderr[-400:]})
        return got

    with ThreadPoolExecutor(4) as pool:
        for part in pool.map(start, enumerate(WORKERS)):
            RESULTS.extend(part)


def main(names):
    parts = {"rules": test_rules, "gazebo": test_gazebo}
    if set(names) - set(parts):
        print("Choose from: rules gazebo")
        return 2
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    for name in names or parts:
        parts[name]()
    base = ROOT / "data" / "logs" / f"arena_{stamp}"
    clean = lambda t: t.replace("\n", " ").replace("|", "/")
    base.with_suffix(".md").write_text(f"# Arena test, {stamp}\n\n| ID | Check | Result | Measured |\n|---|---|---|---|\n" + "".join(
        f"| {r['id']} | {r['name']} | **{r['status']}** | {clean(r['detail'])} |\n" for r in RESULTS))
    for r in RESULTS:
        print(f"{r['status']:8}{r['id']:14}{r['name']}\n{'':16}{r['detail']}")
    passed = sum(r["status"] == "PASS" for r in RESULTS)
    print(f"\nArena: {passed} of {len(RESULTS)} passed.\nReport: {base}.md")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    if sys.argv[1:2] == ["--worker"]:
        try:
            WORKERS[sys.argv[2]](int(sys.argv[3]))
        finally:
            Path(sys.argv[4]).write_text(json.dumps(RESULTS))
    else:
        sys.exit(main(sys.argv[1:]))
