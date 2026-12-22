# Simulated results

21 December 2026 17:44. Gazebo simulation, not the real robot. 12 of 12 runs passed.

A run passes when the robot reaches the end, says so itself, and touches no wall and pushes no obstacle.
Part A = start to roadblock, part B = maze exit to finish. Solving the maze is a later phase. `.svg` = map with the robot's way in red, `.txt` = what the program printed.

| Program | Level | Passed | Touched a wall | Pushed an obstacle |
|---|---|---|---|---|
| robot | 3 | 12 of 12 | 0 | 0 |

| Run | Result | Ended with | Cells | Gaps | Seconds | Notes |
|---|---|---|---|---|---|---|
| [robot_level3_field12_B_sensors10mmfurther](robot_level3_field12_B_sensors10mmfurther.svg) | passed | finish | 16/16 | 2/2 | 111.4 | SENSOR_AHEAD=60 |
| [robot_level3_field13_B_sensors10mmnearer](robot_level3_field13_B_sensors10mmnearer.svg) | passed | finish | 20/20 | 2/2 | 158.5 | SENSOR_AHEAD=80 |
| [robot_level3_field12_B_sensors4mmwider](robot_level3_field12_B_sensors4mmwider.svg) | passed | finish | 16/16 | 2/2 | 110.5 | SENSORS_APART=18 |
| [robot_level3_field13_B_sensors4mmcloser](robot_level3_field13_B_sensors4mmcloser.svg) | passed | finish | 20/20 | 2/2 | 135.5 | SENSORS_APART=26 |
| [robot_level3_field12_B_gyro2percent](robot_level3_field12_B_gyro2percent.svg) | passed | finish | 16/16 | 2/2 | 110.2 | yaw=1.035 |
| [robot_level3_field13_B_gyro-2percent](robot_level3_field13_B_gyro-2percent.svg) | passed | finish | 20/20 | 2/2 | 135.1 | yaw=0.995 |
| [robot_level3_field12_B_wheel4percent](robot_level3_field12_B_wheel4percent.svg) | passed | finish | 16/16 | 2/2 | 111.3 | MM_PER_COUNT_WHEEL=192 |
| [robot_level3_field13_B_slowchip](robot_level3_field13_B_slowchip.svg) | passed | finish | 20/20 | 2/2 | 140.0 | LOOP_MS=20 sonar_ms=15 |
| [robot_level3_field12_B_speed120](robot_level3_field12_B_speed120.svg) | passed | finish | 16/16 | 2/2 | 121.7 | SPEED=120 |
| [robot_level3_field13_B_sidestep220](robot_level3_field13_B_sidestep220.svg) | passed | finish | 20/20 | 2/2 | 135.4 | SIDE_STEP=220 |
| [robot_level3_field12_B_seen20](robot_level3_field12_B_seen20.svg) | passed | finish | 16/16 | 2/2 | 110.9 | SEEN=0.2 |
| [robot_level3_field13_B_seen45](robot_level3_field13_B_seen45.svg) | passed | finish | 20/20 | 2/2 | 135.3 | SEEN=0.45 |
