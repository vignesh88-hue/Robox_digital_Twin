# Simulated results

21 December 2026 17:38. Gazebo simulation, not the real robot. 24 of 24 runs passed.

A run passes when the robot reaches the end, says so itself, and touches no wall and pushes no obstacle.
Part A = start to roadblock, part B = maze exit to finish. Solving the maze is a later phase. `.svg` = map with the robot's way in red, `.txt` = what the program printed.

| Program | Level | Passed | Touched a wall | Pushed an obstacle |
|---|---|---|---|---|
| robot | 2 | 8 of 8 | 0 | 0 |
| robot | 3 | 8 of 8 | 0 | 0 |
| robot | 4 | 8 of 8 | 0 | 0 |

| Run | Result | Ended with | Cells | Gaps | Seconds | Notes |
|---|---|---|---|---|---|---|
| [robot_level2_field21_A](robot_level2_field21_A.svg) | passed | blocked | 7/7 | 1/1 | 63.7 | 145 mm from the roadblock |
| [robot_level2_field21_B](robot_level2_field21_B.svg) | passed | finish | 9/9 | 1/1 | 70.5 |  |
| [robot_level2_field22_A](robot_level2_field22_A.svg) | passed | blocked | 6/6 | 1/1 | 59.4 | 146 mm from the roadblock |
| [robot_level2_field22_B](robot_level2_field22_B.svg) | passed | finish | 10/10 | 1/1 | 75.0 |  |
| [robot_level2_field23_A](robot_level2_field23_A.svg) | passed | blocked | 6/6 | 0/0 | 46.6 | 146 mm from the roadblock |
| [robot_level2_field23_B](robot_level2_field23_B.svg) | passed | finish | 14/14 | 2/2 | 105.6 |  |
| [robot_level2_field24_A](robot_level2_field24_A.svg) | passed | blocked | 5/5 | 0/0 | 41.9 | 146 mm from the roadblock |
| [robot_level2_field24_B](robot_level2_field24_B.svg) | passed | finish | 15/15 | 2/2 | 114.6 |  |
| [robot_level3_field21_A](robot_level3_field21_A.svg) | passed | blocked | 5/5 | 0/0 | 46.5 | 144 mm from the roadblock |
| [robot_level3_field21_B](robot_level3_field21_B.svg) | passed | finish | 23/23 | 2/2 | 156.3 |  |
| [robot_level3_field22_A](robot_level3_field22_A.svg) | passed | blocked | 15/15 | 2/2 | 118.0 | 146 mm from the roadblock |
| [robot_level3_field22_B](robot_level3_field22_B.svg) | passed | finish | 8/8 | 0/0 | 49.1 |  |
| [robot_level3_field23_A](robot_level3_field23_A.svg) | passed | blocked | 8/8 | 1/1 | 71.6 | 146 mm from the roadblock |
| [robot_level3_field23_B](robot_level3_field23_B.svg) | passed | finish | 10/10 | 1/1 | 84.1 |  |
| [robot_level3_field24_A](robot_level3_field24_A.svg) | passed | blocked | 11/11 | 1/1 | 92.6 | 148 mm from the roadblock |
| [robot_level3_field24_B](robot_level3_field24_B.svg) | passed | finish | 8/8 | 1/1 | 62.3 |  |
| [robot_level4_field21_A](robot_level4_field21_A.svg) | passed | blocked | 22/22 | 2/2 | 176.3 | 145 mm from the roadblock |
| [robot_level4_field21_B](robot_level4_field21_B.svg) | passed | finish | 8/8 | 0/0 | 68.4 |  |
| [robot_level4_field22_A](robot_level4_field22_A.svg) | passed | blocked | 6/6 | 0/0 | 55.7 | 144 mm from the roadblock |
| [robot_level4_field22_B](robot_level4_field22_B.svg) | passed | finish | 23/23 | 2/2 | 176.7 |  |
| [robot_level4_field23_A](robot_level4_field23_A.svg) | passed | blocked | 11/11 | 0/0 | 97.1 | 138 mm from the roadblock |
| [robot_level4_field23_B](robot_level4_field23_B.svg) | passed | finish | 16/16 | 2/2 | 144.1 |  |
| [robot_level4_field24_A](robot_level4_field24_A.svg) | passed | blocked | 16/16 | 2/2 | 147.4 | 145 mm from the roadblock |
| [robot_level4_field24_B](robot_level4_field24_B.svg) | passed | finish | 8/8 | 0/0 | 67.9 |  |
