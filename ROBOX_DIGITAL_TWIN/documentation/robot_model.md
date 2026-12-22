# Robot model (Phase 3)

Model of a stock SparkFun XRP with one servo arm. All sizes, masses and limits are in one file,
[robot_params.yaml](../robot_description/config/robot_params.yaml). Each value there says where it
comes from and whether it is an estimate.

![Plan](images/robot_plan.png)
![Front](images/robot_front_stowed.png)
![Arm up](images/robot_rear_arm_up.png)

## Look at it

In an Ubuntu terminal, `bash scripts/robot.sh start` opens it in Gazebo and `bash scripts/robot.sh look` in RViz2.
The [user guide](user_guide.md) explains all commands. RViz2 has a saved "Top view" in its Views panel.

Programs talk to the robot through these ROS topics: `/cmd_vel` (Twist), `/arm_angle` (radians, Float64),
`/wheel_odom` and `/joint_states`. Motor and sensor topics are listed in [sensor_model.md](sensor_model.md#ros-topics).

After changing `robot_params.yaml`, just start it again. After adding a new file, run `bash scripts/04_build.sh`.

## How it is built

- Origin: on the floor, midway between the drive wheels. x forward, y left, z up.
- URDF/Xacro holds the robot; the world and basket are SDF. Shapes are simple blocks and cylinders sized
  from the official XRP drawings. The drawing files are not copied, because their repository states no licence.
- Two driven wheels, two low-friction ball casters at the front.
- Arm angle: 0° stowed forward over the robot, 90° up, 180° out behind. The robot therefore picks up a basket
  behind it, by reversing. The servo command is limited to 0–180°. The joint's own stops are 2° wider, because
  Gazebo holds a joint stuck when it rests exactly on its stop.
- `drive_guard.py` passes on `/cmd_vel` and stops the robot 0.5 s after the last command. Without it,
  Gazebo would keep driving on the last command.
- Sensor positions are part of this model. How sensors and motors behave is in [sensor_model.md](sensor_model.md).
- The basket follows the rulebook: 80 x 80 x 60 mm body, handle top at 110 mm, 40 g.

## Test results

Run with `bash scripts/robot.sh test`.
Reports go to `data/logs/`. The run of 21 December 2026, 14:05 UTC, passed 18 of 18 model checks.
It uses ideal motors (`drive:=ideal`), so that it checks the body and not the motor model:

| Behaviour | Result |
|---|---|
| Mass, centre of mass | 389 g, 36 mm ahead of the axle, 27 mm above the floor |
| Standing still for 10 s | no movement |
| Arm at 0, 45, 90, 180° | reached; commands of 270° and −60° were held at 180° and 0° |
| Straight drive at 0.2 m/s | 0.200 m/s, no sideways drift, wheel odometry within 0.3 % |
| Turn on the spot at 1.5 rad/s | 1.481 rad/s; odometry 430° for a true 424° |
| Last drive command to standstill, from 0.2 m/s | 121 mm |

These show that the simulation is consistent with its settings, not that it matches the real robot.

The run at 10:21 passed 17 of 18: Gazebo did not close within 5 s and had to be stopped. It happened in 2 of 20
repeated runs. The close signal reached the shell that started Gazebo, not Gazebo itself. `robot.launch.py` now
starts Gazebo in place of that shell, and 20 repeated runs all closed normally.

## Values checked on 21 December 2026

| Value | Before | Now | Source |
|---|---|---|---|
| Motor stall torque per wheel | 0.15 N·m | 0.098 N·m | SparkFun's own measurement at 6 V (1 kg·cm). The motor maker states 0.15 |
| Motor length, width, height | 70 x 19 x 22.5 mm | 80 x 18.8 x 22.4 mm | Motor datasheet DG01D-E |
| Batteries | 4 AA, 118 g | 4 Duracell AA alkaline 1.5 V, 102 g with holder | Published typical 23 g per alkaline AA cell, plus a guessed 10 g holder |
| Top speed | 0.40 m/s | unchanged | Below the unloaded 0.44 m/s that the datasheet's 140 rpm at 4.5 V gives |
| Wheel diameter, track | 60 mm, 155 mm | unchanged | Official robot library, XRPLib |

Sources: [SparkFun motor page](https://www.sparkfun.com/hobby-motor-with-encoder-plastic-gear-pair-red.html),
[AA battery](https://en.wikipedia.org/wiki/AA_battery), XRPLib source code.

Could not be verified:

- **Body.** The Printables files need a person to download them. The model still uses the older official files.
  The one new file available, Ultrasonic Mount, is larger (30.2 x 30.7 x 49.0 mm against 27.5 x 29.3 x 45.2 mm),
  so other parts may have changed too.
- **Duracell's own weight figure**, the battery holder and the motor mass.
- **Falling battery voltage.** Four new cells give about 6 V and less as they empty, which slows the motors.
  Phase 4 simulates this from published typical cells, not from yours.

## Rulebook size limits: three are not met by the model

| Limit | Allowed | Model |
|---|---|---|
| Length, arm stowed | 200 mm | **205 mm** |
| Width | 200 mm | 191 mm |
| Height, arm stowed | 60 mm | **74 mm** |
| Turning circle | 320 mm | **337 mm** |

Length and height come from the servo and its mount on the rear rail. The turning circle comes from the
distance between the drive axle and the front caster cages. The axle position was read from the drawings to
about ±2 mm. The model assumes the standard servo position, so check the real robot before acting on this.

## Please measure

Change the value in `robot_params.yaml` and set `est: false`.

1. Overall length, width and height with the arm stowed.
2. Mass with batteries.
3. From the middle of a wheel to the front of the caster cage, and to the rear of the servo.
4. Wheel diameter, and the distance between the centres of the two tyres.
5. Servo pivot height, and arm length from pivot to tip.
6. Line sensors: distance ahead of the axle, spacing, height above the floor.
7. Ultrasonic sensor: distance ahead of the axle and height.

## Estimated or not tested

- Estimated: most masses, tyre and caster friction, top speed (0.40 m/s) and acceleration, servo speed and torque.
- Not tested: lifting the basket with the arm (Phase 8), any comparison with the real robot, uneven floor.
- The right motor is set 4 % weaker than the left. That is a guess; see [sensor_model.md](sensor_model.md).
