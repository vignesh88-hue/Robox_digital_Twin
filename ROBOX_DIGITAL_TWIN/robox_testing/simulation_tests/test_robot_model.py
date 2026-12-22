#!/usr/bin/env python3
"""Phase 3 robot-model tests.   bash scripts/run.sh python3 robox_testing/simulation_tests/test_robot_model.py

Model checks read the robot description. Simulation checks start the same launch
file the user starts and drive the robot through ROS 2; the true position is read
from Gazebo for judging only. Rulebook checks compare the model with the
competition limits: a FAIL there is a finding about the robot, not a bug here.
Anything that could not run is reported as NOT RUN, never as a pass.
"""
import json
import math
import os
import signal
import subprocess
import sys
import tempfile
import time
import traceback
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "robox_testing"))
from robot_geometry import PARAMS, Robot, urdf_text  # noqa: E402

P = yaml.safe_load(PARAMS.read_text())
RESULTS = []


def check(id_, name, ok, detail):
    """Record one result. `ok` None means the check could not run."""
    status = "NOT RUN" if ok is None else "PASS" if ok else "FAIL"
    RESULTS.append({"id": id_, "name": name, "status": status, "detail": detail})


# ---- model and rulebook checks (no simulator) ------------------------------

def scenario_model():
    r = Robot()
    bad = [n for n, (m, i) in r.inertials().items()
           if m <= 0 or (e := np.linalg.eigvalsh(i))[0] <= 0 or e[0] + e[1] < e[2] * (1 - 1e-6)]
    check("MOD-01", "Every mass and inertia is physically possible", not bad,
          f"{len(r.inertials())} parts checked" + (f"; impossible: {bad}" if bad else ""))

    mass, com = r.mass_and_com()
    margins = {a: r.tip_margin(r.mass_and_com(arm_joint=math.radians(a))[1]) for a in (0, 90, 180)}
    basket = 0.045                     # heaviest basket in the rulebook
    hook = r.poses(arm_joint=math.pi)["hook_link"][:3, 3]
    m180, c180 = r.mass_and_com(arm_joint=math.pi)
    loaded = r.tip_margin((c180 * m180 + hook * basket) / (m180 + basket))
    check("MOD-02", "Centre of mass is inside the wheels and casters, also with a 45 g basket hung out behind",
          min(*margins.values(), loaded) > 0.005,
          f"mass {mass*1000:.0f} g, centre {com[0]*1000:.0f} mm ahead of the axle and {com[2]*1000:.0f} mm high; "
          f"margin before tipping {margins[0]*1000:.0f} mm stowed, {loaded*1000:.0f} mm with the basket behind")

    with tempfile.NamedTemporaryFile("w", suffix=".urdf") as f:
        f.write(urdf_text())
        f.flush()
        out = subprocess.run(["gz", "sdf", "-p", f.name], capture_output=True, text=True, timeout=30)
    import xml.etree.ElementTree as ET
    text, seen = out.stdout[out.stdout.find("<sdf"):], {}
    for c in ET.fromstring(text).iter("collision") if "<sdf" in text else ():
        mu = c.find(".//friction/ode/mu")
        for part in ("left_wheel", "right_wheel", "caster"):
            if part in c.get("name"):
                seen[c.get("name")] = (part, float(mu.text) if mu is not None else None)
    want = {"left_wheel": P["wheel"]["friction_left"]["v"], "right_wheel": P["wheel"]["friction_right"]["v"], "caster": P["caster"]["friction"]["v"]}
    check("MOD-03", "Gazebo receives the friction from the settings file",
          sorted(p for p, _ in seen.values()) == ["caster"] * 2 + ["left_wheel"] * 2 + ["right_wheel"] * 2 and all(v == want[p] for p, v in seen.values()), f"{ {k: v[1] for k, v in seen.items()} }")

    lim = {k: v["v"] for k, v in P["limits"].items()}
    lo, hi = r.size()
    s = (hi - lo) * 1000
    for id_, what, value, limit in (("RULE-01", "length", s[0], lim["max_length"]), ("RULE-02", "width", s[1], lim["max_width"]),
                                    ("RULE-03", "height", s[2], lim["max_height"])):
        check(id_, f"Stowed {what} within the rulebook limit", bool(value <= limit), f"{value:.1f} mm, limit {limit:g} mm")
    radius, part = r.turning_radius(arm_joint=math.pi)
    check("RULE-04", "Turns in place inside the rulebook circle", bool(2000 * radius <= lim["turning_circle"]),
          f"circle {2000*radius:.0f} mm, limit {lim['turning_circle']:g} mm (outermost part: front of {part})")


