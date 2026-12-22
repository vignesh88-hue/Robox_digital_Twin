#!/usr/bin/env python3
"""Pass drive and arm commands on to the simulated motors, within safe bounds.

Gazebo's drive keeps following the last command for ever. This node repeats the
newest command at 50 Hz and sends zero once it is older than `timeout_s`
(simulation time). It cannot help if this node itself is killed.
/arm_angle (radians) is limited to the range of the servo.
"""
import math

import rclpy
from geometry_msgs.msg import Twist
from rclpy.executors import ExternalShutdownException
from rclpy.impl.implementation_singleton import rclpy_implementation as _rclpy
from rclpy.node import Node
from std_msgs.msg import Float64


class DriveGuard(Node):
    def __init__(self):
        super().__init__("drive_guard")
        self.timeout = self.declare_parameter("timeout_s", 0.5).value
        self.command, self.received = Twist(), None
        self.pub = self.create_publisher(Twist, "cmd_vel_guarded", 10)
        self.create_subscription(Twist, "cmd_vel", self.on_command, 10)
        self.arm_min = self.declare_parameter("arm_min_rad", 0.0).value
        self.arm_max = self.declare_parameter("arm_max_rad", math.pi).value
        self.arm_pub = self.create_publisher(Float64, "arm_angle_guarded", 10)
        self.create_subscription(Float64, "arm_angle", self.on_arm, 10)
        self.create_timer(0.02, self.tick)

    def on_command(self, msg):
        self.command, self.received = msg, self.get_clock().now()

    def on_arm(self, msg):
        if math.isfinite(msg.data):
            self.arm_pub.publish(Float64(data=min(max(msg.data, self.arm_min), self.arm_max)))

    def tick(self):
        if self.received is not None:
            age = (self.get_clock().now() - self.received).nanoseconds / 1e9
            if not 0 <= age <= self.timeout:      # negative: the simulation was reset
                self.get_logger().info("no recent drive command, stopping the motors")
                self.command, self.received = Twist(), None
        self.pub.publish(self.command)


def main():
    rclpy.init()
    node = DriveGuard()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    except _rclpy.RCLError:           # Ctrl+C can also arrive while the next wait is being prepared
        if rclpy.ok():
            raise
    finally:                      # orderly teardown; without it closing ended in a segfault
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
