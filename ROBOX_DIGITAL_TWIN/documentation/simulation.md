# Simulation

Two simulations drive the same robot program. Neither is the real robot.

| | Gazebo (ROS 2 Jazzy, Gazebo Harmonic) | Fast 2-D simulation |
|---|---|---|
| file | `robox_simulation/`, `gazebo_simulation/`, `robot_description/` | `robot_programs/phase7_maze/fast_check.py` |
| speed | real time: a whole mission 4 to 6 minutes, about 1.5 CPU cores each | 1 to 3 seconds per mission, 12 at once |
| physics | 3-D bodies, wheel friction, motor and battery models, a basket that can be pushed and tipped over, a servo arm | flat: wheel speeds with lag, skid of the left wheel, rectangles for robot, walls and obstacles |
| sensors | line sensors from the tape map, ultrasonic ray model with lost and false echoes, gyro with bias, drift and scale error, encoders | the same sensor models, simplified rays |
| basket | real contact with the hook | "does the hook reach through the handle (within 9 mm and 12 degrees)?" |
| used for | the final checks, the dashboard's Gazebo view | finding mistakes, many fields, the automated tests |

Results in Gazebo are only valid when the computer keeps up: every run prints `pace` (simulated seconds per real second).
Below 0.9 the computer was overloaded and the result says little. Run at most 3 Gazebo simulations at once on this computer.

## The fields (rulebook)

`competition_arena/` draws a new field for every number, in four levels (see [arena.md](arena.md)): 1 practice pieces, 2 basic,
3 competition, 4 extra hard (more gaps, more corners, tighter walls). The same level and number always give the same field.
Grid 350 mm, T-junctions only, pick and drop stations with a basket 80 x 80 x 60 mm, a roadblock, a 5 x 5 maze with random walls.

## What makes it hard on purpose

* the left wheel skids (Gazebo: friction 0.45 against 0.9 on the right; fast: 25 % lost, changing every 0.2 s), as the team saw;
* the right motor is 4 % weaker; dead bands 0.10 / 0.12 as measured;
* gyro: a different scale error at every start (up to 1.5 %) on top of the measured 1.5 %, bias drift;
* ultrasonic: 1 to 3 % lost echoes, false echoes, nothing from a wall at more than 12 degrees slant;
* line sensors: noise, uneven floor, 5 mm spot, the measured floor and tape values.

## Commands

```bash
cd /mnt/d/RoboX/ROBOX_DIGITAL_TWIN
bash scripts/robot.sh arena 3 17                       # field 17 of level 3 in Gazebo with a window
bash scripts/robot.sh run-code robot_programs/competition_robot_full/main.py      # in a second terminal
bash scripts/robot.sh try-fields --program full --level 3 --fields 2 --first 50 --parts W --robot "BASKET=1" --workers 2
python3 robot_programs/phase7_maze/fast_check.py --part W --level 2 3 4 --fields 20 --first 100 --set "BASKET=1"
python3 robot_programs/phase7_maze/fast_check.py --part W --level 3 --fields 1 --first 7 --show     # with the whole log
bash scripts/robot.sh dashboard                        # all of it in the browser, see dashboard.md
```

`--set "NAME=VALUE ..."` changes a robot setting (settings.py), `--robot "slip=0.4 yaw=1.03 ahead=78 sonar=100 track=150"`
changes the simulated robot (skid, gyro scale, line sensor and sonar position, wheel track): this is how the tests check what
happens when the real robot is not like the settings.

Gazebo settings: `robot_description/config/robot_params.yaml` and `sensor_params.yaml`; any one can be changed for one run with
`ROBOX_SET="wheel.slip_left=0.6 imu.gyro_drift_dps=0.05" bash scripts/robot.sh ...`. `bash scripts/robot.sh guesses` lists the
values that are estimates.
