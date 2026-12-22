# User guide

How to open the simulated robot, move it, change its settings and test it.
It covers what exists now: the robot with its motors, sensors and servo, and the competition field.
**To run your own code on the field, see [arena.md](arena.md).** For the competition program, its tests and the dashboard, start with [START_HERE.md](../START_HERE.md).

## 1. Open the robot

1. Open **Ubuntu 24.04** from the Windows Start menu.
2. Type:

```bash
cd /mnt/d/RoboX/ROBOX_DIGITAL_TWIN
bash scripts/robot.sh start
```

Gazebo opens with the robot and a basket behind it. Leave this terminal open.
To close everything, click in the terminal and press **Ctrl+C**.

In the Gazebo window: drag with the left button to slide the view, drag with the middle button to turn it, scroll to zoom.

## 2. Move the robot

Open a **second** Ubuntu terminal while Gazebo is running:

```bash
cd /mnt/d/RoboX/ROBOX_DIGITAL_TWIN
bash scripts/robot.sh drive 0.2 3     # forward at 0.2 m/s for 3 seconds, about 0.6 m
bash scripts/robot.sh drive -0.1 2    # backwards
bash scripts/robot.sh turn 45 2       # left at 45 degrees per second for 2 seconds, about 90 degrees
bash scripts/robot.sh turn -45 2      # right
bash scripts/robot.sh arm 90          # arm up; 0 = stowed, 180 = behind the robot
bash scripts/robot.sh where           # position since the start, measured by the wheels
```

- Ctrl+C during a drive stops the robot.
- The top speed is 0.4 m/s. The arm goes from 0 to 180 degrees.
- Each command can take a few seconds to find the robot before it moves.
- To go back to the starting position, type `bash scripts/robot.sh restart`.

Read a sensor while Gazebo is running:

```bash
bash scripts/run.sh ros2 topic echo /ultrasonic_cm --once   # distance in cm, 65535 = nothing in range
bash scripts/run.sh ros2 topic echo /line_left --once       # about 0.865 = floor, about 0.938 = black tape
bash scripts/run.sh ros2 topic echo /battery --once
```

The normal world has no walls and no tape, so expect 65535 and about 0.865. All topics, and an example
robot program in Python, are in [sensor_model.md](sensor_model.md).

## 3. All commands

| Command | What it does |
|---|---|
| `bash scripts/robot.sh` | list the commands |
| `bash scripts/robot.sh start` | robot and basket in Gazebo |
| `bash scripts/robot.sh start-rviz` | the same, plus RViz2 |
| `bash scripts/robot.sh look 90` | only look at the robot in RViz2, arm at 90 degrees; no physics |
| `bash scripts/robot.sh arena 2` | a competition field, level 1 to 4; `arena 3 17` = field 17 of level 3 |
| `bash scripts/robot.sh make-arena 3 17` | only make the field and its map |
| `bash scripts/robot.sh run-code FILE` | run your robot program on the open field |
| `bash scripts/robot.sh follow` | run your LineFollowerV2 |
| `bash scripts/robot.sh try-fields --level 3 --fields 4 --first 31 --name my_test` | drive the competition program over new fields, no window; maps and results go to `robot_programs/phase6_line_and_gaps/results/my_test` |
| `bash scripts/robot.sh restart` | everything back to the start |
| `bash scripts/robot.sh test-arena` | check the fields against the rulebook and try the levels, no window |
| `bash scripts/robot.sh test` | test the robot model, about half a minute, no window |
| `bash scripts/robot.sh test-sensors` | test motors, sensors and servo, about 1.5 minutes, no window; add a group such as `line` to test only that |
| `bash scripts/robot.sh test-models` | test the sensor and motor formulas, a few seconds |
| `bash scripts/robot.sh pictures` | remake the pictures in `documentation/images` |
| `bash scripts/robot.sh build` | rebuild; needed after adding files |
| `bash scripts/robot.sh guesses` | list the settings that are still estimates |

## 4. Change a size, mass or limit

Sizes, masses and limits are in `robot_description/config/robot_params.yaml`. Motor, battery, sensor and servo behaviour is in
`sensor_params.yaml` in the same folder. Open them in any text editor. A line looks like this:

```yaml
  mass:       {v: 102.0, est: true,  src: "..."}
```

1. Change the number after `v:`. Lengths are in millimetres, masses in grams, unless the name says otherwise.
2. If you measured it, change `est: true` to `est: false` and write `"measured"` with the date after `src:`.
3. Save, then close Gazebo and start it again. No rebuild is needed.
4. Run `bash scripts/robot.sh test`, or `test-sensors` if you changed `sensor_params.yaml`.

Make a copy of the file first. The sensor tests expect values near the present ones, so a large change can make a check fail. Earlier versions are in `data/backups/`.

## 5. Read the test result

`robot.sh test` and `robot.sh test-sensors` print PASS or FAIL for each check and save a report in `data/logs/`.
The times in report names are UTC, 5.5 hours behind Indian time. In the sensor test every line should say PASS.
For `robot.sh test`:

- **MOD, SIM and END** lines must all say PASS. If one fails after you changed a setting, check that setting first.
- **RULE** lines compare the model with the rulebook size limits. Three of the four currently say FAIL
  (length, height and turning circle). This is a finding about the robot's size, not a program error.

## 6. Give the model your real sizes

The model's body was measured from an older version of the official 3D files. The newer version you use is on
[Printables](https://www.printables.com/model/1216372-xrp-robot-kit/files). That site only lets a person download, so:

1. Download these STL files in your browser: Chassis, Servo Mount, Lifting Hook, Line Sensor Mount, Battery Clip, Wheel.
2. Put them in `D:\RoboX\ROBOX_DIGITAL_TWIN\robot_description\meshes\printables\`.
3. Ask for the model to be updated from them. The files are not read automatically.

With a ruler and a kitchen scale, these help most:

| Measure | Model now |
|---|---|
| Overall length, arm stowed | 205 mm |
| Overall height, arm stowed | 74 mm |
| Middle of a wheel to the front of the caster cage | 146 mm |
| Mass with the four Duracell AA batteries in | 389 g |
| Mass of the four batteries alone | 92 g |

The full list is in [robot_model.md](robot_model.md#please-measure).

## 7. If something goes wrong

| Problem | What to do |
|---|---|
| "The robot is not running" | Start it in another terminal with `bash scripts/robot.sh start`, wait until the robot is visible, try again |
| `ros2`, `gz` or `rviz2` "not found" | Put `bash scripts/run.sh` in front, for example `bash scripts/run.sh rviz2` |
| Black Gazebo window | Close it and start with `ROBOX_SOFTWARE_GL=1 bash scripts/robot.sh start`; slower, but does not use the graphics card |
| "No such file or directory" | Run the `cd` line from section 1 first |
| The robot behaves strangely, or two robots react | Close every Gazebo window and start only one |
| Anything else | `python3 scripts/03_test_environment.py` checks the installation |

"process has died" printed while closing with Ctrl+C is harmless.

## 8. What not to conclude from it yet

The simulation agrees with its own settings. It has not been compared with your real robot. Many motor and
sensor values are estimates, so expect the real robot to drive and read somewhat differently.
