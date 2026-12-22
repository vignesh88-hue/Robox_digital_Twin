# Hardware integration and sim-to-real (phase 12)

**Do not assume that a simulation success guarantees physical success.** Everything in this project was tested in two
simulations and in MicroPython on a computer, never on the real robot.

## 1. One program for both

The robot program (`robot_programs/competition_robot_full/`) uses only XRPLib calls that exist on the real XRP:
`EncodedMotor.get_default_encoded_motor(1/2)` (`set_effort`, `get_position`), `IMU.get_default_imu()` (`get_yaw`, `calibrate`),
`Reflectance.get_default_reflectance()` (`get_left`, `get_right`), `Rangefinder.get_default_rangefinder()` (`distance`),
`Board.get_default_board()` (`led_on/off`, `is_button_pressed`, `get_battery_voltage`), `Servo.get_default_servo(1)` (`set_angle`,
`free`) and `time.ticks_ms/ticks_diff/ticks_add/sleep_ms`. No ROS, no WiFi (switched off at start), no Gazebo data.

| Simulation | How it gives the same interface |
|---|---|
| Gazebo | `robox_simulation/adapters/xrp_sim.py` is an XRPLib with the same classes, fed by the Gazebo sensors (`scripts/robot.sh run FILE`) |
| fast 2-D | `robot_programs/phase7_maze/fast_check.py` puts small stand-ins for the same calls in place |
| MicroPython | `robot_programs/phase6_line_and_gaps/micropython_check.py` runs the files in the real MicroPython 1.28 with the real XRPLib source, only the chip registers are simulated |

## 2. Copy to the robot

Copy `main.py route_follower.py maze.py mission.py settings.py check_robot.py arm_test.py` from `competition_robot_full/` to the
top folder of the XRP with Thonny (View > Files, right click > Upload). `main.py` starts by itself when the robot is switched on.
On a `MemoryError` use the `.mpy` files from `competition_robot_full/spare/` instead of the `.py` files of the same name.

## 3. Measure the real robot

| What | How | Setting |
|---|---|---|
| line sensors floor and tape | `check_robot.py` steps 2 and 3 | none (the program learns them at the start); contrast must be above 0.03 |
| sonar | `check_robot.py` step 4, box at 200 mm | SONAR_OFFSET |
| gyro drift and scale | `check_robot.py` steps 5 and 6 (one full turn by hand) | GYRO_SCALE |
| distance | `check_robot.py` step 7, measure the 500 mm drive with a ruler | MM_PER_COUNT_WHEEL |
| 90 degree turn | `check_robot.py` step 8 | (check only) |
| arm | `arm_test.py` | ARM_STOW, ARM_PICK, ARM_CARRY, ARM_RELEASE |
| sizes | ruler | SENSOR_AHEAD, SENSORS_APART, SONAR_AHEAD, CORNER, HOOK_BEHIND |

At the end `check_robot.py` prints one line `For data/calibration/measurements.json ...` with the numbers: copy them into
`data/calibration/measurements.json` and add the ruler values.

## 4. Calibration transfer: real numbers into the robot AND the simulation

```bash
python3 robox_hardware/calibration_transfer.py
```

It reads `data/calibration/measurements.json` and writes `data/calibration/transfer_<time>.md` with
* a comparison table: real value, simulation value, difference, "matches" or "DIFFERS" or "NOT MEASURED";
* the lines for `settings.py` on the robot;
* `ROBOX_SET="..."` for every Gazebo command and `--robot "..."` for the fast simulation, so that the simulations use the real values.

Then run the tests again with these values ([testing.md](testing.md)). If the robot printed a run (Thonny shell saved as a text
file), compare it with the simulation:

```bash
python3 robox_hardware/calibration_transfer.py --log robot_run.txt
```

It compares line sensor contrast, gyro creep at rest, left wheel skid, station depth, roadblock and the states reached.

## 5. What was compared and what was not

Filled in from the team's measurements of 21 December 2026 (`data/real_robot/CALIBRATION_HISTORY.md`):

| Part | Real | Simulation | State |
|---|---|---|---|
| motor dead band | 0.10 left, 0.12 right | 0.12 / 0.125 | close |
| encoder | 585 counts per turn; 184.7 mm per turn after the 250 mm runs | 585, 188.5 mm | the program uses the real value |
| turning (gyro) | 90 deg read as 91.36 | random 1.5 % scale error plus 1.5 % fixed | program uses GYRO_SCALE 0.9851 |
| gyro drift | 0.075 deg/s at rest | random walk 0.02 deg/s per root second | the program measures it while standing |
| IR line sensors | floor 0.868/0.861, tape 0.938/0.937 | 0.8645 / 0.9375 | matches |
| ultrasonic | reads 6.9 mm too far at 120 mm | 6.9 mm | matches; other distances not measured |
| left wheel skid | seen by the team, not measured | 25 % (fast), friction 0.45 (Gazebo) | estimate |
| PID / line following | team's own LineFollowerV2 lost the line at sharp turns | the program here follows the line in simulation | NOT tried on the robot |
| line reacquisition after gaps | not measured | tested in simulation | NOT tried on the robot |
| maze localisation | not measured | tested in simulation | NOT tried on the robot |
| servo | stow 90, pickup 45, carry 30, release 90 (direction unknown) | model angles 120/165/120/165 | DIFFERENT, run arm_test.py |
| wheel track | 149.98 mm | 149.98 (fast), 155 (Gazebo model) | Gazebo model 5 mm wider |

## 6. Order on competition morning

1. `check_robot.py`: all steps without PROBLEM.
2. `arm_test.py` if the basket is to be used; else keep `BASKET = 0`.
3. A practice run on the practice track: look at Thonny's shell, the `STATE` lines show how far it came.
4. If it goes wrong: TEAM_GUIDE (settings to change), and the fallback `robot_programs/competition_robot/` (line, gaps, roadblock only).
