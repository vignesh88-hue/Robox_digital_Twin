# RoboX 2026 digital twin

Gazebo simulation of a SparkFun XRP robot for the ROBOX 2026 warehouse challenge.
The robot logic is meant to run both here and, as MicroPython, on the real robot.

## Status

| Phase | Content | State |
|---|---|---|
| 1-2 | Computer inspection, ROS 2 and Gazebo installation | Installed 21 December 2026. All 8 environment tests passed ([report](documentation/installation.md)) |
| 3 | Robot model | Built 21 December 2026. All 18 model checks passed; the model misses 3 of 4 rulebook size limits ([report](documentation/robot_model.md)) |
| 4 | Motors, battery, sensors, servo | Built 21 December 2026. All 56 sensor and motor checks passed; not compared with the real robot ([report](documentation/sensor_model.md)) |
| 5 | Arena in four levels, running your own code | Built 21 December 2026. All 44 arena checks passed; LineFollowerV2 loses the line at the first gap, as expected ([report](documentation/arena.md)) |
| 6 | Line following and gap crossing, files for the competition robot | Built 21 December 2026. Tested in simulation and in MicroPython, not on the real robot ([report](documentation/line_and_gaps.md)) |
| 7-13 | Maze, basket, mission, tests, hardware link, dashboard | Not started. Empty folders are placeholders |

**New here? Read the [user guide](documentation/user_guide.md).** Short version, in an Ubuntu terminal:

```bash
cd /mnt/d/RoboX/ROBOX_DIGITAL_TWIN
bash scripts/robot.sh start     # open the robot in Gazebo
bash scripts/robot.sh arena 2   # open a competition field, level 1 to 4
bash scripts/robot.sh           # list the other commands
```

## Installation and maintenance commands (in an Ubuntu terminal)

```bash
cd /mnt/d/RoboX/ROBOX_DIGITAL_TWIN
bash scripts/00_inspect.sh               # report on this computer, changes nothing
bash scripts/01_backup.sh                # record packages and APT settings
bash scripts/02_install.sh --dry-run     # check only
bash scripts/02_install.sh               # install, asks for your Ubuntu password
python3 scripts/03_test_environment.py   # run the environment tests
source scripts/env.sh                    # load ROS 2 in a terminal
bash scripts/run.sh rviz2                # or: start one program with ROS 2 loaded
```

See [requirements.md](requirements.md) and [documentation/installation.md](documentation/installation.md).
