#!/usr/bin/env python3
"""Send one command to the simulated robot. Used by robot.sh: drive, turn, arm, where."""
import math
import sys
import time

import rclpy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from std_msgs.msg import Float64

FIND_S = 8.0        # how long to look for the running robot
PERIOD_S = 0.05     # must stay well below the 0.5 s after which drive_guard stops the robot


def wait_for(node, ready):
    end = time.monotonic() + FIND_S
    while not ready():
        if time.monotonic() > end:
            sys.exit("The robot is not running. Start it in another terminal: bash scripts/robot.sh start")
        rclpy.spin_once(node, timeout_sec=0.05)


def drive(node, linear, angular, seconds):
    pub = node.create_publisher(Twist, "/cmd_vel", 10)
    wait_for(node, lambda: pub.get_subscription_count() > 0)
    msg = Twist()
    msg.linear.x, msg.angular.z = linear, angular
    end = time.monotonic() + seconds
    try:
        while time.monotonic() < end:
            pub.publish(msg)
            time.sleep(PERIOD_S)
    finally:                    # also after Ctrl+C
        pub.publish(Twist())
        time.sleep(0.2)


def arm(node, degrees):
    pub = node.create_publisher(Float64, "/arm_angle", 10)
    wait_for(node, lambda: pub.get_subscription_count() > 0)
    pub.publish(Float64(data=math.radians(degrees)))
    time.sleep(0.2)


def where(node):
    got = []
    node.create_subscription(Odometry, "/wheel_odom", got.append, 10)
    wait_for(node, lambda: got)
    p, q = got[-1].pose.pose.position, got[-1].pose.pose.orientation
    yaw = math.degrees(math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y ** 2 + q.z ** 2)))
    x, y, yaw = (round(v, n) + 0.0 for v, n in ((p.x, 3), (p.y, 3), (yaw, 1)))   # + 0.0 turns -0.0 into 0.0
    print(f"{x:.3f} m forward and {y:.3f} m left of the start, turned {yaw:.1f} degrees left")


def main():
    name, values = sys.argv[1], [float(v) for v in sys.argv[2:]]
    rclpy.init(signal_handler_options=rclpy.signals.SignalHandlerOptions.NO)   # so Ctrl+C can still send the stop
    node = rclpy.create_node("command_robot")
    try:
        if name == "drive":
            drive(node, values[0], 0.0, values[1])
        elif name == "turn":
            drive(node, 0.0, math.radians(values[0]), values[1])
        elif name == "arm":
            arm(node, values[0])
        elif name == "where":
            where(node)
        else:
            sys.exit(f"Unknown command: {name}")
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
