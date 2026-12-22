# Simulated results

21 December 2026 18:01. Gazebo simulation, not the real robot. 9 of 10 runs passed.

A run passes when the robot reaches the end, says so itself, and touches no wall and pushes no obstacle.
Part A = start to roadblock, part B = maze exit to finish. Solving the maze is a later phase. `.svg` = map with the robot's way in red, `.txt` = what the program printed.

| Program | Level | Passed | Touched a wall | Pushed an obstacle |
|---|---|---|---|---|
| robot | 4 | 9 of 10 | 0 | 0 |

| Run | Result | Ended with | Cells | Gaps | Seconds | Notes |
|---|---|---|---|---|---|---|
| [robot_level4_field1_A](robot_level4_field1_A.svg) | **failed** | NOT RUN | - | - | 0 |  |
| [robot_level4_field1_B](robot_level4_field1_B.svg) | passed | finish | 23/23 | 2/2 | 160.6 |  |
| [robot_level4_field2_A](robot_level4_field2_A.svg) | passed | blocked | 8/8 | 0/0 | 63.8 | 147 mm from the roadblock |
| [robot_level4_field2_B](robot_level4_field2_B.svg) | passed | finish | 20/20 | 2/2 | 151.9 |  |
| [robot_level4_field3_A](robot_level4_field3_A.svg) | passed | blocked | 11/11 | 1/1 | 110.2 | 141 mm from the roadblock |
| [robot_level4_field3_B](robot_level4_field3_B.svg) | passed | finish | 15/15 | 1/1 | 129.6 |  |
| [robot_level4_field4_A](robot_level4_field4_A.svg) | passed | blocked | 24/24 | 2/2 | 193.2 | 144 mm from the roadblock |
| [robot_level4_field4_B](robot_level4_field4_B.svg) | passed | finish | 7/7 | 0/0 | 59.7 |  |
| [robot_level4_field5_A](robot_level4_field5_A.svg) | passed | blocked | 11/11 | 0/0 | 97.1 | 145 mm from the roadblock |
| [robot_level4_field5_B](robot_level4_field5_B.svg) | passed | finish | 21/21 | 2/2 | 174.4 |  |
