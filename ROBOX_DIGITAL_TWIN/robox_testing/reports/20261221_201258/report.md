# Automated tests A-M, 20261221_201258

Simulation only: a pass does not prove that the real robot can do it.
Program: `robot_programs/competition_robot_full`. Command: `python3 robox_testing/run_tests.py --groups A B C D E`. Took 16 s.

| Group | | Passed |
|---|---|---|
| A | Sensors | 17 of 17 |
| B | Motors | 9 of 9 |
| C | Encoders | 2 of 2 |
| D | Speed control (PID) | 3 of 3 |
| E | Turning | 2 of 3 |

| ID | Test | Configuration | Expected | Actual | Sim. time s | Position error mm | Angle error deg | Collisions | Cells | Result |
|---|---|---|---|---|---|---|---|---|---|---|
| A-001 | ImuModel.test_bias_differs_per_seed | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| A-002 | ImuModel.test_drift_grows_with_square_root_of_time | model settings | behaves like its settings and data sheet | as expected | 14.1 |  |  | 0 |  | **PASS** |
| A-003 | ImuModel.test_noise_and_rounding | model settings | behaves like its settings and data sheet | as expected | 0.1 |  |  | 0 |  | **PASS** |
| A-004 | ImuModel.test_range_limit | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| A-005 | UltrasonicModel.test_distance_scale_uses_speed_of_sound | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| A-006 | UltrasonicModel.test_dropout_and_false_echo_rate | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| A-007 | UltrasonicModel.test_flat_wall | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| A-008 | UltrasonicModel.test_floor_in_front_of_a_wall_does_not_shorten_the_distance | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| A-009 | UltrasonicModel.test_invalid_readings | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| A-010 | UltrasonicModel.test_noise | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| A-011 | UltrasonicModel.test_small_far_object_is_not_heard | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| A-012 | LineSensorModel.test_black_white_and_edge | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| A-013 | LineSensorModel.test_flaws_of_floor_and_tape | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| A-014 | LineSensorModel.test_lifted_reads_dark | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| A-015 | LineSensorModel.test_noise_and_response | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| A-016 | LineSensorModel.test_tape_map | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| A-017 | LineSensorModel.test_world_file | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| B-018 | MotorModel.test_dead_band | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| B-019 | MotorModel.test_direction_limit_and_gain | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| B-020 | MotorModel.test_matches_data_sheet_points | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| B-021 | MotorModel.test_pwm_average_equals_effort | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| B-022 | MotorModel.test_torque_ripple_size | model settings | behaves like its settings and data sheet | as expected | 0.5 |  |  | 0 |  | **PASS** |
| B-023 | BatteryModel.test_curve | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| B-024 | BatteryModel.test_sag_and_use | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| B-025 | ServoModel.test_force_limit_and_named_positions | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| B-026 | ServoModel.test_no_force_until_commanded_and_when_free | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| C-027 | EncoderModel.test_resolution_and_lost_counts | model settings | behaves like its settings and data sheet | as expected | 0.1 |  |  | 0 |  | **PASS** |
| C-028 | EncoderModel.test_turns_there_and_back | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| D-029 | SpeedController.test_low_battery_gets_more_effort | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| D-030 | SpeedController.test_pid_limits_and_done | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| D-031 | SpeedController.test_reaches_speed_with_the_motor_model | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| E-032 | turns 90/180 deg, robot as the settings say | robot as the settings say | every turn within 4 deg of the goal | errors -1.0, -2.3, -1.3, -2.3, -1.4, -0.3 deg | 9.9 |  | 2.3 | 0 |  | **PASS** |
| E-033 | turns 90/180 deg, robot slip=0.4 | robot slip=0.4 | every turn within 4 deg of the goal | errors -1.2, -2.4, -1.5, -2.6, -1.8, -0.8 deg | 10.9 |  | 2.6 | 0 |  | **PASS** |
| E-034 | turns 90/180 deg, robot yaw=1.045 | robot yaw=1.045 | every turn within 4 deg of the goal | errors -3.7, -7.3, -3.8, -9.9, -6.4, -0.2 deg | 9.8 |  | 9.9 | 0 |  | **FAIL** |

Sensor faults switched on in every fast-simulation run: 
