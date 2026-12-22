#!/usr/bin/env python3
"""Phase 1 environment tests. Run inside Ubuntu:  python3 scripts/03_test_environment.py

Every test starts the real programs and checks what they produce. A test that
could not run is reported as NOT RUN, never as a pass. Each test gets its own
ROS domain and Gazebo partition, so tests can run side by side, and only
processes started here are stopped. GUI tests open windows for a few seconds.
"""
import argparse, concurrent.futures as cf, json, os, platform, re, shlex
import signal, subprocess, tempfile, time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SETUP = Path("/opt/ros/jazzy/setup.bash")
ENV_SH = ROOT / "scripts" / "env.sh"
CMD_TOPIC = "/model/vehicle_blue/cmd_vel"
ODOM_TOPIC = "/model/vehicle_blue/odometry"


class Failed(Exception):
    pass


class NotRun(Exception):
    pass


class Session:
    """Runs commands in one isolated ROS domain / Gazebo partition."""

    def __init__(self, index):
        self.env = {**os.environ, "ROS_DOMAIN_ID": str(60 + index),
                    "GZ_PARTITION": f"robox_env_{os.getpid()}_{index}", "PYTHONUNBUFFERED": "1"}
        self.dir = Path(tempfile.mkdtemp(prefix="robox_env_"))
        self.procs = []

    def _popen(self, cmd, out):
        shell = f"source {shlex.quote(str(ENV_SH))} && exec {cmd}"
        return subprocess.Popen(["bash", "-c", shell], stdout=out, stderr=subprocess.STDOUT,
                                env=self.env, start_new_session=True)

    def start(self, name, cmd):
        log = self.dir / f"{name}.log"
        with open(log, "wb") as f:
            proc = self._popen(cmd, f)
        self.procs.append(proc)
        return proc, log

    def run(self, cmd, timeout):
        """Return (exit code or None on timeout, output)."""
        log = self.dir / f"run_{time.monotonic_ns()}.log"
        with open(log, "wb") as f:
            proc = self._popen(cmd, f)
        self.procs.append(proc)
        try:
            code = proc.wait(timeout)
        except subprocess.TimeoutExpired:
            self._stop(proc)
            code = None
        return code, log.read_text(errors="replace")

    @staticmethod
    def _stop(proc):
        # Signal the whole group: `gz sim` and `ros2 run` leave children behind.
        for sig, wait in ((signal.SIGINT, 3), (signal.SIGKILL, 2)):
            try:
                os.killpg(proc.pid, sig)
            except ProcessLookupError:
                break
            try:
                proc.wait(wait)
            except subprocess.TimeoutExpired:
                pass
            time.sleep(0.2)
        proc.poll()

    def close(self):
        for proc in reversed(self.procs):
            self._stop(proc)


def tail(text, n=4):
    return " | ".join([l.strip() for l in text.splitlines() if l.strip()][-n:])[-600:]


def wait_for(check, timeout, what):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        value = check()
        if value:
            return value
        time.sleep(0.5)
    raise Failed(f"timed out after {timeout} s waiting for {what}")


# ---- tests ---------------------------------------------------------------

def t_ros_install(s):
    code, out = s.run("ros2 pkg list", 30)
    if code != 0:
        raise Failed(f"`ros2 pkg list` returned {code}: {tail(out)}")
    have = set(out.split())
    need = {"rclcpp", "rclpy", "rviz2", "xacro", "robot_state_publisher", "ros_gz_sim",
            "ros_gz_bridge", "demo_nodes_cpp", "demo_nodes_py"}
    if need - have:
        raise Failed(f"missing packages: {sorted(need - have)}")
    code, ver = s.run("gz sim --versions", 20)
    if code != 0 or not re.search(r"^8\.", ver, re.M):
        raise Failed(f"expected Gazebo Sim 8.x (Harmonic), got: {tail(ver)}")
    return f"{len(have)} ROS packages found; Gazebo Sim {ver.split()[-1]} (Harmonic)"


def t_pubsub(s):
    s.start("talker", "ros2 run demo_nodes_cpp talker")
    _, log = s.start("listener", "ros2 run demo_nodes_py listener")
    n = wait_for(lambda: (c := log.read_text(errors="replace").count("I heard")) >= 3 and c,
                 25, "3 messages from the C++ talker to reach the Python listener")
    return f"Python node received {n} messages from C++ node"