# ---- simulation ------------------------------------------------------------

class Sim:
    """The launch file plus a ROS node; true poses come straight from Gazebo."""

    def __init__(self, *args):
        import rclpy
        from geometry_msgs.msg import Twist
        from gz.msgs10.pose_v_pb2 import Pose_V
        from gz.transport13 import Node as GzNode
        from nav_msgs.msg import Odometry
        from rclpy.parameter import Parameter
        from sensor_msgs.msg import JointState
        from std_msgs.msg import Float64
        self.rclpy, self.Twist, self.Float64 = rclpy, Twist, Float64
        self.t, self.pose, self.odom, self.arm = 0.0, {}, None, None
        self.log = Path(tempfile.mkdtemp(prefix="robox_model_")) / "launch.log"
        with open(self.log, "wb") as f:
            self.proc = subprocess.Popen(["ros2", "launch", "robox_gazebo", "robot.launch.py", "gui:=false", "drive:=ideal", *args],
                                         stdout=f, stderr=subprocess.STDOUT, start_new_session=True)
        self.gz = GzNode()
        self.gz.subscribe(Pose_V, "/world/robot_view/dynamic_pose/info", self._on_pose)
        rclpy.init()
        self.node = rclpy.create_node("robot_model_test", parameter_overrides=[Parameter("use_sim_time", value=True)])
        self.cmd = self.node.create_publisher(Twist, "cmd_vel", 10)
        self.arm_pub = self.node.create_publisher(Float64, "arm_angle", 10)
        self.node.create_subscription(Odometry, "wheel_odom", self._on_odom, 10)
        self.node.create_subscription(JointState, "joint_states", self._on_joints, 10)
        self.until(lambda: "robox" in self.pose and self.odom and self.arm is not None
                   and self.cmd.get_subscription_count() and self.arm_pub.get_subscription_count(), 45, "the robot to appear")
        self.sleep(1.5)

    def _on_pose(self, msg):
        for p in msg.pose:
            if p.name in ("robox", "basket"):
                q = p.orientation
                yaw = math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y ** 2 + q.z ** 2))
                tilt = math.degrees(math.acos(max(-1, min(1, 1 - 2 * (q.x ** 2 + q.y ** 2)))))
                self.pose[p.name] = np.array([p.position.x, p.position.y, p.position.z, yaw, tilt])
        self.t = msg.header.stamp.sec + msg.header.stamp.nsec / 1e9

    def _on_odom(self, m):
        q = m.pose.pose.orientation
        self.odom = (m.pose.pose.position.x, m.pose.pose.position.y, 2 * math.atan2(q.z, q.w))

    def _on_joints(self, m):
        self.arm = math.degrees(m.position[m.name.index("arm_joint")])

    def spin(self):
        if self.proc.poll() is not None:
            raise RuntimeError("the simulation ended by itself: " + self.log.read_text(errors="replace")[-300:])
        self.rclpy.spin_once(self.node, timeout_sec=0.005)

    def until(self, cond, timeout, what):
        end = time.monotonic() + timeout
        while not cond():
            if time.monotonic() > end:
                raise RuntimeError(f"timed out after {timeout} s waiting for {what}: " + self.log.read_text(errors="replace")[-300:])
            self.spin()

    def run(self, seconds, v=None, w=0.0):
        """Advance simulated time, repeating a drive command if given. Returns the robot poses seen, with time first."""
        end, seen = self.t + seconds, []
        limit = time.monotonic() + 10 * seconds + 20
        while self.t < end:
            if time.monotonic() > limit:
                raise RuntimeError("simulated time is (almost) standing still")
            if v is not None:
                m = self.Twist()
                m.linear.x, m.angular.z = float(v), float(w)
                self.cmd.publish(m)
            self.spin()
            if not seen or self.t > seen[-1][0]:
                seen.append(np.array([self.t, *self.pose["robox"], *self.odom]))
        return np.array(seen)

    def sleep(self, seconds):
        self.run(seconds)

    def set_arm(self, degrees, seconds=1.5):
        self.arm_pub.publish(self.Float64(data=math.radians(degrees)))
        self.run(seconds)
        return self.arm

    def close(self):
        """Stop like Ctrl-C does; return complaints printed while closing."""
        before = len(self.log.read_text(errors="replace"))
        try:
            os.killpg(self.proc.pid, signal.SIGINT)
            self.proc.wait(12)
        except (ProcessLookupError, subprocess.TimeoutExpired):
            pass
        text = self.log.read_text(errors="replace")[before:]
        try:
            os.killpg(self.proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        return [l for l in text.splitlines() if "has died" in l and "exit code -2," not in l]   # -2 = ended by the Ctrl-C itself


def scenario_rest(sim):
    robot, basket = sim.pose["robox"], sim.pose["basket"]
    seen = sim.run(10)
    drift = np.linalg.norm(seen[:, 1:4] - robot[:3], axis=1).max() * 1000
    check("SIM-01", "Robot stands still for 10 s", drift < 1 and seen[:, 5].max() < 0.5 and abs(seen[-1, 3]) < 0.002,
          f"moved {drift:.3f} mm, tilt {seen[:, 5].max():.3f} deg, height error {seen[-1, 3]*1000:.3f} mm")
    now = sim.pose["basket"]
    moved = np.linalg.norm(now[:3] - basket[:3]) * 1000
    check("SIM-02", "Basket stands still for 10 s", moved < 1 and now[4] < 0.5, f"moved {moved:.3f} mm, tilt {now[4]:.3f} deg")


def scenario_arm(sim):
    got = {a: sim.set_arm(a) for a in (90, 180, 45, 0)}
    err = max(abs(got[a] - a) for a in got)
    check("SIM-03", "Arm reaches 90, 180, 45 and 0 degrees", err < 2, ", ".join(f"{a}->{v:.1f}" for a, v in got.items()))
    high, low = sim.set_arm(270), sim.set_arm(-60, 2)
    check("SIM-04", "Arm stays within the servo range when told to go further", abs(high - 180) < 2 and abs(low) < 2,
          f"270 -> {high:.1f}, -60 -> {low:.1f} deg")
    sim.set_arm(0)
    start = sim.t
    sim.arm_pub.publish(sim.Float64(data=math.pi))
    sim.until(lambda: sim.arm > 170, 10, "the arm to swing over")
    took, seen = sim.t - start, sim.run(1)
    check("SIM-05", "Swinging the arm at full speed does not lift or move the robot",
          seen[:, 5].max() < 1 and np.hypot(*(seen[-1, 1:3])) < 0.005,
          f"0 to 170 deg in {took:.2f} s, tilt {seen[:, 5].max():.2f} deg, robot moved {np.hypot(*seen[-1, 1:3])*1000:.2f} mm")


def scenario_straight(sim):
    seen = sim.run(6, v=0.2)
    fast = seen[seen[:, 0] > seen[0, 0] + 1]
    speed = (fast[-1, 1] - fast[0, 1]) / (fast[-1, 0] - fast[0, 0])
    side, yaw = abs(seen[-1, 2]) * 1000, abs(math.degrees(seen[-1, 4]))
    check("SIM-06", "Drives straight at the requested speed", abs(speed - 0.2) < 0.01 and side < 10 and yaw < 1,
          f"asked 0.200 m/s, got {speed:.3f} m/s; {seen[-1, 1]:.2f} m driven, {side:.1f} mm sideways, {yaw:.2f} deg off")
    slip = abs(seen[-1, 6] - seen[-1, 1]) / seen[-1, 1]
    check("SIM-07", "Wheel odometry agrees with the true distance on a clean floor", slip < 0.03,
          f"wheels say {seen[-1, 6]:.3f} m, true {seen[-1, 1]:.3f} m ({slip*100:.1f} % apart)")
    x0 = sim.pose["robox"][0]                    # stop sending: the robot must stop by itself
    after = sim.run(2)
    dist, still = (after[-1, 1] - x0) * 1000, after[after[:, 0] > after[-1, 0] - 0.5]
    creep = np.ptp(still[:, 1]) * 1000
    check("SIM-08", "Stops by itself when drive commands stop arriving", creep < 0.5 and dist < 250,
          f"stopped {dist:.0f} mm after the last command (time-out {P['drive_command_timeout_s']['v']} s), then moved {creep:.2f} mm")
    top = P["wheel"]["max_speed_m_s"]["v"]
    seen = np.vstack([sim.run(2, v=1.0), sim.run(1, v=0.0)])
    v = np.diff(seen[:, 1]) / np.maximum(np.diff(seen[:, 0]), 1e-3)
    n = np.median(v[(seen[1:, 0] > seen[0, 0] + 1) & (seen[1:, 0] < seen[0, 0] + 1.9)])
    check("SIM-09", "Too-fast command is limited, full-speed start and stop keep all wheels down",
          abs(n - top) < 0.05 * top and seen[:, 5].max() < 1, f"asked 1.0 m/s, got {n:.3f} (limit {top}); largest tilt {seen[:, 5].max():.2f} deg")


def scenario_turn(sim):
    seen = sim.run(5, v=0.0, w=1.5)
    seen = np.vstack([seen, sim.run(1, v=0.0)])
    true, odom = np.unwrap(seen[:, 4]), np.unwrap(seen[:, 8])
    t = seen[:, 0] - seen[0, 0]
    mid = (t > 1) & (t < 4.8)
    rate = np.polyfit(t[mid], true[mid], 1)[0]
    centre = np.hypot(seen[:, 1], seen[:, 2]).max() * 1000
    check("SIM-10", "Turns in place about the middle of the axle", abs(rate - 1.5) < 0.09 and centre < 10,
          f"asked 1.50 rad/s, got {rate:.3f}; turned {math.degrees(true[-1]):.0f} deg, axle centre wandered at most {centre:.1f} mm")
    a, b = true[-1] - true[0], odom[-1] - odom[0]
    check("SIM-11", "Wheel odometry agrees with the true turn", abs(b - a) < 0.05 * abs(a),
          f"wheels say {math.degrees(b):.0f} deg, true {math.degrees(a):.0f} deg")


SCENARIOS = {"model": (scenario_model, None, ["MOD-01..03", "RULE-01..04"]),
             "rest": (scenario_rest, ["basket:=true"], ["SIM-01..02"]),
             "arm": (scenario_arm, [], ["SIM-03..05"]),
             "straight": (scenario_straight, [], ["SIM-06..09"]),
             "turn": (scenario_turn, [], ["SIM-10..11"])}


def worker(name, out):
    func, args, ids = SCENARIOS[name]
    sim = None
    try:
        if args is None:
            func()
        else:
            sim = Sim(*args)
            func(sim)
    except Exception as e:                       # report, never hide
        traceback.print_exc()
        check(ids[-1], f"Rest of the '{name}' checks", None, f"{type(e).__name__}: {str(e)[-300:]}")
    finally:
        if sim:
            died = sim.close()
            check(f"END-{name}", "Simulation closes without a crash", not died, "; ".join(died)[:200] or "clean")
    Path(out).write_text(json.dumps(RESULTS))
    os._exit(0)                                  # skip Gazebo's Python teardown


def main():
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    def start(item):
        i, name = item
        with tempfile.TemporaryDirectory(prefix="robox_model_") as d:
            out, log = Path(d) / "r.json", Path(d) / "log"
            # this file tests the perfect drive; the skidding left wheel is tested in test_arena.py
            env = {**os.environ, "ROBOX_SET": "wheel.friction_left=0.9 wheel.slip_left=0", "ROS_DOMAIN_ID": str(80 + i), "GZ_PARTITION": f"robox_model_{os.getpid()}_{i}"}
            with open(log, "wb") as f:
                try:
                    subprocess.run([sys.executable, __file__, "--worker", name, str(out)], env=env, stdout=f,
                                   stderr=subprocess.STDOUT, timeout=240)
                except subprocess.TimeoutExpired:
                    pass
            if out.exists():
                return json.loads(out.read_text())
            return [{"id": SCENARIOS[name][2][0], "name": f"'{name}' checks", "status": "NOT RUN",
                     "detail": log.read_text(errors="replace")[-300:]}]

    with ThreadPoolExecutor(5) as pool:
        results = [r for part in pool.map(start, enumerate(SCENARIOS)) for r in part]
    order = {"MOD": 0, "SIM": 1, "END": 2, "RULE": 3}
    results.sort(key=lambda r: (order[r["id"].split("-")[0]], r["id"]))
    base = ROOT / "data" / "logs" / f"robot_model_{stamp}"
    base.with_suffix(".json").write_text(json.dumps(results, indent=1))
    rows = [f"| {r['id']} | {r['name']} | **{r['status']}** | {r['detail'].replace(chr(10), ' ').replace('|', '/')} |" for r in results]
    base.with_suffix(".md").write_text(f"# Robot model test, {stamp}\n\n| ID | Check | Result | Measured |\n|---|---|---|---|\n" + "\n".join(rows) + "\n")
    for r in results:
        print(f"{r['status']:8}{r['id']:13}{r['name']}\n{'':21}{r['detail']}")
    model = [r for r in results if not r["id"].startswith("RULE")]
    rules = [r for r in results if r["id"].startswith("RULE")]
    ok = lambda rs: sum(r["status"] == "PASS" for r in rs)  # noqa: E731
    print(f"\nRobot model: {ok(model)} of {len(model)} passed.  Rulebook limits: {ok(rules)} of {len(rules)} met.\nReport: {base}.md")
    return 0 if ok(model) == len(model) else 1


if __name__ == "__main__":
    if sys.argv[1:2] == ["--worker"]:
        worker(*sys.argv[2:4])
    sys.exit(main())
