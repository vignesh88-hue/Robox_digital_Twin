# Simulated results

21 December 2026 17:12. Gazebo simulation, not the real robot. 23 of 24 runs passed.

A run passes when the robot reaches the end, says so itself, and touches no wall and pushes no obstacle.
Part A = start to roadblock, part B = maze exit to finish. Solving the maze is a later phase. `.svg` = map with the robot's way in red, `.txt` = what the program printed.

| Program | Level | Passed | Touched a wall | Pushed an obstacle |
|---|---|---|---|---|
| robot | 2 | 8 of 8 | 0 | 0 |
| robot | 3 | 8 of 8 | 0 | 0 |
| robot | 4 | 7 of 8 | 1 | 0 |

| Run | Result | Ended with | Cells | Gaps | Seconds | Notes |
|---|---|---|---|---|---|---|
| [robot_level2_field11_A](robot_level2_field11_A.svg) | passed | blocked | 5/5 | 0/0 | 42.3 | 146 mm from the roadblock |
| [robot_level2_field11_B](robot_level2_field11_B.svg) | passed | finish | 19/19 | 2/2 | 112.3 |  |
| [robot_level2_field12_A](robot_level2_field12_A.svg) | passed | blocked | 6/6 | 1/1 | 58.4 | 148 mm from the roadblock |
| [robot_level2_field12_B](robot_level2_field12_B.svg) | passed | finish | 11/11 | 1/1 | 87.5 |  |
| [robot_level2_field13_A](robot_level2_field13_A.svg) | passed | blocked | 8/8 | 1/1 | 60.7 | 147 mm from the roadblock |
| [robot_level2_field13_B](robot_level2_field13_B.svg) | passed | finish | 9/9 | 1/1 | 66.5 |  |
| [robot_level2_field14_A](robot_level2_field14_A.svg) | passed | blocked | 6/6 | 0/0 | 44.4 | 143 mm from the roadblock |
| [robot_level2_field14_B](robot_level2_field14_B.svg) | passed | finish | 19/19 | 2/2 | 112.4 |  |
| [robot_level3_field11_A](robot_level3_field11_A.svg) | passed | blocked | 20/20 | 2/2 | 149.5 | 145 mm from the roadblock |
| [robot_level3_field11_B](robot_level3_field11_B.svg) | passed | finish | 8/8 | 0/0 | 55.1 |  |
| [robot_level3_field12_A](robot_level3_field12_A.svg) | passed | blocked | 5/5 | 0/0 | 51.5 | 146 mm from the roadblock |
| [robot_level3_field12_B](robot_level3_field12_B.svg) | passed | finish | 16/16 | 2/2 | 104.9 |  |
| [robot_level3_field13_A](robot_level3_field13_A.svg) | passed | blocked | 8/8 | 0/0 | 62.3 | 148 mm from the roadblock |
| [robot_level3_field13_B](robot_level3_field13_B.svg) | passed | finish | 20/20 | 2/2 | 127.7 |  |
| [robot_level3_field14_A](robot_level3_field14_A.svg) | passed | blocked | 7/7 | 0/0 | 49.1 | 146 mm from the roadblock |
| [robot_level3_field14_B](robot_level3_field14_B.svg) | passed | finish | 15/15 | 2/2 | 108.4 |  |
| [robot_level4_field11_A](robot_level4_field11_A.svg) | passed | blocked | 15/15 | 1/1 | 126.8 | 148 mm from the roadblock |
| [robot_level4_field11_B](robot_level4_field11_B.svg) | passed | finish | 11/11 | 1/1 | 87.5 |  |
| [robot_level4_field12_A](robot_level4_field12_A.svg) | passed | blocked | 9/9 | 0/0 | 72.9 | 142 mm from the roadblock |
| [robot_level4_field12_B](robot_level4_field12_B.svg) | passed | finish | 21/21 | 2/2 | 137.9 |  |
| [robot_level4_field13_A](robot_level4_field13_A.svg) | passed | blocked | 8/8 | 0/0 | 75.3 | 145 mm from the roadblock |
| [robot_level4_field13_B](robot_level4_field13_B.svg) | passed | finish | 19/19 | 2/2 | 144.9 |  |
| [robot_level4_field14_A](robot_level4_field14_A.svg) | **failed** | gave up | 9/15 | 1/1 | 146.4 | touched a wall |
| [robot_level4_field14_B](robot_level4_field14_B.svg) | passed | finish | 14/14 | 1/1 | 105.1 |  |
