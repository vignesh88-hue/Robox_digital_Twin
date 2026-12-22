"""Robot in Gazebo with its ROS 2 connection.

  gui:=false     no Gazebo window          rviz:=true   also open RViz2
  basket:=true   put a basket behind the robot
"""
import math
import os

import yaml
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import AppendEnvironmentVariable, DeclareLaunchArgument, ExecuteProcess, SetEnvironmentVariable, Shutdown
from launch.conditions import IfCondition
from launch.substitutions import Command, FindExecutable, LaunchConfiguration, PathJoinSubstitution, PythonExpression
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    gz = FindPackageShare("robox_gazebo")
    desc = FindPackageShare("robox_description")
    urdf = ParameterValue(Command([FindExecutable(name="xacro"), " ", desc, "/urdf/robox.urdf.xacro",
                                  " drive:=", LaunchConfiguration("drive"), " seed:=", LaunchConfiguration("seed")]), value_type=str)
    world = PathJoinSubstitution([gz, "worlds", LaunchConfiguration("world")])
    server_only = PythonExpression(["'' if '", LaunchConfiguration("gui"), "' == 'true' else '-s --headless-rendering'"])
    sim_time = {"use_sim_time": True}
    params_file = os.path.join(get_package_share_directory("robox_description"), "config", "robot_params.yaml")
    # the installed file is a link into the project folder, where the Python package robox_simulation lives
    project = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(params_file))))
    with open(params_file) as f:
        params = yaml.safe_load(f)
    guard = {"timeout_s": float(params["drive_command_timeout_s"]["v"]),
             "arm_min_rad": math.radians(params["servo"]["min_angle"]["v"]),
             "arm_max_rad": math.radians(params["servo"]["max_angle"]["v"])}

    return LaunchDescription([
        DeclareLaunchArgument("world", default_value="robot_view.sdf"),
        DeclareLaunchArgument("gui", default_value="true"),
        DeclareLaunchArgument("rviz", default_value="false"),
        DeclareLaunchArgument("basket", default_value="false"),
        DeclareLaunchArgument("drive", default_value="motors", choices=["motors", "ideal"],
                              description="motors: simulated motors and sensors; ideal: perfect drive, no sensors"),
        DeclareLaunchArgument("seed", default_value="1", description="number that decides the random noise"),
        SetEnvironmentVariable("ROBOX_WORLD", world),       # the line sensors read the tape from this file
        AppendEnvironmentVariable("PYTHONPATH", project, prepend=True),
        AppendEnvironmentVariable("GZ_SIM_SYSTEM_PLUGIN_PATH", "/opt/ros/jazzy/opt/gz_sim_vendor/lib/gz-sim-8/plugins"),
        AppendEnvironmentVariable("GZ_SIM_RESOURCE_PATH", PathJoinSubstitution([gz, "models"])),
        # closing the Gazebo window ends everything
        ExecuteProcess(cmd=[["exec gz sim -r -v 2 ", server_only, " --gui-config ", gz, "/config/gui.config ", world]],
                       shell=True, output="screen", on_exit=Shutdown()),
        Node(package="robot_state_publisher", executable="robot_state_publisher",
             parameters=[{"robot_description": urdf}, sim_time]),
        Node(package="ros_gz_sim", executable="create", output="screen",
             arguments=["-topic", "robot_description", "-name", "robox", "-z", "0.001"]),
        Node(package="ros_gz_sim", executable="create", condition=IfCondition(LaunchConfiguration("basket")),
             arguments=["-file", PathJoinSubstitution([gz, "models", "basket"]), "-name", "basket", "-x", "-0.25", "-z", "0.001"]),
        Node(package="ros_gz_bridge", executable="parameter_bridge",
             parameters=[{"config_file": PathJoinSubstitution([gz, "config", "bridge.yaml"])}, sim_time]),
        Node(package="robox_gazebo", executable="drive_guard.py", output="screen",
             parameters=[guard, sim_time]),
        Node(package="rviz2", executable="rviz2", condition=IfCondition(LaunchConfiguration("rviz")),
             arguments=["-d", PathJoinSubstitution([desc, "rviz", "robot.rviz"])], parameters=[sim_time]),
    ])
