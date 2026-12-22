# Robot model (Phase 3)

Model of a stock SparkFun XRP with one servo arm. All sizes, masses and limits are in one file,
[robot_params.yaml](../robot_description/config/robot_params.yaml). Each value there says where it
comes from and whether it is an estimate.

![Plan](images/robot_plan.png)
![Front](images/robot_front_stowed.png)
![Arm up](images/robot_rear_arm_up.png)

## Look at it

In an Ubuntu terminal:

```bash
cd /mnt/d/RoboX/ROBOX_DIGITAL_TWIN
bash scripts/run.sh ros2 launch robox_gazebo robot.launch.py basket:=true   # Gazebo with physics
bash scripts/run.sh ros2 launch robox_description view_robot.launch.py      # RViz2 only; try arm_deg:=90
```

`rviz:=true` on the first command also opens RViz2. RViz2 has a saved "Top view" in its Views panel.
With Gazebo running, use a second terminal to move the robot:

```bash
bash scripts/run.sh ros2 topic pub -r 10 /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.1}}"   # Ctrl+C: it stops
bash scripts/run.sh ros2 topic pub --once /arm_angle std_msgs/msg/Float64 "{data: 1.57}"         # radians
```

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
- Sensor positions exist in the model. The sensors do not measure anything yet; that is Phase 4.
- The basket follows the rulebook: 80 x 80 x 60 mm body, handle top at 110 mm, 40 g.

## Test results

Run with `bash scripts/run.sh python3 robox_testing/simulation_tests/test_robot_model.py`.
Reports go to `data/logs/`. The run of 21 December 2026, 09:39 passed 18 of 18 model checks:

| Behaviour | Result |
|---|---|
| Mass, centre of mass | 405 g, 35 mm ahead of the axle, 27 mm above the floor |
| Standing still for 10 s | no movement |
| Arm at 0, 45, 90, 180° | reached; commands of 270° and −60° were held at 180° and 0° |
| Straight drive at 0.2 m/s | 0.200 m/s, no sideways drift, wheel odometry within 0.2 % |
| Turn on the spot at 1.5 rad/s | 1.481 rad/s; odometry 430° for a true 424° |
| Last drive command to standstill, from 0.2 m/s | 122 mm |

These show that the simulation is consistent with its settings, not that it matches the real robot.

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

- Estimated: most masses, tyre and caster friction, motor torque, top speed (0.40 m/s) and acceleration, servo speed and torque.
- Not tested: lifting the basket with the arm (Phase 8), any comparison with the real robot, battery sag, uneven floor.
- The two motors are identical in the model; differences between them come in Phase 4.
