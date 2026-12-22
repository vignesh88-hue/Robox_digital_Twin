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
| 7 | Gaps and roadblock (stop 100-300 mm before it, LED, back to the maze entrance) | Built 21 December 2026, in the full robot program. Simulation only ([report](documentation/mission.md)) |
| 8 | Basket pick-up and delivery with the one servo | Built 21-22 December 2026. Simulation only; the arm angles are guesses until `arm_test.py` has run on the robot ([report](documentation/mission.md)) |
| 9 | Maze: mapping with the ultrasonic sensor, flood fill, way out | Built 21-22 December 2026. Simulation only ([report](documentation/maze.md)) |
| 10 | Mission with 22 states and a progress monitor | Built 22 December 2026. States in Thonny and on the dashboard ([report](documentation/mission.md)) |
| 11 | Automated tests A to M with reports | Built 22 December 2026 ([how](documentation/testing.md), [results](documentation/test_results.md)) |
| 12 | Simulation to real robot: same program, checks and calibration transfer | Built 22 December 2026. Not yet used with the real robot ([report](documentation/hardware_integration.md)) |
| 13 | Dashboard in the browser | Built 22 December 2026 ([report](documentation/dashboard.md)) |

**For the competition:** `robot_programs/competition_robot_full/` (everything, `TEAM_GUIDE.pdf`) and the fallback
`robot_programs/competition_robot/` (line, gaps, roadblock). Simulation success does not prove that the real robot succeeds:
see [test results](documentation/test_results.md).

**Teammate on another computer? Read [START_HERE.md](START_HERE.md) first** (setup, dashboard, tests, testing your own code, known problems).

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
