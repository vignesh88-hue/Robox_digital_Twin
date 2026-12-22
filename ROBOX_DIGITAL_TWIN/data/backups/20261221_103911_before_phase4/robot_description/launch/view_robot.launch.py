"""Show the robot in RViz2 only (no physics). arm_deg: 0 = stowed, 90 = up, 180 = out behind."""
import math

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import Command, FindExecutable, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def setup(context):
    share = FindPackageShare("robox_description").perform(context)
    arm = math.radians(float(LaunchConfiguration("arm_deg").perform(context)))
    urdf = ParameterValue(Command([FindExecutable(name="xacro"), " ", share, "/urdf/robox.urdf.xacro"]), value_type=str)
    return [
        Node(package="robot_state_publisher", executable="robot_state_publisher",
             parameters=[{"robot_description": urdf}]),
        Node(package="joint_state_publisher", executable="joint_state_publisher",
             parameters=[{"zeros.arm_joint": arm}]),
        Node(package="rviz2", executable="rviz2", arguments=["-d", share + "/rviz/robot.rviz"],
             parameters=[{"use_sim_time": False}]),
    ]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument("arm_deg", default_value="0"),
        OpaqueFunction(function=setup),
    ])
