#!/usr/bin/env python3
"""Make the robot pictures in documentation/images.

  bash scripts/run.sh python3 scripts/05_robot_pictures.py

Camera pictures come from Gazebo; robot_plan.png is drawn from the same model.
"""
import math
import os
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Rectangle
from PIL import Image
from scipy.spatial import ConvexHull

PROJECT = Path(__file__).resolve().parent.parent
OUT = PROJECT / "documentation" / "images"
sys.path.insert(0, str(PROJECT / "robox_testing"))
from robot_geometry import Robot  # noqa: E402

# name: (camera position, point looked at, horizontal field of view in degrees)
CAMERAS = {
    "top": ((0.02, 0, 1.2), (0.02, 0, 0), 20),
    "front": ((0.50, -0.38, 0.34), (0.02, 0, 0.03), 32),
    "rear": ((-0.52, 0.40, 0.36), (-0.03, 0, 0.04), 36),
    "side": ((0.0, -0.9, 0.07), (0.0, 0, 0.06), 26),
}


def world_with_cameras(path):
    text = (PROJECT / "gazebo_simulation/worlds/robot_view.sdf").read_text()
    models = ""
    for name, (pos, target, fov) in CAMERAS.items():
        d = np.subtract(target, pos)
        yaw = math.atan2(d[1], d[0]) if abs(d[0]) + abs(d[1]) > 1e-6 else 0.0
        pitch = math.atan2(-d[2], math.hypot(d[0], d[1]))
        models += f"""
    <model name="cam_{name}"><static>true</static><pose>{pos[0]} {pos[1]} {pos[2]} 0 {pitch} {yaw}</pose>
      <link name="link"><sensor name="camera" type="camera"><update_rate>5</update_rate><topic>/picture/{name}</topic>
        <camera><horizontal_fov>{math.radians(fov)}</horizontal_fov>
          <image><width>1200</width><height>900</height><anti_aliasing>8</anti_aliasing></image>
          <clip><near>0.02</near><far>20</far></clip></camera>
      </sensor></link></model>"""
    path.write_text(text.replace("</world>", models + "\n  </world>"))


def gazebo_pictures():
    from gz.msgs10.image_pb2 import Image as GzImage
    from gz.transport13 import Node as GzNode
    env = dict(os.environ, GZ_PARTITION=f"robox_pictures_{os.getpid()}")
    env["ROS_DOMAIN_ID"] = "77"
    os.environ.update(GZ_PARTITION=env["GZ_PARTITION"], ROS_DOMAIN_ID="77")
    import rclpy
    from std_msgs.msg import Float64
    with tempfile.TemporaryDirectory(prefix="robox_pictures_") as tmp:
        world = Path(tmp) / "pictures.sdf"
        world_with_cameras(world)
        log = open(Path(tmp) / "log", "w")
        proc = subprocess.Popen(["ros2", "launch", "robox_gazebo", "robot.launch.py", "gui:=false", "basket:=true",
                                 f"world:={world}"], env=env, stdout=log, stderr=log, start_new_session=True)
        rclpy.init()
        node = rclpy.create_node("robot_pictures")
        try:
            latest, gz = {}, GzNode()
            for name in CAMERAS:
                gz.subscribe(GzImage, f"/picture/{name}", lambda m, n=name: latest.__setitem__(n, m))
            pub = node.create_publisher(Float64, "/arm_angle", 10)

            def shoot(arm, names, tag):
                for _ in range(80):  # 4 s, then a fresh frame
                    pub.publish(Float64(data=math.radians(arm)))
                    rclpy.spin_once(node, timeout_sec=0)
                    time.sleep(0.05)
                latest.clear()
                end = time.time() + 40
                while not all(n in latest for n in names):
                    if time.time() > end or proc.poll() is not None:
                        raise RuntimeError("no camera picture:\n" + Path(log.name).read_text()[-1500:])
                    time.sleep(0.1)
                for n in names:
                    m = latest[n]
                    Image.frombytes("RGB", (m.width, m.height), m.data).save(OUT / f"robot_{n}_{tag}.png")

            end = time.time() + 60
            while (len(latest) < len(CAMERAS) or pub.get_subscription_count() == 0) and time.time() < end:
                time.sleep(0.2)
            shoot(0, ["top", "front", "rear", "side"], "stowed")
            shoot(90, ["side", "rear"], "arm_up")
        finally:
            node.destroy_node()
            rclpy.shutdown()
            os.killpg(proc.pid, signal.SIGINT)
            try:
                proc.wait(15)
            except subprocess.TimeoutExpired:
                pass
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            log.close()


def plan_drawing():
    robot = Robot()
    lo, hi = robot.size()
    radius, _ = robot.turning_radius()
    fig, ax = plt.subplots(figsize=(10, 9.5))
    # low parts first so that higher ones are drawn over them
    parts = sorted(robot.points().items(), key=lambda kv: kv[1][:, 2].max())
    parts.sort(key=lambda kv: kv[0] != "base_link")
    middle = []
    for name, p in parts:
        xy = p[:, :2] * 1000
        hull = xy[ConvexHull(xy).vertices]
        frame = name == "base_link"
        ax.fill(hull[:, 0], hull[:, 1], fc="#e7ebf0" if frame else "#9fb6d3", ec="#33475b", lw=1, alpha=0.8)
        if not frame and np.ptp(xy, 0).max() > 4:
            label = name.replace("_link", "").replace("_", " ")
            if np.abs(xy.mean(0)[1]) > 25:
                ax.annotate(label, xy.mean(0), ha="center", va="center", fontsize=8, zorder=9)
            else:
                middle.append((hull, label))
    # the parts in the middle overlap, so they are named outside the robot
    middle.sort(key=lambda m: m[0][:, 0].mean())
    for i, (hull, label) in enumerate(middle):
        point = hull[hull[:, 1].argmax()] - (0, 2)
        ax.annotate(label, point, (-60 + 200 * i / max(1, len(middle) - 1), 112 + 11 * (i % 2)), fontsize=8,
                    ha="center", zorder=9, arrowprops=dict(arrowstyle="-", lw=0.7, color="#33475b"))
    cx = (lo[0] + hi[0]) * 500
    ax.add_patch(Rectangle((cx - 100, -100), 200, 200, fill=False, ec="#c0392b", lw=1.5, ls="--",
                           label="Largest size allowed, 200 x 200 mm"))
    ax.add_patch(Circle((0, 0), 160, fill=False, ec="#c0392b", lw=1.5, ls=":", label="Turning circle allowed, 320 mm"))
    ax.add_patch(Circle((0, 0), radius * 1000, fill=False, ec="#33475b", lw=1.2,
                        label=f"Turning circle of the model, {radius * 2000:.0f} mm"))
    ax.plot(0, 0, "k+", ms=14)
    ax.annotate("turning centre", (0, 0), (0, -26), textcoords="offset points", fontsize=8, ha="center", zorder=9)
    ax.set(aspect="equal", xlabel="forward (mm)", ylabel="left (mm)", xlim=(-185, 185), ylim=(-185, 185),
           title=f"RoboX from above, arm stowed: {(hi[0]-lo[0])*1000:.0f} x {(hi[1]-lo[1])*1000:.0f} mm, "
                 f"{hi[2]*1000:.0f} mm high (sizes partly estimated)")
    ax.grid(alpha=0.25)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.07), ncol=3, fontsize=9, frameon=False)
    fig.savefig(OUT / "robot_plan.png", dpi=110, bbox_inches="tight")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    plan_drawing()
    gazebo_pictures()
    print("Pictures in", OUT)
