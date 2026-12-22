"""Runs a MicroPython robot program, unchanged, on the simulated robot in Gazebo.

    bash scripts/robot.sh run-code FILE [ARGUMENTS]
    bash scripts/robot.sh restart

The program may use: time (sleep, sleep_ms, sleep_us, ticks_*), XRPLib.defaults, the XRPLib device classes and
their get_default_...() functions, XRPLib.pid, XRPLib.timeout, and machine.ADC / machine.Pin for the two line
sensors, the button and the LED by board name. Time is simulation time. The user button is pressed for you half a
second after the program first looks at it. While the program runs, a referee prints how far along the route
the robot is; the program itself cannot see that.
"""
import math
import os
import re
import runpy
import sys
import time as real_time
import types

import yaml

from robox_simulation import params
from robox_simulation.adapters import protocol, xrp_sim
from robox_simulation.adapters.speed_control import PID as TimedPID

REACH = 0.13            # m, a route cell counts when the line sensors come this near to its centre
TICKS = 1 << 30         # MicroPython tick counters wrap here


# ------------------------------------------------------------------------ the robot's own Python modules
def micropython_time(robot):
    t = types.ModuleType("time")
    t.sleep = robot.sleep
    t.sleep_ms = lambda ms: robot.sleep(ms / 1000)
    t.sleep_us = lambda us: robot.sleep(us / 1e6)
    t.ticks_ms = lambda: robot.ticks_ms() % TICKS
    t.ticks_us = lambda: robot.ticks_ms() * 1000 % TICKS
    t.ticks_add = lambda ticks, delta: (ticks + delta) % TICKS
    t.ticks_diff = lambda a, b: (a - b + TICKS // 2) % TICKS - TICKS // 2
    t.time = lambda: robot.ticks_ms() // 1000
    t.time_ns = lambda: robot.ticks_ms() * 1000000
    t.monotonic = t.perf_counter = lambda: robot.ticks_ms() / 1000
    t.__getattr__ = lambda name: getattr(real_time, name)       # what is left is only used by Python itself
    return t


def press_button_when_asked(robot):
    first = []

    def pressed():
        if not first:
            first.append(robot.ticks_ms())
            print("run-code: the program waits for the user button; pressing it now", flush=True)
        return 500 <= robot.ticks_ms() - first[0] < 800 or robot._get("button") > 0.5

    def wait():
        while not pressed():
            robot.sleep(0.01)
        while pressed():
            robot.sleep(0.01)

    robot.board.is_button_pressed, robot.board.wait_for_button = pressed, wait


def install(robot):
    """Puts the modules of the robot into Python's module list."""
    modules = {"time": micropython_time(robot)}
    modules["utime"] = modules["time"]

    def device(module, cls, function, get):
        # Device.get_default_device(...) returns the simulated one; so does calling the class
        def make(_cls, *_args, **_kwargs):
            return get(*_args)
        kind = type(cls, (), {"__new__": make, function: classmethod(make)})
        modules.setdefault("XRPLib." + module, types.ModuleType("XRPLib." + module)).__dict__[cls] = kind

    def motor(index=1, *more):
        if more:
            raise NotImplementedError("EncodedMotor with its own pins is not simulated; use get_default_encoded_motor(1 or 2)")
        return {1: robot.left_motor, 2: robot.right_motor}[index]

    device("board", "Board", "get_default_board", lambda *a: robot.board)
    device("encoded_motor", "EncodedMotor", "get_default_encoded_motor", motor)
    device("differential_drive", "DifferentialDrive", "get_default_differential_drive", lambda *a: robot.drivetrain)
    device("imu", "IMU", "get_default_imu", lambda *a: robot.imu)
    device("rangefinder", "Rangefinder", "get_default_rangefinder", lambda *a: robot.rangefinder)
    device("reflectance", "Reflectance", "get_default_reflectance", lambda *a: robot.reflectance)
    device("servo", "Servo", "get_default_servo", lambda *a: robot.servo_one)

    class PID(TimedPID):
        def update(self, error, now_ms=None):
            return super().update(error, robot.ticks_ms() if now_ms is None else now_ms)

    class Timeout:
        def __init__(self, seconds):
            self.end = None if seconds is None else robot.ticks_ms() + seconds * 1000

        def is_done(self):
            return self.end is not None and robot.ticks_ms() > self.end

    for name, value in (("pid", {"PID": PID}), ("timeout", {"Timeout": Timeout}),
                        ("defaults", {n: getattr(robot, n) for n in ("left_motor", "right_motor", "imu", "drivetrain", "rangefinder",
                                                                     "reflectance", "servo_one", "board")})):
        modules["XRPLib." + name] = types.ModuleType("XRPLib." + name)
        modules["XRPLib." + name].__dict__.update(value)
    package = types.ModuleType("XRPLib")
    package.__path__ = []
    modules["XRPLib"] = package

    readings = {"LINE_L": robot.reflectance.get_left, 26: robot.reflectance.get_left,
                "LINE_R": robot.reflectance.get_right, 27: robot.reflectance.get_right}

    class Pin:
        IN, OUT, PULL_UP, PULL_DOWN = 0, 1, 1, 2

        def __init__(self, name, *_args, **_kwargs):
            if name not in (*readings, "BOARD_USER_BUTTON", 22, "LED"):
                raise NotImplementedError(f"pin {name} is not simulated; use the XRPLib classes for motors, servo and sonar")
            self.name = name

        def value(self, v=None):
            if v is not None:
                (robot.board.led_on if v else robot.board.led_off)()
            elif self.name in ("BOARD_USER_BUTTON", 22):
                return 0 if robot.board.is_button_pressed() else 1

        def on(self): self.value(1)
        def off(self): self.value(0)

    class ADC:
        def __init__(self, pin):
            self.read = readings[getattr(pin, "name", pin)]

        def read_u16(self):
            return round(self.read() * 65535)

    modules["machine"] = types.ModuleType("machine")
    modules["machine"].Pin, modules["machine"].ADC = Pin, ADC
    micropython = modules["micropython"] = types.ModuleType("micropython")
    micropython.const = lambda x: x
    sys.modules.update(modules)
    press_button_when_asked(robot)


# --------------------------------------------------------------------------------------------- referee
def world_name(node, limit=10):
    end = real_time.time() + limit
    while real_time.time() < end:
        for topic in node.topic_list():
            m = re.fullmatch(r"/world/([^/]+)/dynamic_pose/info", topic)
            if m:
                return m.group(1)
        real_time.sleep(0.2)
    return None


class Referee:
    """Follows the true position along the route of the field. Progress only; points come in a later phase."""

    def __init__(self, node, world, talk=True):
        from gz.msgs10.pose_v_pb2 import Pose_V
        self.talk, self.reached, self.pose, self.finished, self.t0, self.t, self.info = talk, 0, None, None, None, 0.0, None
        file = os.path.join(params.ROOT, "competition_arena", "generated", world or "", "arena.yaml")
        if world and os.path.exists(file):
            with open(file, encoding="utf8") as f:
                self.info = yaml.safe_load(f)
            self.route, self.names, self.wide = self.info["route"], {}, set()
            for name, j in self.info["junctions"].items():
                self.names[self.route.index(j["at"])] = {"pick": "pick branch", "drop": "drop branch", "entrance": "maze entrance branch",
                                                         "exit": "maze exit branch"}[name]
            for k, g in enumerate(self.info["gaps"], 1):
                a = self.route.index(g["from"])
                self.names[a], self.names[a + 2] = f"start of gap {k}", f"end of gap {k}"
                self.wide.add((a, a + 2))
            if self.info["maze"]:
                self.wide.add((self.route.index(self.info["junctions"]["entrance"]["at"]), self.route.index(self.info["junctions"]["exit"]["at"])))
            node.subscribe(Pose_V, f"/world/{world}/dynamic_pose/info", self._on_pose)

    def _on_pose(self, msg):
        self.t = msg.header.stamp.sec + msg.header.stamp.nsec * 1e-9
        for p in msg.pose:
            if p.name == "robox":
                q = p.orientation
                yaw = math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y ** 2 + q.z ** 2))
                self.pose = p.position.x, p.position.y, yaw
                self._judge(p.position.x + 0.0705 * math.cos(yaw), p.position.y + 0.0705 * math.sin(yaw))

    def _judge(self, x, y):
        if self.t0 is None:
            self.t0 = self.t
        last = len(self.route) - 1
        steps = [self.reached + 1] + [b for a, b in self.wide if a <= self.reached < b]
        for k in sorted(set(steps), reverse=True):
            if k <= last and math.dist((x, y), self.route[k]) < REACH:
                self.reached = k
                if self.talk and k in self.names:
                    print(f"referee: {self.names[k]} reached after {self.t - self.t0:.1f} s", flush=True)
                break
        if self.reached == last and self.finished is None:
            self.finished = self.t - self.t0
            if self.talk:
                print(f"referee: finish reached after {self.finished:.1f} s", flush=True)

    def result(self):
        if not self.info or not self.pose:
            return "referee: this world is not a competition field, nothing to judge"
        x, y, yaw = self.pose
        d = min(self._off(x + 0.0705 * math.cos(yaw), y + 0.0705 * math.sin(yaw), a, b) for a, b in zip(self.route, self.route[1:]))
        return (f"referee: {self.reached} of {len(self.route) - 1} route cells in {self.t - (self.t0 or 0):.1f} s; line sensors are now "
                f"{1000 * d:.0f} mm from the middle of the route")

    @staticmethod
    def _off(x, y, a, b):
        t = max(0.0, min(1.0, ((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / 0.35 ** 2))
        return math.hypot(x - a[0] - t * (b[0] - a[0]), y - a[1] - t * (b[1] - a[1]))


def restart():
    """Everything back to the start, clock at zero."""
    from gz.msgs10.boolean_pb2 import Boolean
    from gz.msgs10.double_v_pb2 import Double_V
    from gz.msgs10.world_control_pb2 import WorldControl
    from gz.transport13 import Node
    node = Node()
    world = world_name(node)
    if not world:
        print("Gazebo is not running. Start a field first: bash scripts/robot.sh arena 2")
        return 1
    order = WorldControl()
    order.reset.all = True
    clock = []
    node.subscribe(Double_V, protocol.STATE_TOPIC, lambda msg: clock.append(msg.data[0]))
    end = real_time.time() + 5
    while not clock and real_time.time() < end:
        real_time.sleep(0.05)
    before = clock[-1] if clock else 0
    node.request(f"/world/{world}/control", order, WorldControl, Boolean, 5000)
    # the answer sometimes gets lost although the restart happened; the clock tells the truth
    while real_time.time() < end + 5:
        if clock and clock[-1] < before:
            print("Back at the start.")
            return 0
        real_time.sleep(0.05)
    print("The restart did not happen. Close Gazebo and start the field again.")
    return 1


def run(file, arguments=()):
    from gz.transport13 import Node
    if not os.path.isfile(file):
        print(f"No such file: {file}")
        return 2
    if not world_name(Node()):
        print("Gazebo is not running. Start a field first in another terminal: bash scripts/robot.sh arena 2")
        return 1
    file = os.path.abspath(file)
    with xrp_sim.Robot() as robot:
        referee_node = Node()
        referee = Referee(referee_node, world_name(referee_node))
        install(robot)
        sys.argv = [file, *arguments]
        sys.path.insert(0, os.path.dirname(file))
        try:
            runpy.run_path(file, run_name="__main__")
        except KeyboardInterrupt:
            print("Stopped by you.")
        except xrp_sim.SimulationStopped as e:
            print(f"The simulation was closed or restarted: {e}")
            return 1
        finally:
            print(referee.result(), flush=True)
    return 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--restart"]:
        sys.exit(restart())
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(run(sys.argv[1], sys.argv[2:]))
