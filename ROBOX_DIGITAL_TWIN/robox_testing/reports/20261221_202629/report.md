# Automated tests A-M, 20261221_202629

Simulation only: a pass does not prove that the real robot can do it.
Program: `robot_programs/competition_robot_full`. Command: `python3 robox_testing/run_tests.py `. Took 20 s.

| Group | | Passed |
|---|---|---|
| A | Sensors | 17 of 17 |
| B | Motors | 9 of 9 |
| C | Encoders | 2 of 2 |
| D | Speed control (PID) | 3 of 3 |
| E | Turning | 2 of 3 |
| F | Line following | 35 of 35 |
| G | Junctions and stations | 35 of 35 |
| H | Gaps | 35 of 35 |
| I | Roadblock | 34 of 35 |
| J | Basket pick-up | 28 of 29 |
| K | Basket delivery | 27 of 29 |
| L | Maze | 26 of 35 |
| M | Full mission | 28 of 38 |

| ID | Test | Configuration | Expected | Actual | Sim. time s | Position error mm | Angle error deg | Collisions | Cells | Result |
|---|---|---|---|---|---|---|---|---|---|---|
| A-001 | ImuModel.test_bias_differs_per_seed | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| A-002 | ImuModel.test_drift_grows_with_square_root_of_time | model settings | behaves like its settings and data sheet | as expected | 5.8 |  |  | 0 |  | **PASS** |
| A-003 | ImuModel.test_noise_and_rounding | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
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
| B-022 | MotorModel.test_torque_ripple_size | model settings | behaves like its settings and data sheet | as expected | 0.2 |  |  | 0 |  | **PASS** |
| B-023 | BatteryModel.test_curve | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| B-024 | BatteryModel.test_sag_and_use | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| B-025 | ServoModel.test_force_limit_and_named_positions | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| B-026 | ServoModel.test_no_force_until_commanded_and_when_free | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| C-027 | EncoderModel.test_resolution_and_lost_counts | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| C-028 | EncoderModel.test_turns_there_and_back | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| D-029 | SpeedController.test_low_battery_gets_more_effort | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| D-030 | SpeedController.test_pid_limits_and_done | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| D-031 | SpeedController.test_reaches_speed_with_the_motor_model | model settings | behaves like its settings and data sheet | as expected | 0.0 |  |  | 0 |  | **PASS** |
| E-032 | turns 90/180 deg, robot as the settings say | robot as the settings say | every turn within 4 deg of the goal | errors -1.0, -2.3, -1.3, -2.3, -1.4, -0.3 deg | 9.9 |  | 2.3 | 0 |  | **PASS** |
| E-033 | turns 90/180 deg, robot slip=0.4 | robot slip=0.4 | every turn within 4 deg of the goal | errors -1.2, -2.4, -1.5, -2.6, -1.8, -0.8 deg | 10.9 |  | 2.6 | 0 |  | **PASS** |
| E-034 | turns 90/180 deg, robot yaw=1.045 | robot yaw=1.045 | every turn within 4 deg of the goal | errors -3.7, -7.3, -3.8, -9.9, -6.4, -0.2 deg | 9.8 |  | 9.9 | 0 |  | **FAIL** |
| F-035 | follows the line to the maze | level 2 field 700, basket | reaches the maze entrance without leaving the line for good | reached the maze | 174.4 |  |  | 0 |  | **PASS** |
| G-036 | finds the maze entrance branch | level 2 field 700, basket | turns into the right branch after the roadblock | found | 174.4 |  |  | 0 |  | **PASS** |
| H-037 | crosses 2 gaps | level 2 field 700, basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 174.4 |  |  | 0 |  | **PASS** |
| I-038 | stops at the roadblock and shows the LED | level 2 field 700, basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 174 mm before it (closest 99), LED 1.5 s, touched 0 | 174.4 | 174.3 |  | 0 |  | **PASS** |
| J-039 | lifts the basket | level 2 field 700, basket | hook goes through the handle and lifts it | delivered 2 4 | 174.4 |  |  | 0 |  | **PASS** |
| K-040 | delivers the basket | level 2 field 700, basket | basket fully inside the 200 x 200 mm drop zone | delivered 2 4 | 174.4 | 4.5 |  | 0 |  | **PASS** |
| L-041 | maps and leaves the maze | level 2 field 700, basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 7 entries, shortest 7, walls touched 0, left the maze | 174.4 |  |  | 0 | 7 | **PASS** |
| M-042 | whole mission | level 2 field 700, basket | finish reached within the run time, nothing touched | finish after 174 s, touched 0 | 174.4 |  |  | 0 | 7 | **PASS** |
| F-043 | follows the line to the maze | level 2 field 701, basket | reaches the maze entrance without leaving the line for good | reached the maze | 198.2 |  |  | 0 |  | **PASS** |
| G-044 | finds the maze entrance branch | level 2 field 701, basket | turns into the right branch after the roadblock | found | 198.2 |  |  | 0 |  | **PASS** |
| H-045 | crosses 2 gaps | level 2 field 701, basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 198.2 |  |  | 0 |  | **PASS** |
| I-046 | stops at the roadblock and shows the LED | level 2 field 701, basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 172 mm before it (closest 103), LED 1.5 s, touched 0 | 198.2 | 171.7 |  | 0 |  | **PASS** |
| J-047 | lifts the basket | level 2 field 701, basket | hook goes through the handle and lifts it | delivered 3 4 | 198.2 |  |  | 0 |  | **PASS** |
| K-048 | delivers the basket | level 2 field 701, basket | basket fully inside the 200 x 200 mm drop zone | delivered 3 4 | 198.2 | 5.0 |  | 0 |  | **PASS** |
| L-049 | maps and leaves the maze | level 2 field 701, basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 11 entries, shortest 9, walls touched 0, left the maze | 198.2 |  |  | 0 | 11 | **PASS** |
| M-050 | whole mission | level 2 field 701, basket | finish reached within the run time, nothing touched | finish after 198 s, touched 0 | 198.2 |  |  | 0 | 11 | **PASS** |
| F-051 | follows the line to the maze | level 2 field 702, basket | reaches the maze entrance without leaving the line for good | reached the maze | 200.5 |  |  | 0 |  | **PASS** |
| G-052 | finds the maze entrance branch | level 2 field 702, basket | turns into the right branch after the roadblock | found | 200.5 |  |  | 0 |  | **PASS** |
| H-053 | crosses 2 gaps | level 2 field 702, basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 200.5 |  |  | 0 |  | **PASS** |
| I-054 | stops at the roadblock and shows the LED | level 2 field 702, basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 169 mm before it (closest 104), LED 1.5 s, touched 0 | 200.5 | 169.5 |  | 0 |  | **PASS** |
| J-055 | lifts the basket | level 2 field 702, basket | hook goes through the handle and lifts it | delivered 2 4 | 200.5 |  |  | 0 |  | **PASS** |
| K-056 | delivers the basket | level 2 field 702, basket | basket fully inside the 200 x 200 mm drop zone | delivered 2 4 | 200.5 | 4.5 |  | 0 |  | **PASS** |
| L-057 | maps and leaves the maze | level 2 field 702, basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 9 entries, shortest 9, walls touched 0, left the maze | 200.5 |  |  | 0 | 9 | **PASS** |
| M-058 | whole mission | level 2 field 702, basket | finish reached within the run time, nothing touched | finish after 201 s, touched 0 | 200.5 |  |  | 0 | 9 | **PASS** |
| F-059 | follows the line to the maze | level 2 field 703, basket | reaches the maze entrance without leaving the line for good | reached the maze | 196.7 |  |  | 0 |  | **PASS** |
| G-060 | finds the maze entrance branch | level 2 field 703, basket | turns into the right branch after the roadblock | found | 196.7 |  |  | 0 |  | **PASS** |
| H-061 | crosses 2 gaps | level 2 field 703, basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 196.7 |  |  | 0 |  | **PASS** |
| I-062 | stops at the roadblock and shows the LED | level 2 field 703, basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 170 mm before it (closest 27), LED 1.5 s, touched 0 | 196.7 | 169.8 |  | 0 |  | **PASS** |
| J-063 | lifts the basket | level 2 field 703, basket | hook goes through the handle and lifts it | delivered 2 3 | 196.7 |  |  | 0 |  | **PASS** |
| K-064 | delivers the basket | level 2 field 703, basket | basket fully inside the 200 x 200 mm drop zone | delivered 2 3 | 196.7 | 3.6 |  | 0 |  | **PASS** |
| L-065 | maps and leaves the maze | level 2 field 703, basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 7 entries, shortest 7, walls touched 0, left the maze | 196.7 |  |  | 0 | 7 | **PASS** |
| M-066 | whole mission | level 2 field 703, basket | finish reached within the run time, nothing touched | finish after 197 s, touched 0 | 196.7 |  |  | 0 | 7 | **PASS** |
| F-067 | follows the line to the maze | level 2 field 704, basket | reaches the maze entrance without leaving the line for good | reached the maze | 187.0 |  |  | 0 |  | **PASS** |
| G-068 | finds the maze entrance branch | level 2 field 704, basket | turns into the right branch after the roadblock | found | 187.0 |  |  | 0 |  | **PASS** |
| H-069 | crosses 2 gaps | level 2 field 704, basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 187.0 |  |  | 0 |  | **PASS** |
| I-070 | stops at the roadblock and shows the LED | level 2 field 704, basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 169 mm before it (closest 103), LED 1.5 s, touched 0 | 187.0 | 168.9 |  | 0 |  | **PASS** |
| J-071 | lifts the basket | level 2 field 704, basket | hook goes through the handle and lifts it | delivered 1 4 | 187.0 |  |  | 0 |  | **PASS** |
| K-072 | delivers the basket | level 2 field 704, basket | basket fully inside the 200 x 200 mm drop zone | delivered 1 4 | 187.0 | 4.1 |  | 0 |  | **PASS** |
| L-073 | maps and leaves the maze | level 2 field 704, basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 9 entries, shortest 9, walls touched 0, left the maze | 187.0 |  |  | 0 | 9 | **PASS** |
| M-074 | whole mission | level 2 field 704, basket | finish reached within the run time, nothing touched | finish after 187 s, touched 0 | 187.0 |  |  | 0 | 9 | **PASS** |
| F-075 | follows the line to the maze | level 2 field 705, basket | reaches the maze entrance without leaving the line for good | reached the maze | 190.1 |  |  | 0 |  | **PASS** |
| G-076 | finds the maze entrance branch | level 2 field 705, basket | turns into the right branch after the roadblock | found | 190.1 |  |  | 0 |  | **PASS** |
| H-077 | crosses 2 gaps | level 2 field 705, basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 190.1 |  |  | 0 |  | **PASS** |
| I-078 | stops at the roadblock and shows the LED | level 2 field 705, basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 167 mm before it (closest 79), LED 1.5 s, touched 0 | 190.1 | 167.3 |  | 0 |  | **PASS** |
| J-079 | lifts the basket | level 2 field 705, basket | hook goes through the handle and lifts it | delivered 1 3 | 190.1 |  |  | 0 |  | **PASS** |
| K-080 | delivers the basket | level 2 field 705, basket | basket fully inside the 200 x 200 mm drop zone | delivered 1 3 | 190.1 | 3.2 |  | 0 |  | **PASS** |
| L-081 | maps and leaves the maze | level 2 field 705, basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 7 entries, shortest 7, walls touched 0, left the maze | 190.1 |  |  | 0 | 7 | **PASS** |
| M-082 | whole mission | level 2 field 705, basket | finish reached within the run time, nothing touched | finish after 190 s, touched 0 | 190.1 |  |  | 0 | 7 | **PASS** |
| F-083 | follows the line to the maze | level 2 field 706, basket | reaches the maze entrance without leaving the line for good | reached the maze | 187.9 |  |  | 0 |  | **PASS** |
| G-084 | finds the maze entrance branch | level 2 field 706, basket | turns into the right branch after the roadblock | found | 187.9 |  |  | 0 |  | **PASS** |
| H-085 | crosses 2 gaps | level 2 field 706, basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 187.9 |  |  | 0 |  | **PASS** |
| I-086 | stops at the roadblock and shows the LED | level 2 field 706, basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 172 mm before it (closest 97), LED 1.5 s, touched 0 | 187.9 | 171.8 |  | 0 |  | **PASS** |
| J-087 | lifts the basket | level 2 field 706, basket | hook goes through the handle and lifts it | delivered 2 3 | 187.9 |  |  | 0 |  | **PASS** |
| K-088 | delivers the basket | level 2 field 706, basket | basket fully inside the 200 x 200 mm drop zone | delivered 2 3 | 187.9 | 3.6 |  | 0 |  | **PASS** |
| L-089 | maps and leaves the maze | level 2 field 706, basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 9 entries, shortest 9, walls touched 0, left the maze | 187.9 |  |  | 0 | 9 | **PASS** |
| M-090 | whole mission | level 2 field 706, basket | finish reached within the run time, nothing touched | finish after 188 s, touched 0 | 187.9 |  |  | 0 | 9 | **PASS** |
| F-091 | follows the line to the maze | level 2 field 707, basket | reaches the maze entrance without leaving the line for good | reached the maze | 161.8 |  |  | 0 |  | **PASS** |
| G-092 | finds the maze entrance branch | level 2 field 707, basket | turns into the right branch after the roadblock | found | 161.8 |  |  | 0 |  | **PASS** |
| H-093 | crosses 2 gaps | level 2 field 707, basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 161.8 |  |  | 0 |  | **PASS** |
| I-094 | stops at the roadblock and shows the LED | level 2 field 707, basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 172 mm before it (closest 93), LED 1.5 s, touched 0 | 161.8 | 171.8 |  | 0 |  | **PASS** |
| J-095 | lifts the basket | level 2 field 707, basket | hook goes through the handle and lifts it | delivered 1 2 | 161.8 |  |  | 0 |  | **PASS** |
| K-096 | delivers the basket | level 2 field 707, basket | basket fully inside the 200 x 200 mm drop zone | delivered 1 2 | 161.8 | 2.2 |  | 0 |  | **PASS** |
| L-097 | maps and leaves the maze | level 2 field 707, basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 7 entries, shortest 7, walls touched 0, left the maze | 161.8 |  |  | 0 | 7 | **PASS** |
| M-098 | whole mission | level 2 field 707, basket | finish reached within the run time, nothing touched | finish after 162 s, touched 0 | 161.8 |  |  | 0 | 7 | **PASS** |
| F-099 | follows the line to the maze | level 3 field 700, basket | reaches the maze entrance without leaving the line for good | reached the maze | 247.6 |  |  | 0 |  | **PASS** |
| G-100 | finds the maze entrance branch | level 3 field 700, basket | turns into the right branch after the roadblock | found | 247.6 |  |  | 0 |  | **PASS** |
| H-101 | crosses 2 gaps | level 3 field 700, basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 247.6 |  |  | 0 |  | **PASS** |
| I-102 | stops at the roadblock and shows the LED | level 3 field 700, basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 170 mm before it (closest 96), LED 1.5 s, touched 0 | 247.6 | 170.0 |  | 0 |  | **PASS** |
| J-103 | lifts the basket | level 3 field 700, basket | hook goes through the handle and lifts it | delivered 3 5 | 247.6 |  |  | 0 |  | **PASS** |
| K-104 | delivers the basket | level 3 field 700, basket | basket fully inside the 200 x 200 mm drop zone | delivered 3 5 | 247.6 | 5.8 |  | 0 |  | **PASS** |
| L-105 | maps and leaves the maze | level 3 field 700, basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 15 entries, shortest 15, walls touched 0, left the maze | 247.6 |  |  | 0 | 15 | **PASS** |
| M-106 | whole mission | level 3 field 700, basket | finish reached within the run time, nothing touched | finish after 248 s, touched 0 | 247.6 |  |  | 0 | 15 | **PASS** |
| F-107 | follows the line to the maze | level 3 field 701, basket | reaches the maze entrance without leaving the line for good | reached the maze | 228.9 |  |  | 0 |  | **PASS** |
| G-108 | finds the maze entrance branch | level 3 field 701, basket | turns into the right branch after the roadblock | found | 228.9 |  |  | 0 |  | **PASS** |
| H-109 | crosses 2 gaps | level 3 field 701, basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 228.9 |  |  | 0 |  | **PASS** |
| I-110 | stops at the roadblock and shows the LED | level 3 field 701, basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 161 mm before it (closest 107), LED 1.5 s, touched 0 | 228.9 | 160.7 |  | 0 |  | **PASS** |
| J-111 | lifts the basket | level 3 field 701, basket | hook goes through the handle and lifts it | delivered 3 4 | 228.9 |  |  | 0 |  | **PASS** |
| K-112 | delivers the basket | level 3 field 701, basket | basket fully inside the 200 x 200 mm drop zone | delivered 3 4 | 228.9 | 5.0 |  | 0 |  | **PASS** |
| L-113 | maps and leaves the maze | level 3 field 701, basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 13 entries, shortest 13, walls touched 0, left the maze | 228.9 |  |  | 0 | 13 | **PASS** |
| M-114 | whole mission | level 3 field 701, basket | finish reached within the run time, nothing touched | finish after 229 s, touched 0 | 228.9 |  |  | 0 | 13 | **PASS** |
| F-115 | follows the line to the maze | level 3 field 702, basket | reaches the maze entrance without leaving the line for good | reached the maze | 234.8 |  |  | 0 |  | **PASS** |
| G-116 | finds the maze entrance branch | level 3 field 702, basket | turns into the right branch after the roadblock | found | 234.8 |  |  | 0 |  | **PASS** |
| H-117 | crosses 2 gaps | level 3 field 702, basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 234.8 |  |  | 0 |  | **PASS** |
| I-118 | stops at the roadblock and shows the LED | level 3 field 702, basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 162 mm before it (closest 106), LED 1.5 s, touched 0 | 234.8 | 161.7 |  | 0 |  | **PASS** |
| J-119 | lifts the basket | level 3 field 702, basket | hook goes through the handle and lifts it | delivered 1 3 | 234.8 |  |  | 0 |  | **PASS** |
| K-120 | delivers the basket | level 3 field 702, basket | basket fully inside the 200 x 200 mm drop zone | delivered 1 3 | 234.8 | 3.2 |  | 0 |  | **PASS** |
| L-121 | maps and leaves the maze | level 3 field 702, basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 13 entries, shortest 13, walls touched 0, left the maze | 234.8 |  |  | 0 | 13 | **PASS** |
| M-122 | whole mission | level 3 field 702, basket | finish reached within the run time, nothing touched | finish after 235 s, touched 0 | 234.8 |  |  | 0 | 13 | **PASS** |
| F-123 | follows the line to the maze | level 3 field 703, basket | reaches the maze entrance without leaving the line for good | reached the maze | 238.4 |  |  | 0 |  | **PASS** |
| G-124 | finds the maze entrance branch | level 3 field 703, basket | turns into the right branch after the roadblock | found | 238.4 |  |  | 0 |  | **PASS** |
| H-125 | crosses 2 gaps | level 3 field 703, basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 238.4 |  |  | 0 |  | **PASS** |
| I-126 | stops at the roadblock and shows the LED | level 3 field 703, basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 167 mm before it (closest 98), LED 1.5 s, touched 0 | 238.4 | 167.3 |  | 0 |  | **PASS** |
| J-127 | lifts the basket | level 3 field 703, basket | hook goes through the handle and lifts it | delivered 2 3 | 238.4 |  |  | 0 |  | **PASS** |
| K-128 | delivers the basket | level 3 field 703, basket | basket fully inside the 200 x 200 mm drop zone | delivered 2 3 | 238.4 | 3.6 |  | 0 |  | **PASS** |
| L-129 | maps and leaves the maze | level 3 field 703, basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 11 entries, shortest 11, walls touched 0, left the maze | 238.4 |  |  | 0 | 11 | **PASS** |
| M-130 | whole mission | level 3 field 703, basket | finish reached within the run time, nothing touched | finish after 238 s, touched 0 | 238.4 |  |  | 0 | 11 | **PASS** |
| F-131 | follows the line to the maze | level 3 field 704, basket | reaches the maze entrance without leaving the line for good | reached the maze | 225.7 |  |  | 0 |  | **PASS** |
| G-132 | finds the maze entrance branch | level 3 field 704, basket | turns into the right branch after the roadblock | found | 225.7 |  |  | 0 |  | **PASS** |
| H-133 | crosses 2 gaps | level 3 field 704, basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 225.7 |  |  | 0 |  | **PASS** |
| I-134 | stops at the roadblock and shows the LED | level 3 field 704, basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 159 mm before it (closest 104), LED 1.5 s, touched 1 | 225.7 | 159.4 |  | 1 |  | **FAIL** |
| J-135 | lifts the basket | level 3 field 704, basket | hook goes through the handle and lifts it | delivered 2 3 | 225.7 |  |  | 0 |  | **PASS** |
| K-136 | delivers the basket | level 3 field 704, basket | basket fully inside the 200 x 200 mm drop zone | delivered 2 3 | 225.7 | 3.6 |  | 0 |  | **PASS** |
| L-137 | maps and leaves the maze | level 3 field 704, basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 13 entries, shortest 13, walls touched 2, left the maze | 225.7 |  |  | 2 | 13 | **FAIL** |
| M-138 | whole mission | level 3 field 704, basket | finish reached within the run time, nothing touched | finish after 226 s, touched 3 | 225.7 |  |  | 3 | 13 | **FAIL** |
| F-139 | follows the line to the maze | level 3 field 705, basket | reaches the maze entrance without leaving the line for good | reached the maze | 206.0 |  |  | 0 |  | **PASS** |
| G-140 | finds the maze entrance branch | level 3 field 705, basket | turns into the right branch after the roadblock | found | 206.0 |  |  | 0 |  | **PASS** |
| H-141 | crosses 2 gaps | level 3 field 705, basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 206.0 |  |  | 0 |  | **PASS** |
| I-142 | stops at the roadblock and shows the LED | level 3 field 705, basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 170 mm before it (closest 106), LED 1.5 s, touched 0 | 206.0 | 170.3 |  | 0 |  | **PASS** |
| J-143 | lifts the basket | level 3 field 705, basket | hook goes through the handle and lifts it | delivered 0 5 | 206.0 |  |  | 0 |  | **PASS** |
| K-144 | delivers the basket | level 3 field 705, basket | basket fully inside the 200 x 200 mm drop zone | delivered 0 5 | 206.0 | 5.0 |  | 0 |  | **PASS** |
| L-145 | maps and leaves the maze | level 3 field 705, basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 11 entries, shortest 11, walls touched 0, left the maze | 206.0 |  |  | 0 | 11 | **PASS** |
| M-146 | whole mission | level 3 field 705, basket | finish reached within the run time, nothing touched | finish after 206 s, touched 0 | 206.0 |  |  | 0 | 11 | **PASS** |
| F-147 | follows the line to the maze | level 3 field 706, basket | reaches the maze entrance without leaving the line for good | reached the maze | 237.3 |  |  | 0 |  | **PASS** |
| G-148 | finds the maze entrance branch | level 3 field 706, basket | turns into the right branch after the roadblock | found | 237.3 |  |  | 0 |  | **PASS** |
| H-149 | crosses 2 gaps | level 3 field 706, basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 237.3 |  |  | 0 |  | **PASS** |
| I-150 | stops at the roadblock and shows the LED | level 3 field 706, basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 155 mm before it (closest 102), LED 1.5 s, touched 0 | 237.3 | 155.4 |  | 0 |  | **PASS** |
| J-151 | lifts the basket | level 3 field 706, basket | hook goes through the handle and lifts it | delivered 1 7 | 237.3 |  |  | 0 |  | **PASS** |
| K-152 | delivers the basket | level 3 field 706, basket | basket fully inside the 200 x 200 mm drop zone | delivered 1 7 | 237.3 | 7.1 |  | 0 |  | **PASS** |
| L-153 | maps and leaves the maze | level 3 field 706, basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 13 entries, shortest 11, walls touched 0, left the maze | 237.3 |  |  | 0 | 13 | **PASS** |
| M-154 | whole mission | level 3 field 706, basket | finish reached within the run time, nothing touched | finish after 237 s, touched 0 | 237.3 |  |  | 0 | 13 | **PASS** |
| F-155 | follows the line to the maze | level 3 field 707, basket | reaches the maze entrance without leaving the line for good | reached the maze | 248.4 |  |  | 0 |  | **PASS** |
| G-156 | finds the maze entrance branch | level 3 field 707, basket | turns into the right branch after the roadblock | found | 248.4 |  |  | 0 |  | **PASS** |
| H-157 | crosses 2 gaps | level 3 field 707, basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 248.4 |  |  | 0 |  | **PASS** |
| I-158 | stops at the roadblock and shows the LED | level 3 field 707, basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 171 mm before it (closest 74), LED 1.5 s, touched 0 | 248.4 | 171.2 |  | 0 |  | **PASS** |
| J-159 | lifts the basket | level 3 field 707, basket | hook goes through the handle and lifts it | delivered 1 6 | 248.4 |  |  | 0 |  | **PASS** |
| K-160 | delivers the basket | level 3 field 707, basket | basket fully inside the 200 x 200 mm drop zone | delivered 1 6 | 248.4 | 6.1 |  | 0 |  | **PASS** |
| L-161 | maps and leaves the maze | level 3 field 707, basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 17 entries, shortest 17, walls touched 0, left the maze | 248.4 |  |  | 0 | 17 | **PASS** |
| M-162 | whole mission | level 3 field 707, basket | finish reached within the run time, nothing touched | finish after 248 s, touched 0 | 248.4 |  |  | 0 | 17 | **PASS** |
| F-163 | follows the line to the maze | level 4 field 700, basket | reaches the maze entrance without leaving the line for good | reached the maze | 309.7 |  |  | 2 |  | **PASS** |
| G-164 | finds the maze entrance branch | level 4 field 700, basket | turns into the right branch after the roadblock | found | 309.7 |  |  | 0 |  | **PASS** |
| H-165 | crosses 2 gaps | level 4 field 700, basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 309.7 |  |  | 0 |  | **PASS** |
| I-166 | stops at the roadblock and shows the LED | level 4 field 700, basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 171 mm before it (closest 100), LED 1.5 s, touched 0 | 309.7 | 170.8 |  | 0 |  | **PASS** |
| J-167 | lifts the basket | level 4 field 700, basket | hook goes through the handle and lifts it | delivered 1 3 | 309.7 |  |  | 0 |  | **PASS** |
| K-168 | delivers the basket | level 4 field 700, basket | basket fully inside the 200 x 200 mm drop zone | delivered 1 3 | 309.7 | 3.2 |  | 0 |  | **PASS** |
| L-169 | maps and leaves the maze | level 4 field 700, basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 13 entries, shortest 13, walls touched 0, left the maze | 309.7 |  |  | 0 | 13 | **PASS** |
| M-170 | whole mission | level 4 field 700, basket | finish reached within the run time, nothing touched | finish after 310 s, touched 2 | 309.7 |  |  | 2 | 13 | **FAIL** |
| F-171 | follows the line to the maze | level 4 field 701, basket | reaches the maze entrance without leaving the line for good | reached the maze | 309.9 |  |  | 0 |  | **PASS** |
| G-172 | finds the maze entrance branch | level 4 field 701, basket | turns into the right branch after the roadblock | found | 309.9 |  |  | 0 |  | **PASS** |
| H-173 | crosses 2 gaps | level 4 field 701, basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 309.9 |  |  | 0 |  | **PASS** |
| I-174 | stops at the roadblock and shows the LED | level 4 field 701, basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 159 mm before it (closest 87), LED 1.5 s, touched 0 | 309.9 | 159.3 |  | 0 |  | **PASS** |
| J-175 | lifts the basket | level 4 field 701, basket | hook goes through the handle and lifts it | delivered 1 1 | 309.9 |  |  | 0 |  | **PASS** |
| K-176 | delivers the basket | level 4 field 701, basket | basket fully inside the 200 x 200 mm drop zone | delivered 1 1 | 309.9 | 1.4 |  | 0 |  | **PASS** |
| L-177 | maps and leaves the maze | level 4 field 701, basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 15 entries, shortest 13, walls touched 0, left the maze | 309.9 |  |  | 0 | 15 | **PASS** |
| M-178 | whole mission | level 4 field 701, basket | finish reached within the run time, nothing touched | finish after 310 s, touched 0 | 309.9 |  |  | 0 | 15 | **PASS** |
| F-179 | follows the line to the maze | level 4 field 702, basket | reaches the maze entrance without leaving the line for good | reached the maze | 291.2 |  |  | 0 |  | **PASS** |
| G-180 | finds the maze entrance branch | level 4 field 702, basket | turns into the right branch after the roadblock | found | 291.2 |  |  | 0 |  | **PASS** |
| H-181 | crosses 2 gaps | level 4 field 702, basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 291.2 |  |  | 0 |  | **PASS** |
| I-182 | stops at the roadblock and shows the LED | level 4 field 702, basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 170 mm before it (closest 106), LED 1.5 s, touched 0 | 291.2 | 169.7 |  | 0 |  | **PASS** |
| J-183 | lifts the basket | level 4 field 702, basket | hook goes through the handle and lifts it | delivered 2 4 | 291.2 |  |  | 0 |  | **PASS** |
| K-184 | delivers the basket | level 4 field 702, basket | basket fully inside the 200 x 200 mm drop zone | delivered 2 4 | 291.2 | 4.5 |  | 0 |  | **PASS** |
| L-185 | maps and leaves the maze | level 4 field 702, basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 13 entries, shortest 11, walls touched 0, left the maze | 291.2 |  |  | 0 | 13 | **PASS** |
| M-186 | whole mission | level 4 field 702, basket | finish reached within the run time, nothing touched | finish after 291 s, touched 0 | 291.2 |  |  | 0 | 13 | **PASS** |
| F-187 | follows the line to the maze | level 4 field 703, basket | reaches the maze entrance without leaving the line for good | reached the maze | 269.3 |  |  | 0 |  | **PASS** |
| G-188 | finds the maze entrance branch | level 4 field 703, basket | turns into the right branch after the roadblock | found | 269.3 |  |  | 0 |  | **PASS** |
| H-189 | crosses 2 gaps | level 4 field 703, basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 269.3 |  |  | 0 |  | **PASS** |
| I-190 | stops at the roadblock and shows the LED | level 4 field 703, basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 161 mm before it (closest 103), LED 1.5 s, touched 0 | 269.3 | 160.6 |  | 0 |  | **PASS** |
| J-191 | lifts the basket | level 4 field 703, basket | hook goes through the handle and lifts it | delivered 0 3 | 269.3 |  |  | 0 |  | **PASS** |
| K-192 | delivers the basket | level 4 field 703, basket | basket fully inside the 200 x 200 mm drop zone | delivered 0 3 | 269.3 | 3.0 |  | 0 |  | **PASS** |
| L-193 | maps and leaves the maze | level 4 field 703, basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 13 entries, shortest 13, walls touched 0, left the maze | 269.3 |  |  | 0 | 13 | **PASS** |
| M-194 | whole mission | level 4 field 703, basket | finish reached within the run time, nothing touched | finish after 269 s, touched 0 | 269.3 |  |  | 0 | 13 | **PASS** |
| F-195 | follows the line to the maze | level 4 field 704, basket | reaches the maze entrance without leaving the line for good | reached the maze | 269.6 |  |  | 0 |  | **PASS** |
| G-196 | finds the maze entrance branch | level 4 field 704, basket | turns into the right branch after the roadblock | found | 269.6 |  |  | 0 |  | **PASS** |
| H-197 | crosses 2 gaps | level 4 field 704, basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 269.6 |  |  | 0 |  | **PASS** |
| I-198 | stops at the roadblock and shows the LED | level 4 field 704, basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 172 mm before it (closest 99), LED 1.5 s, touched 0 | 269.6 | 171.6 |  | 0 |  | **PASS** |
| J-199 | lifts the basket | level 4 field 704, basket | hook goes through the handle and lifts it | delivered 1 1 | 269.6 |  |  | 0 |  | **PASS** |
| K-200 | delivers the basket | level 4 field 704, basket | basket fully inside the 200 x 200 mm drop zone | delivered 1 1 | 269.6 | 1.4 |  | 0 |  | **PASS** |
| L-201 | maps and leaves the maze | level 4 field 704, basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 11 entries, shortest 11, walls touched 2, left the maze | 269.6 |  |  | 2 | 11 | **FAIL** |
| M-202 | whole mission | level 4 field 704, basket | finish reached within the run time, nothing touched | finish after 270 s, touched 2 | 269.6 |  |  | 2 | 11 | **FAIL** |
| F-203 | follows the line to the maze | level 4 field 705, basket | reaches the maze entrance without leaving the line for good | reached the maze | 328.2 |  |  | 0 |  | **PASS** |
| G-204 | finds the maze entrance branch | level 4 field 705, basket | turns into the right branch after the roadblock | found | 328.2 |  |  | 0 |  | **PASS** |
| H-205 | crosses 2 gaps | level 4 field 705, basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 328.2 |  |  | 0 |  | **PASS** |
| I-206 | stops at the roadblock and shows the LED | level 4 field 705, basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 167 mm before it (closest 105), LED 1.5 s, touched 0 | 328.2 | 166.8 |  | 0 |  | **PASS** |
| J-207 | lifts the basket | level 4 field 705, basket | hook goes through the handle and lifts it | delivered 2 -0 | 328.2 |  |  | 0 |  | **PASS** |
| K-208 | delivers the basket | level 4 field 705, basket | basket fully inside the 200 x 200 mm drop zone | delivered 2 -0 | 328.2 | 2.0 |  | 0 |  | **PASS** |
| L-209 | maps and leaves the maze | level 4 field 705, basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 13 entries, shortest 13, walls touched 4, left the maze | 328.2 |  |  | 4 | 13 | **FAIL** |
| M-210 | whole mission | level 4 field 705, basket | finish reached within the run time, nothing touched | finish after 328 s, touched 4 | 328.2 |  |  | 4 | 13 | **FAIL** |
| F-211 | follows the line to the maze | level 4 field 706, basket | reaches the maze entrance without leaving the line for good | reached the maze | 292.3 |  |  | 0 |  | **PASS** |
| G-212 | finds the maze entrance branch | level 4 field 706, basket | turns into the right branch after the roadblock | found | 292.3 |  |  | 0 |  | **PASS** |
| H-213 | crosses 2 gaps | level 4 field 706, basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 292.3 |  |  | 0 |  | **PASS** |
| I-214 | stops at the roadblock and shows the LED | level 4 field 706, basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 160 mm before it (closest 13), LED 1.5 s, touched 0 | 292.3 | 159.9 |  | 0 |  | **PASS** |
| J-215 | lifts the basket | level 4 field 706, basket | hook goes through the handle and lifts it | delivered 1 3 | 292.3 |  |  | 0 |  | **PASS** |
| K-216 | delivers the basket | level 4 field 706, basket | basket fully inside the 200 x 200 mm drop zone | delivered 1 3 | 292.3 | 3.2 |  | 0 |  | **PASS** |
| L-217 | maps and leaves the maze | level 4 field 706, basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 17 entries, shortest 11, walls touched 0, left the maze | 292.3 |  |  | 0 | 17 | **FAIL** |
| M-218 | whole mission | level 4 field 706, basket | finish reached within the run time, nothing touched | finish after 292 s, touched 0 | 292.3 |  |  | 0 | 17 | **PASS** |
| F-219 | follows the line to the maze | level 4 field 707, basket | reaches the maze entrance without leaving the line for good | reached the maze | 295.1 |  |  | 0 |  | **PASS** |
| G-220 | finds the maze entrance branch | level 4 field 707, basket | turns into the right branch after the roadblock | found | 295.1 |  |  | 0 |  | **PASS** |
| H-221 | crosses 2 gaps | level 4 field 707, basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 295.1 |  |  | 0 |  | **PASS** |
| I-222 | stops at the roadblock and shows the LED | level 4 field 707, basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 172 mm before it (closest 98), LED 1.5 s, touched 0 | 295.1 | 171.5 |  | 0 |  | **PASS** |
| J-223 | lifts the basket | level 4 field 707, basket | hook goes through the handle and lifts it | delivered 2 3 | 295.1 |  |  | 0 |  | **PASS** |
| K-224 | delivers the basket | level 4 field 707, basket | basket fully inside the 200 x 200 mm drop zone | delivered 2 3 | 295.1 | 3.6 |  | 0 |  | **PASS** |
| L-225 | maps and leaves the maze | level 4 field 707, basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 13 entries, shortest 13, walls touched 0, left the maze | 295.1 |  |  | 0 | 13 | **PASS** |
| M-226 | whole mission | level 4 field 707, basket | finish reached within the run time, nothing touched | finish after 295 s, touched 0 | 295.1 |  |  | 0 | 13 | **PASS** |
| F-227 | follows the line to the maze | level 2 field 800, no basket | reaches the maze entrance without leaving the line for good | reached the maze | 155.7 |  |  | 0 |  | **PASS** |
| G-228 | finds the maze entrance branch | level 2 field 800, no basket | turns into the right branch after the roadblock | found | 155.7 |  |  | 0 |  | **PASS** |
| H-229 | crosses 2 gaps | level 2 field 800, no basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 155.7 |  |  | 0 |  | **PASS** |
| I-230 | stops at the roadblock and shows the LED | level 2 field 800, no basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 170 mm before it (closest 80), LED 1.5 s, touched 0 | 155.7 | 169.7 |  | 0 |  | **PASS** |
| L-231 | maps and leaves the maze | level 2 field 800, no basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 5 entries, shortest 5, walls touched 0, left the maze | 155.7 |  |  | 0 | 5 | **PASS** |
| M-232 | whole mission | level 2 field 800, no basket | finish reached within the run time, nothing touched | finish after 156 s, touched 0 | 155.7 |  |  | 0 | 5 | **PASS** |
| F-233 | follows the line to the maze | level 2 field 801, no basket | reaches the maze entrance without leaving the line for good | reached the maze | 212.1 |  |  | 0 |  | **PASS** |
| G-234 | finds the maze entrance branch | level 2 field 801, no basket | turns into the right branch after the roadblock | found | 212.1 |  |  | 0 |  | **PASS** |
| H-235 | crosses 2 gaps | level 2 field 801, no basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 212.1 |  |  | 0 |  | **PASS** |
| I-236 | stops at the roadblock and shows the LED | level 2 field 801, no basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 169 mm before it (closest 24), LED 1.5 s, touched 0 | 212.1 | 169.5 |  | 0 |  | **PASS** |
| L-237 | maps and leaves the maze | level 2 field 801, no basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 9 entries, shortest 9, walls touched 0, left the maze | 212.1 |  |  | 0 | 9 | **PASS** |
| M-238 | whole mission | level 2 field 801, no basket | finish reached within the run time, nothing touched | finish after 212 s, touched 0 | 212.1 |  |  | 0 | 9 | **PASS** |
| F-239 | follows the line to the maze | level 3 field 800, no basket | reaches the maze entrance without leaving the line for good | reached the maze | 215.2 |  |  | 0 |  | **PASS** |
| G-240 | finds the maze entrance branch | level 3 field 800, no basket | turns into the right branch after the roadblock | found | 215.2 |  |  | 0 |  | **PASS** |
| H-241 | crosses 2 gaps | level 3 field 800, no basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 215.2 |  |  | 0 |  | **PASS** |
| I-242 | stops at the roadblock and shows the LED | level 3 field 800, no basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 160 mm before it (closest 102), LED 1.5 s, touched 0 | 215.2 | 160.3 |  | 0 |  | **PASS** |
| L-243 | maps and leaves the maze | level 3 field 800, no basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 15 entries, shortest 15, walls touched 1, left the maze | 215.2 |  |  | 1 | 15 | **FAIL** |
| M-244 | whole mission | level 3 field 800, no basket | finish reached within the run time, nothing touched | finish after 215 s, touched 1 | 215.2 |  |  | 1 | 15 | **FAIL** |
| F-245 | follows the line to the maze | level 3 field 801, no basket | reaches the maze entrance without leaving the line for good | reached the maze | 218.7 |  |  | 0 |  | **PASS** |
| G-246 | finds the maze entrance branch | level 3 field 801, no basket | turns into the right branch after the roadblock | found | 218.7 |  |  | 0 |  | **PASS** |
| H-247 | crosses 2 gaps | level 3 field 801, no basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 218.7 |  |  | 0 |  | **PASS** |
| I-248 | stops at the roadblock and shows the LED | level 3 field 801, no basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 160 mm before it (closest 105), LED 1.5 s, touched 0 | 218.7 | 160.0 |  | 0 |  | **PASS** |
| L-249 | maps and leaves the maze | level 3 field 801, no basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 15 entries, shortest 15, walls touched 2, left the maze | 218.7 |  |  | 2 | 15 | **FAIL** |
| M-250 | whole mission | level 3 field 801, no basket | finish reached within the run time, nothing touched | finish after 219 s, touched 2 | 218.7 |  |  | 2 | 15 | **FAIL** |
| F-251 | follows the line to the maze | level 4 field 800, no basket | reaches the maze entrance without leaving the line for good | reached the maze | 231.8 |  |  | 0 |  | **PASS** |
| G-252 | finds the maze entrance branch | level 4 field 800, no basket | turns into the right branch after the roadblock | found | 231.8 |  |  | 0 |  | **PASS** |
| H-253 | crosses 2 gaps | level 4 field 800, no basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 231.8 |  |  | 0 |  | **PASS** |
| I-254 | stops at the roadblock and shows the LED | level 4 field 800, no basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 169 mm before it (closest 95), LED 1.5 s, touched 0 | 231.8 | 169.1 |  | 0 |  | **PASS** |
| L-255 | maps and leaves the maze | level 4 field 800, no basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 13 entries, shortest 11, walls touched 2, left the maze | 231.8 |  |  | 2 | 13 | **FAIL** |
| M-256 | whole mission | level 4 field 800, no basket | finish reached within the run time, nothing touched | finish after 232 s, touched 2 | 231.8 |  |  | 2 | 13 | **FAIL** |
| F-257 | follows the line to the maze | level 4 field 801, no basket | reaches the maze entrance without leaving the line for good | reached the maze | 248.7 |  |  | 0 |  | **PASS** |
| G-258 | finds the maze entrance branch | level 4 field 801, no basket | turns into the right branch after the roadblock | found | 248.7 |  |  | 0 |  | **PASS** |
| H-259 | crosses 2 gaps | level 4 field 801, no basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 248.7 |  |  | 0 |  | **PASS** |
| I-260 | stops at the roadblock and shows the LED | level 4 field 801, no basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 159 mm before it (closest 107), LED 1.5 s, touched 0 | 248.7 | 159.0 |  | 0 |  | **PASS** |
| L-261 | maps and leaves the maze | level 4 field 801, no basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 13 entries, shortest 11, walls touched 1, left the maze | 248.7 |  |  | 1 | 13 | **FAIL** |
| M-262 | whole mission | level 4 field 801, no basket | finish reached within the run time, nothing touched | finish after 249 s, touched 1 | 248.7 |  |  | 1 | 13 | **FAIL** |
| F-263 | follows the line to the maze | level 2 field 900, hook 20 mm off, basket | reaches the maze entrance without leaving the line for good | reached the maze | 179.4 |  |  | 0 |  | **PASS** |
| G-264 | finds the maze entrance branch | level 2 field 900, hook 20 mm off, basket | turns into the right branch after the roadblock | found | 179.4 |  |  | 0 |  | **PASS** |
| H-265 | crosses 2 gaps | level 2 field 900, hook 20 mm off, basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 179.4 |  |  | 0 |  | **PASS** |
| I-266 | stops at the roadblock and shows the LED | level 2 field 900, hook 20 mm off, basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 169 mm before it (closest 98), LED 1.5 s, touched 0 | 179.4 | 169.3 |  | 0 |  | **PASS** |
| K-267 | delivers the basket | level 2 field 900, hook 20 mm off, basket | basket fully inside the 200 x 200 mm drop zone | missed by 339 -2110 | 179.4 |  |  | 0 |  | **FAIL** |
| L-268 | maps and leaves the maze | level 2 field 900, hook 20 mm off, basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 7 entries, shortest 7, walls touched 0, left the maze | 179.4 |  |  | 0 | 7 | **PASS** |
| M-269 | whole mission | level 2 field 900, hook 20 mm off, basket | finish reached within the run time, nothing touched | finish after 179 s, touched 0 | 179.4 |  |  | 0 | 7 | **PASS** |
| J-270 | fault: hook 20 mm off | level 2 field 900, hook 20 mm off, basket | handle missed; the robot goes on and still finishes | missed by 339 -2110; mission finish | 179.4 |  |  | 0 |  | **PASS** |
| F-271 | follows the line to the maze | level 2 field 901, left wheel skids 40 %, basket | reaches the maze entrance without leaving the line for good | reached the maze | 192.4 |  |  | 0 |  | **PASS** |
| G-272 | finds the maze entrance branch | level 2 field 901, left wheel skids 40 %, basket | turns into the right branch after the roadblock | found | 192.4 |  |  | 0 |  | **PASS** |
| H-273 | crosses 2 gaps | level 2 field 901, left wheel skids 40 %, basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 192.4 |  |  | 0 |  | **PASS** |
| I-274 | stops at the roadblock and shows the LED | level 2 field 901, left wheel skids 40 %, basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 170 mm before it (closest 103), LED 1.5 s, touched 0 | 192.4 | 169.7 |  | 0 |  | **PASS** |
| J-275 | lifts the basket | level 2 field 901, left wheel skids 40 %, basket | hook goes through the handle and lifts it | delivered 2 4 | 192.4 |  |  | 0 |  | **PASS** |
| K-276 | delivers the basket | level 2 field 901, left wheel skids 40 %, basket | basket fully inside the 200 x 200 mm drop zone | delivered 2 4 | 192.4 | 4.5 |  | 0 |  | **PASS** |
| L-277 | maps and leaves the maze | level 2 field 901, left wheel skids 40 %, basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 7 entries, shortest 7, walls touched 0, left the maze | 192.4 |  |  | 0 | 7 | **PASS** |
| M-278 | whole mission | level 2 field 901, left wheel skids 40 %, basket | finish reached within the run time, nothing touched | finish after 192 s, touched 0 | 192.4 |  |  | 0 | 7 | **PASS** |
| M-279 | fault: left wheel skids 40 % | level 2 field 901, left wheel skids 40 %, basket | still finishes | finish after 192 s, touched 0 | 192.4 |  |  | 0 |  | **PASS** |
| F-280 | follows the line to the maze | level 3 field 902, gyro reads 3 % too much, basket | reaches the maze entrance without leaving the line for good | reached the maze | 245.6 |  |  | 1 |  | **PASS** |
| G-281 | finds the maze entrance branch | level 3 field 902, gyro reads 3 % too much, basket | turns into the right branch after the roadblock | found | 245.6 |  |  | 0 |  | **PASS** |
| H-282 | crosses 2 gaps | level 3 field 902, gyro reads 3 % too much, basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 245.6 |  |  | 0 |  | **PASS** |
| I-283 | stops at the roadblock and shows the LED | level 3 field 902, gyro reads 3 % too much, basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 161 mm before it (closest 108), LED 1.5 s, touched 0 | 245.6 | 161.3 |  | 0 |  | **PASS** |
| J-284 | lifts the basket | level 3 field 902, gyro reads 3 % too much, basket | hook goes through the handle and lifts it | delivered 2 -2 | 245.6 |  |  | 0 |  | **PASS** |
| K-285 | delivers the basket | level 3 field 902, gyro reads 3 % too much, basket | basket fully inside the 200 x 200 mm drop zone | delivered 2 -2 | 245.6 | 2.8 |  | 0 |  | **PASS** |
| L-286 | maps and leaves the maze | level 3 field 902, gyro reads 3 % too much, basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 17 entries, shortest 17, walls touched 0, left the maze | 245.6 |  |  | 0 | 17 | **PASS** |
| M-287 | whole mission | level 3 field 902, gyro reads 3 % too much, basket | finish reached within the run time, nothing touched | finish after 246 s, touched 1 | 245.6 |  |  | 1 | 17 | **FAIL** |
| M-288 | fault: gyro reads 3 % too much | level 3 field 902, gyro reads 3 % too much, basket | still finishes | finish after 246 s, touched 1 | 245.6 |  |  | 1 |  | **PASS** |
| F-289 | follows the line to the maze | level 4 field 903, line sensors 8 mm further ahead, basket | reaches the maze entrance without leaving the line for good | reached the maze | 304.4 |  |  | 0 |  | **PASS** |
| G-290 | finds the maze entrance branch | level 4 field 903, line sensors 8 mm further ahead, basket | turns into the right branch after the roadblock | found | 304.4 |  |  | 0 |  | **PASS** |
| H-291 | crosses 2 gaps | level 4 field 903, line sensors 8 mm further ahead, basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 304.4 |  |  | 0 |  | **PASS** |
| I-292 | stops at the roadblock and shows the LED | level 4 field 903, line sensors 8 mm further ahead, basket | stops 100 to 300 mm before it, LED on at least 1 s, does not touch it | stopped 168 mm before it (closest 97), LED 1.5 s, touched 0 | 304.4 | 167.7 |  | 0 |  | **PASS** |
| J-293 | lifts the basket | level 4 field 903, line sensors 8 mm further ahead, basket | hook goes through the handle and lifts it | missed by -300 -1752 | 304.4 |  |  | 0 |  | **FAIL** |
| K-294 | delivers the basket | level 4 field 903, line sensors 8 mm further ahead, basket | basket fully inside the 200 x 200 mm drop zone | missed by -300 -1752 | 304.4 |  |  | 0 |  | **FAIL** |
| L-295 | maps and leaves the maze | level 4 field 903, line sensors 8 mm further ahead, basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 11 entries, shortest 11, walls touched 0, left the maze | 304.4 |  |  | 0 | 11 | **PASS** |
| M-296 | whole mission | level 4 field 903, line sensors 8 mm further ahead, basket | finish reached within the run time, nothing touched | finish after 304 s, touched 0 | 304.4 |  |  | 0 | 11 | **PASS** |
| M-297 | fault: line sensors 8 mm further ahead | level 4 field 903, line sensors 8 mm further ahead, basket | still finishes | finish after 304 s, touched 0 | 304.4 |  |  | 0 |  | **PASS** |
| F-298 | follows the line to the maze | level 2 field 904, sonar 15 mm further back, basket | reaches the maze entrance without leaving the line for good | reached the maze | 167.0 |  |  | 0 |  | **PASS** |
| G-299 | finds the maze entrance branch | level 2 field 904, sonar 15 mm further back, basket | turns into the right branch after the roadblock | found | 167.0 |  |  | 0 |  | **PASS** |
| H-300 | crosses 2 gaps | level 2 field 904, sonar 15 mm further back, basket | back on the line after each of the 2 gaps, obstacle not touched | 2 times back on the line, obstacle touched 0 times | 167.0 |  |  | 0 |  | **PASS** |
| J-301 | lifts the basket | level 2 field 904, sonar 15 mm further back, basket | hook goes through the handle and lifts it | delivered 2 4 | 167.0 |  |  | 0 |  | **PASS** |
| K-302 | delivers the basket | level 2 field 904, sonar 15 mm further back, basket | basket fully inside the 200 x 200 mm drop zone | delivered 2 4 | 167.0 | 4.5 |  | 0 |  | **PASS** |
| L-303 | maps and leaves the maze | level 2 field 904, sonar 15 mm further back, basket | leaves through the exit, at most 2 cell entries more than the shortest way, no wall touched | 7 entries, shortest 7, walls touched 1, left the maze | 167.0 |  |  | 1 | 7 | **FAIL** |
| M-304 | whole mission | level 2 field 904, sonar 15 mm further back, basket | finish reached within the run time, nothing touched | finish after 167 s, touched 1 | 167.0 |  |  | 1 | 7 | **FAIL** |
| I-305 | fault: sonar 15 mm further back | level 2 field 904, sonar 15 mm further back, basket | stops 100 to 300 mm before the roadblock | stopped 158 mm before the roadblock | 167.0 | 158.3 |  | 1 |  | **PASS** |

Sensor faults switched on in every fast-simulation run: ultrasonic noise, lost and false echoes; line sensor noise; gyro drift and scale error; left wheel skid 25 %
