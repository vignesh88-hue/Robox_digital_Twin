"""Starts a private copy of the simulator for a test and measures what really happens in it.

A test drives the robot through the same `Robot` object that robot programs use. The rig adds what
only a referee may know: the true position (`pose`), and moving the robot by hand (`place`).
Several rigs can run at the same time: each has its own Gazebo partition and ROS domain.
"""
import math
import os
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


class Rig:
    def __init__(self, number=0, world="sensor_test", settings="", seed=1, calibrate=True,
                 extra=()):
        os.environ["GZ_PARTITION"] = f"robox_rig_{os.getpid()}_{number}"
        os.environ["ROS_DOMAIN_ID"] = str(40 + number)
        os.environ["ROBOX_SET"] = settings
        from gz.msgs10.pose_v_pb2 import Pose_V
        from gz.transport13 import Node
        from robox_simulation.adapters.xrp_sim import Robot

        self.world, self.robot, self.pose = world, None, None
        self.log = tempfile.NamedTemporaryFile("w", prefix="robox_rig_", suffix=".log",
                                               delete=False)
        self.process = subprocess.Popen(
            ["ros2", "launch", "robox_gazebo", "robot.launch.py", "gui:=false",
             f"world:={world}.sdf", f"seed:={seed}", *extra],
            stdout=self.log, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            self.node = Node()
            self.node.subscribe(Pose_V, f"/world/{world}/dynamic_pose/info", self._on_pose)
            self.robot = Robot(start_timeout=60, calibrate=calibrate)
            self.wait_real(lambda: self.pose, 20)
        except BaseException:
            self.close()
            raise

    def _on_pose(self, msg):
        for p in msg.pose:
            if p.name == "robox":
                q = p.orientation
                yaw = math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y ** 2 + q.z ** 2))
                self.pose = (p.position.x, p.position.y, p.position.z, yaw)
                self.pose_time = msg.header.stamp.sec + msg.header.stamp.nsec * 1e-9

    @staticmethod
    def wait_real(ready, limit):
        end = time.monotonic() + limit
        while not ready():
            if time.monotonic() > end:
                raise TimeoutError("the simulator did not answer in time")
            time.sleep(0.005)

    def place(self, x, y, yaw_deg=0.0, z=0.001, settle=0.0):
        """Puts the robot somewhere by hand and waits until it is there."""
        from gz.msgs10.boolean_pb2 import Boolean
        from gz.msgs10.pose_pb2 import Pose
        request = Pose(name="robox")
        request.position.x, request.position.y, request.position.z = x, y, z
        a = math.radians(yaw_deg) / 2
        request.orientation.w, request.orientation.z = math.cos(a), math.sin(a)
        for _ in range(5):   # Gazebo now and then misses a request
            ok, reply = self.node.request(f"/world/{self.world}/set_pose", request, Pose, Boolean, 2000)
            if ok and reply.data:
                break
            time.sleep(0.2)
        else:
            raise RuntimeError("Gazebo refused to move the robot")
        self.wait_real(lambda: math.hypot(self.pose[0] - x, self.pose[1] - y) < 0.003, 5)
        if settle:
            self.robot.sleep(settle)

    def close(self):
        if self.robot:
            self.robot.close()
        try:
            os.killpg(self.process.pid, signal.SIGINT)
            self.process.wait(12)
        except (ProcessLookupError, subprocess.TimeoutExpired):
            pass
        try:
            os.killpg(self.process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        self.log.close()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()
