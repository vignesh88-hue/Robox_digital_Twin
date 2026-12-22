"""Robot in Gazebo with its ROS 2 connection.

  gui:=false     no Gazebo window          rviz:=true   also open RViz2
  basket:=true   put a basket behind the robot
  arena:=FOLDER  use an arena made by competition_arena/make_arena.py: world, start place, basket, settings
  ROBOX_SET="battery.used=0.5" in front of the command changes settings; it wins over the arena's

The robot is written into a temporary copy of the world before Gazebo starts. Adding it to a running
world is the usual way, but Gazebo then loses the robot when the world is reset.
"""
import math
import os
import tempfile
from xml.sax.saxutils import escape

import xacro
import yaml
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import AppendEnvironmentVariable, DeclareLaunchArgument, ExecuteProcess, OpaqueFunction, Shutdown
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare

from robox_simulation import params as params_module      # scripts/env.sh puts the project on the path


TEMP = tempfile.TemporaryDirectory(prefix="robox_world_")       # deleted when the launch ends


def include(name, uri, pose=(0, 0, 0)):
    x, y, yaw = pose
    return (f"    <include><name>{name}</name><uri>{escape(uri)}</uri>"
            f"<pose>{x} {y} 0.001 0 0 {yaw}</pose></include>\n")


def start_gazebo(context):
    """Builds the robot, puts it into the world and starts Gazebo and the robot's joint positions."""
    def arg(name):
        return LaunchConfiguration(name).perform(context)

    gz = get_package_share_directory("robox_gazebo")
    world_path, start, basket, changes = os.path.join(gz, "worlds", arg("world")), (0, 0, 0), (-0.25, 0, 0), ""
    if arg("arena"):
        folder = os.path.abspath(arg("arena"))
        with open(os.path.join(folder, "arena.yaml"), encoding="utf8") as f:
            arena = yaml.safe_load(f)
        world_path, start, basket, changes = os.path.join(folder, "world.sdf"), arena["start"], arena["basket"], arena["settings"]
    changes = f"{changes} {os.environ.get('ROBOX_SET', '')}".strip()
    # the line sensors read the tape from this file
    context.environment.update(ROBOX_WORLD=world_path, ROBOX_SET=changes)
    robot_settings, sensor_settings = params_module.write_files(TEMP.name, changes)
    urdf = xacro.process_file(os.path.join(get_package_share_directory("robox_description"), "urdf", "robox.urdf.xacro"),
                              mappings={"drive": arg("drive"), "seed": arg("seed"),
                                        "params": robot_settings, "sensor_params": sensor_settings}).toxml()
    robot_file = os.path.join(TEMP.name, "robox.urdf")
    with open(robot_file, "w") as f:
        f.write(urdf)
    models = include("robox", robot_file, start)
    if basket and (arg("basket") == "true" or arg("arena")):
        models += include("basket", os.path.join(gz, "models", "basket"), basket)
    with open(world_path) as f:
        before, end, after = f.read().rpartition("</world>")
    world_file = os.path.join(TEMP.name, os.path.basename(world_path))
    with open(world_file, "w") as f:
        f.write(before + models + end + after)
    window = [] if arg("gui") == "true" else ["-s", "--headless-rendering"]
    return [
        # closing the Gazebo window ends everything
        ExecuteProcess(cmd=["exec", "gz", "sim", "-r", "-v", "2", *window, "--gui-config",
                            os.path.join(gz, "config", "gui.config"), world_file],
                       shell=True, output="screen", on_exit=Shutdown()),
        Node(package="robot_state_publisher", executable="robot_state_publisher",
             parameters=[{"robot_description": urdf, "use_sim_time": True}]),
    ]


def generate_launch_description():
    gz = FindPackageShare("robox_gazebo")
    desc = FindPackageShare("robox_description")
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
        DeclareLaunchArgument("arena", default_value=""),
        DeclareLaunchArgument("gui", default_value="true"),
        DeclareLaunchArgument("rviz", default_value="false"),
        DeclareLaunchArgument("basket", default_value="false"),
        DeclareLaunchArgument("drive", default_value="motors", choices=["motors", "ideal"],
                              description="motors: simulated motors and sensors; ideal: perfect drive, no sensors"),
        DeclareLaunchArgument("seed", default_value="1", description="number that decides the random noise"),
        AppendEnvironmentVariable("PYTHONPATH", project, prepend=True),
        AppendEnvironmentVariable("GZ_SIM_SYSTEM_PLUGIN_PATH", "/opt/ros/jazzy/opt/gz_sim_vendor/lib/gz-sim-8/plugins"),
        AppendEnvironmentVariable("GZ_SIM_RESOURCE_PATH", PathJoinSubstitution([gz, "models"])),
        OpaqueFunction(function=start_gazebo),
        Node(package="ros_gz_bridge", executable="parameter_bridge",
             parameters=[{"config_file": PathJoinSubstitution([gz, "config", "bridge.yaml"])}, sim_time]),
        Node(package="robox_gazebo", executable="drive_guard.py", output="screen",
             parameters=[guard, sim_time]),
        Node(package="rviz2", executable="rviz2", condition=IfCondition(LaunchConfiguration("rviz")),
             arguments=["-d", PathJoinSubstitution([desc, "rviz", "robot.rviz"])], parameters=[sim_time]),
    ])
