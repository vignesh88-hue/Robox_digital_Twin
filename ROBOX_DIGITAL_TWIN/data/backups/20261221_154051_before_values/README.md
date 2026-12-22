# RoboX 2026 digital twin

Gazebo simulation of a SparkFun XRP robot for the ROBOX 2026 warehouse challenge.
The robot logic is meant to run both here and, as MicroPython, on the real robot.

## Status

| Phase | Content | State |
|---|---|---|
| 1-2 | Computer inspection, ROS 2 and Gazebo installation | Installed 21 December 2026. All 8 environment tests passed ([report](documentation/installation.md)) |
| 3 | Robot model | Built 21 December 2026. All 18 model checks passed; the model misses 3 of 4 rulebook size limits ([report](documentation/robot_model.md)) |
| 4-13 | Sensors, arena, algorithms, mission, tests, hardware link, dashboard | Not started. Empty folders are placeholders |

## Commands (in an Ubuntu terminal)

```bash
cd /mnt/d/RoboX/ROBOX_DIGITAL_TWIN
bash scripts/00_inspect.sh               # report on this computer, changes nothing
bash scripts/01_backup.sh                # record packages and APT settings
bash scripts/02_install.sh --dry-run     # check only
bash scripts/02_install.sh               # install, asks for your Ubuntu password
python3 scripts/03_test_environment.py   # run the environment tests
source scripts/env.sh                    # load ROS 2 in a terminal
bash scripts/run.sh rviz2                # or: start one program with ROS 2 loaded
bash scripts/04_build.sh                 # build the robot packages, needed after adding files
bash scripts/run.sh ros2 launch robox_gazebo robot.launch.py   # robot in Gazebo
bash scripts/run.sh python3 robox_testing/simulation_tests/test_robot_model.py   # test the robot model
bash scripts/run.sh python3 scripts/05_robot_pictures.py       # remake the pictures
```

See [requirements.md](requirements.md) and [documentation/installation.md](documentation/installation.md).