def t_gazebo_server(s):
    began = time.monotonic()
    code, out = s.run("gz sim -s -r -v 2 --iterations 2000 empty.sdf", 45)
    if code != 0:
        raise Failed(f"server returned {code}: {tail(out)}")
    return f"2000 physics steps completed, exit code 0, {time.monotonic() - began:.1f} s including startup"


def t_gazebo_gui(s):
    proc, log = s.start("gz_gui", "gz sim -r -v 3 shapes.sdf")

    def window_up():
        if proc.poll() is not None:
            raise Failed(f"Gazebo exited with {proc.returncode}: {tail(log.read_text(errors='replace'))}")
        return "/gui/" in s.run("gz service -l", 8)[1]     # offered by the GUI process, not the server

    wait_for(window_up, 40, "the Gazebo window to offer its /gui services")
    time.sleep(5)
    text = log.read_text(errors="replace")
    if proc.poll() is not None or re.search(r"segmentation fault|unable to create the rendering|OGRE EXCEPTION", text, re.I):
        raise Failed(f"Gazebo window failed after opening: {tail(text)}")
    return "window process started, offered GUI services and stayed up (picture must be checked by eye)"


def t_rviz(s):
    proc, log = s.start("rviz", "rviz2")

    def ready():
        text = log.read_text(errors="replace")
        if proc.poll() is not None:
            raise Failed(f"RViz2 exited with {proc.returncode}: {tail(text)}")
        return re.search(r"OpenGl version: (.+)", text)

    gl = wait_for(ready, 30, "RViz2 to create its OpenGL context").group(1).strip()
    time.sleep(3)
    if proc.poll() is not None:
        raise Failed(f"RViz2 exited with {proc.returncode} after opening")
    return f"started and stayed up; OpenGL {gl}"


def t_bridge(s):
    s.start("gz", "gz sim -s -r -v 2 empty.sdf")
    s.start("bridge", "ros2 run ros_gz_bridge parameter_bridge /clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock")

    def clock():
        m = re.search(r"sec: (\d+)\s+nanosec: (\d+)", s.run("ros2 topic echo --once /clock rosgraph_msgs/msg/Clock", 15)[1])
        return m and int(m[1]) + int(m[2]) / 1e9

    first = wait_for(clock, 40, "Gazebo's clock to arrive in ROS 2")
    second = wait_for(clock, 20, "a second clock message")
    if second <= first:
        raise Failed(f"simulation clock is not advancing ({first} then {second})")
    return f"simulation clock read from ROS 2 advanced from {first:.2f} s to {second:.2f} s"


def t_diff_drive(s):
    s.start("gz", "gz sim -s -r -v 2 diff_drive.sdf")
    s.start("bridge", f"ros2 run ros_gz_bridge parameter_bridge "
                      f"{CMD_TOPIC}@geometry_msgs/msg/Twist]gz.msgs.Twist "
                      f"{ODOM_TOPIC}@nav_msgs/msg/Odometry[gz.msgs.Odometry")

    def x():
        # YAML order: header, child_frame_id, pose.pose.position.x
        m = re.search(r"position:\s+x: (\S+)", s.run(f"ros2 topic echo --once {ODOM_TOPIC} nav_msgs/msg/Odometry", 15)[1])
        return m and (float(m[1]),)

    rest1 = wait_for(x, 40, "odometry from the example robot")[0]
    rest2 = wait_for(x, 20, "a second odometry message")[0]
    if abs(rest2 - rest1) > 0.02:
        raise Failed(f"robot moved without a command ({rest1:.3f} to {rest2:.3f} m)")
    code, out = s.run(f"ros2 topic pub -r 10 -t 30 -w 1 {CMD_TOPIC} geometry_msgs/msg/Twist "
                      "'{linear: {x: 0.5}}'", 25)
    if code != 0:
        raise Failed(f"publishing the drive command returned {code}: {tail(out)}")
    moved = wait_for(x, 20, "odometry after driving")[0] - rest2
    if moved < 0.3:
        raise Failed(f"commanded 0.5 m/s forward for about 3 s but odometry moved only {moved:.3f} m")
    return f"stationary at rest, then drove {moved:.2f} m forward on a ROS 2 command"


def t_rendered_sensor(s):
    s.start("gz", "gz sim -s -r -v 2 --headless-rendering gpu_lidar_sensor.sdf")

    def scan():
        out = s.run("gz topic -e -n 1 -t /lidar", 10)[1]
        return sum(1 for r in re.findall(r"^\s*ranges: (\S+)", out, re.M) if r not in ("inf", "nan")) or None

    n = wait_for(scan, 45, "a lidar scan with at least one real distance")
    return f"rendered range sensor returned {n} finite distances (the simulated ultrasonic will rely on this)"


