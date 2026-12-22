"""Starts a robot program in the simulation for try_fields.py. Not for the robot.

    sim_start.py START_FILE
Two things of the real robot that the simulated one lacks can be added with the environment variable TRY_ROBOT:
  yaw=1.01513    the gyro reads this much too far        sonar_ms=30    every sonar reading takes this much longer
Any name of settings.py can be changed there as well: SENSOR_AHEAD=80
"""
import os
import runpy
import sys

from XRPLib.imu import IMU
from XRPLib.rangefinder import Rangefinder

sys.dont_write_bytecode = True
start = os.path.abspath(sys.argv[1])
sys.path.insert(0, os.path.dirname(start))
import settings  # noqa: E402

extra = dict(item.split("=") for item in os.environ.get("TRY_ROBOT", "").split())
imu, sonar = IMU.get_default_imu(), Rangefinder.get_default_rangefinder()
yaw, distance, factor, wait = imu.get_yaw, sonar.distance, float(extra.pop("yaw", 1)), int(extra.pop("sonar_ms", 0))
imu.get_yaw = lambda: yaw() * factor


def slow_distance():
    cm = distance()
    if wait:
        import time
        time.sleep_ms(wait)
    return cm


sonar.distance = slow_distance
for name, value in extra.items():
    old = getattr(settings, name)
    setattr(settings, name, type(old)(value))
if os.environ.get("TRY_DEBUG"):                 # what the program believes; try_fields.py adds the truth
    import maze

    def told(name):
        old = getattr(maze.MazeRunner, name)

        def new(self, *a):
            got = old(self, *a)
            print("   %s %s%s: ahead %.0f left %.0f angle %.1f" % (name, a, got, self.rel(self.face), self.rel((self.face + self.mirror) % 4), self.th - self.heading(self.face)), flush=True)
            return got
        setattr(maze.MazeRunner, name, new)
    for name in ("travel", "look", "quarter"):
        told(name)
    rest = maze.MazeRunner.rest

    def told_rest(self):
        rest(self)
        print("   rest: creep %.2f th %.1f" % (self.creep, self.th), flush=True)
    maze.MazeRunner.rest = told_rest
    if hasattr(maze.MazeRunner, "probe"):
        probe = maze.MazeRunner.probe

        def told_probe(self, d, side):
            before = "s %.0f p %.1f turned %.1f" % (self.s, self.p, self.th - self.h)
            got = probe(self, d, side)
            print("   probe", round(d), side, "->", got and round(got), "|", before, "| s %.0f x %.0f y %.0f th %.1f h %.1f" % (self.s, self.x, self.y, self.th, self.h), flush=True)
            return got
        maze.MazeRunner.probe = told_probe
if os.environ.get("ROBOX_RECORD"):              # notes for the dashboard: from outside, the program does not know about them
    import json

    import mission
    from gz.transport13 import Node

    from robox_control.mission import recorder
    from robox_simulation.run_code import Referee, world_name
    node = Node()
    judge, basket = Referee(node, world_name(node), talk=False), {}

    def look(msg):
        for q in msg.pose:
            if q.name == "basket":
                basket["at"] = [round(q.position.x, 3), round(q.position.y, 3)]
    from gz.msgs10.pose_v_pb2 import Pose_V
    basket_node = Node()
    basket_node.subscribe(Pose_V, f"/world/{world_name(node)}/dynamic_pose/info", look)
    notes = open(os.environ["ROBOX_RECORD"], "a", buffering=1)

    def truth():
        x, y, a = judge.pose or (0, 0, 0)
        return {"x": round(x, 3), "y": round(y, 3), "a": round(a, 3), "basket": basket.get("at")}
    recorder.attach(mission, lambda d: notes.write(json.dumps(d) + "\n"), truth)
runpy.run_path(start, run_name="__main__")
