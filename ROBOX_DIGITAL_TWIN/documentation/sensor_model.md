# Motors, sensors and servo (Phase 4)

How the simulated motors, battery, sensors and servo behave, how to use them, and how they were tested.
All settings are in one file, [sensor_params.yaml](../robot_description/config/sensor_params.yaml). Each value
says where it comes from and whether it is an estimate. Restart the simulation after a change.

The parts are deliberately imperfect: a program that only works with perfect sensors would fail on the real robot.

## Use them in a robot program

The simulated robot answers to the same kind of calls as SparkFun's XRPLib. Start the simulation with
`bash scripts/robot.sh start`, save this as `example.py` in any folder, and in a second Ubuntu terminal run it:

```python
from robox_simulation.adapters.xrp_sim import Robot

robot = Robot()
robot.drivetrain.straight(20)                      # cm
robot.drivetrain.turn(90)                          # degrees, positive = left
print(robot.rangefinder.distance())                # cm, 65535 = no echo
print(robot.reflectance.get_left(), robot.reflectance.get_right())   # 0 = white, 1 = black
print(robot.imu.get_yaw(), robot.board.get_battery_voltage())
robot.servo_one.set_angle(90)
robot.sleep(1)                                     # simulated seconds
robot.close()
```

```bash
cd /mnt/d/RoboX/ROBOX_DIGITAL_TWIN
source scripts/env.sh
python3 /path/to/example.py
```

Use `robot.sleep()` and `robot.ticks_ms()`, not Python's `time`, because the simulation can run slower than real time.
The normal world has no tape and no walls, so there the line sensors read floor (about 0.865) and the distance is 65535.

## ROS topics

| Topic | Type | Content |
|---|---|---|
| `/cmd_vel` (in) | Twist | wanted speed; the robot stops when commands stop coming |
| `/motor_effort` (in) | Float32Array | left and right motor, −1 to 1 |
| `/arm_angle` (in) | Float64 | arm angle in radians |
| `/button` (in) | Bool | press the user button |
| `/encoder_left`, `/encoder_right` | Int32 | wheel counts |
| `/line_left`, `/line_right` | Float32 | 0 = white, 1 = black |
| `/ultrasonic_cm` | Float32 | distance, 65535 = no echo |
| `/imu` | Imu | turning rates and acceleration |
| `/battery` | BatteryState | voltage |
| `/led` | Bool | state of the LED |
| `/wheel_odom`, `/joint_states`, `/tf`, `/clock` | | position from the wheels, joints, time |

Example: `bash scripts/run.sh ros2 topic echo /ultrasonic_cm --once`

## How each part behaves

**Motors.** Torque follows voltage and falls with speed, using SparkFun's figures at 6 V: 0.098 N·m stalled, 240 rpm
unloaded. Since Phase 5 the left wheel skids and loses about 3 % ([arena.md](arena.md)). About 12 % effort is lost to friction, so small efforts do not move the robot. The motors are driven in 50 Hz
pulses like the real board. The right motor is 4 % weaker (a guess), and both vary slowly by 3 %.

**Battery.** Four AA cells: 6.3 V when new, less as they empty, and less while current flows. Set `battery.used` to 0.5
to try half-used cells.

**Encoders.** 585 counts per wheel turn, changeable with `counts_per_rev`. The edges are slightly uneven, and lost counts can be
switched on with `missed_chance`. A slipping wheel is counted although the robot does not move.

**IMU.** Gyroscope and accelerometer at 208 readings per second, with noise, a constant error that is new at every start,
slow drift, a 1.5 % scale error, and vibration while driving. As on the real chip there is no ready-made orientation; the
program adds up the turning rate, so calibrate while the robot stands still.

**Ultrasonic sensor.** 25 readings per second, 2 to 400 cm. The echo depends on the size, distance and angle of what the beam
hits, so a wall seen at a steep angle can be missed. About 1 % of echoes are lost and 0.3 % are wrong. Readings are 0.7 cm
long, as in the user's data, and about 1 % short because the air is set to 25 °C and XRPLib assumes about 20 °C.

**Line sensors.** Two infrared sensors, not a camera. Each sees a 5 mm patch of floor and answers within about 1 ms, with noise and a
small difference between left and right. The floor reads 0.865 and tape 0.938, from the user's track (black tape, light grey floor). Any box in the world file whose visual name starts with `tape_` counts as
black tape. The robot program only gets the two readings, never the map.

**Servo (GPIO16).** Command 0 to 200°, limited force, and it needs time to move. It has no force before the first
command or after `free()`. The arm itself stops at about 180°. Named positions: stowed 0°, pickup 160°, lift 135°,
carry 120°, release 165°. Whether they really pick up the basket is checked in Phase 8.

## Test results

`bash scripts/robot.sh test-sensors` runs 56 checks without a window in about 1.5 minutes. Add a group name to run a part:
`motors`, `low-battery`, `imu`, `ultrasonic`, `line`, `servo`, `ros`, `reset`.
`bash scripts/robot.sh test-models` runs 33 checks of the formulas in a few seconds.

Run of 21 December 2026, 15:22 UTC ([report](../data/logs/sensors_20261221_152235.md)): 56 of 56 passed. In this test the
left wheel skid and the random motor torque are switched off, so that each part can be checked by itself.

| Check | Measured |
|---|---|
| Speed at half and full effort | 28 and 73 cm/s |
| Full effort, nearly empty battery | 46 cm/s |
| Rolling on after full speed | 6.9 cm |
| Equal effort on both motors | curves 6.8° to the right in 53 cm |
| `straight(100)` | 100.3 cm, turned 0.1° |
| Pushing against a wall | encoders count 47 cm, robot moves 0 |
| 90° turns by gyro | 88.1° to 88.2° |
| Heading drift, standing still | 0.017° in 30 s |
| Ultrasonic, wall at 5, 100, 380 cm | 5.7, 100.0, 378.2 cm |
| Line sensors on floor, on tape | about 0.867, about 0.938 |
| Tape shapes | junction, stop bar, double bar, corner, line end, finish marker read as expected |
| Servo, five named positions | within 2°; 0 to 170° in 0.34 s |
| After a reset in Gazebo | robot, encoders, motors and sensors work again from the start |

These checks compare the simulation with its own settings, **not with the real robot**.

## Assumptions and what is not tested

- Lines with `est: true` are estimates; `bash scripts/robot.sh guesses` lists them. The least certain are the
  difference between the motors, the line sensor readings, servo force, wheel grip and caster friction.
- Assumed, not confirmed: with zero effort the motor driver brakes the motor, so "coast" and "brake" behave the same.
- Shiny tape and an uneven floor are guesses, used in arena levels 2 to 4. The robot's own shadow is ignored.
- The ultrasonic sensor ignores echoes that bounce off two surfaces, which matter in corners.
- The mission logic does not exist yet. The tests show that a junction or finish marker gives the right readings,
  not that the robot recognises it.
- Use Gazebo's full reset. Resetting only the models leaves encoders and clock running.

## Worth measuring on the real robot

1. Line sensor values on the official mat and its tape, left and right.
2. Speed at full effort with new batteries, and the battery voltage.
3. How far it curves in 1 m with equal effort on both motors.
4. Ultrasonic reading at 20, 50 and 100 cm from a wall.
5. Which way the servo turns, and the arm angle at command 0.