# id, name, function, opens a window?, asked for in the project spec?
TESTS = [
    ("ENV-01", "ROS 2 and Gazebo installed", t_ros_install, False, True),
    ("ENV-02", "ROS 2 publisher/subscriber", t_pubsub, False, True),
    ("ENV-03", "Gazebo physics server", t_gazebo_server, False, True),
    ("ENV-04", "Gazebo window", t_gazebo_gui, True, True),
    ("ENV-05", "RViz2 window", t_rviz, True, True),
    ("ENV-06", "Gazebo to ROS 2 communication", t_bridge, False, True),
    ("ENV-07", "Differential-drive example robot", t_diff_drive, False, True),
    ("ENV-08", "Rendered range sensor (extra)", t_rendered_sensor, False, False),
]


def execute(index, no_gui):
    tid, name, func, gui, required = TESTS[index]
    rec = {"id": tid, "name": name, "required": required}
    began = time.monotonic()
    session = None
    try:
        if not SETUP.exists():
            raise NotRun("ROS 2 Jazzy is not installed")
        if gui and no_gui:
            raise NotRun("skipped with --no-gui")
        if gui and not os.environ.get("DISPLAY"):
            raise NotRun("no display available")
        session = Session(index)
        rec["logs"] = str(session.dir)
        rec["detail"], rec["result"] = func(session), "PASS"
    except NotRun as e:
        rec["result"], rec["detail"] = "NOT RUN", str(e)
    except Failed as e:
        rec["result"], rec["detail"] = "FAIL", str(e)
    except Exception as e:                      # a broken test is a failure, not a pass
        rec["result"], rec["detail"] = "FAIL", f"{type(e).__name__}: {e}"
    finally:
        if session:
            session.close()
    rec["seconds"] = round(time.monotonic() - began, 1)
    print(f"{rec['result']:8}{tid}  {name}: {rec['detail']}", flush=True)
    return rec


def opengl_renderer():
    try:
        out = subprocess.run(["bash", "-c", f"source {shlex.quote(str(ENV_SH))} && glxinfo -B"], capture_output=True, text=True, timeout=15).stdout
        return re.search(r"OpenGL renderer string: (.+)", out)[1]
    except Exception:
        return "unknown (glxinfo unavailable)"


def main():
    ap = argparse.ArgumentParser(description="Phase 1 environment tests")
    ap.add_argument("--no-gui", action="store_true", help="skip the tests that open windows")
    args = ap.parse_args()

    headless = [i for i, t in enumerate(TESTS) if not t[3]]
    windowed = [i for i, t in enumerate(TESTS) if t[3]]
    results = {}
    with cf.ThreadPoolExecutor(3) as pool:
        results.update(zip(headless, pool.map(lambda i: execute(i, args.no_gui), headless)))
    for i in windowed:                          # one at a time: they share the graphics card
        results[i] = execute(i, args.no_gui)
    records = [results[i] for i in range(len(TESTS))]

    ok = all(r["result"] == "PASS" for r in records if r["required"])
    now = datetime.now()
    report = {"time": now.isoformat(timespec="seconds"), "kernel": platform.release(),
              "opengl_renderer": opengl_renderer(), "required_tests_passed": ok, "tests": records}
    out = ROOT / "data" / "logs"
    out.mkdir(parents=True, exist_ok=True)
    stem = out / f"env_test_{now:%Y%m%d_%H%M%S}"
    stem.with_suffix(".json").write_text(json.dumps(report, indent=2) + "\n")
    rows = "\n".join("| {id} | {name} | {result} | {seconds} | {d} |".format(d=r["detail"].replace("|", "/"), **r) for r in records)
    stem.with_suffix(".md").write_text(
        f"# Environment test report\n\n{report['time']}, kernel {report['kernel']}  \n"
        f"OpenGL renderer: {report['opengl_renderer']}  \n"
        f"All required tests passed: **{'yes' if ok else 'no'}**\n\n"
        f"| ID | Test | Result | Seconds | Detail |\n|---|---|---|---|---|\n{rows}\n")
    print(f"\nOpenGL renderer: {report['opengl_renderer']}")
    print(f"All required tests passed: {'yes' if ok else 'NO'}\nReport: {stem}.md")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
