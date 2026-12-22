# Simulated results

21 December 2026 18:05. Gazebo simulation, not the real robot. 2 of 2 runs passed.

A run passes when the robot reaches the end, says so itself, and touches no wall and pushes no obstacle.
Part A = start to roadblock, part B = maze exit to finish. Solving the maze is a later phase. `.svg` = map with the robot's way in red, `.txt` = what the program printed.

| Program | Level | Passed | Touched a wall | Pushed an obstacle |
|---|---|---|---|---|
| robot | 4 | 2 of 2 | 0 | 0 |

| Run | Result | Ended with | Cells | Gaps | Seconds | Notes |
|---|---|---|---|---|---|---|
| [robot_level4_field1_A](robot_level4_field1_A.svg) | passed | blocked | 9/9 | 0/0 | 80.7 | 143 mm from the roadblock |
| [robot_level4_field1_B](robot_level4_field1_B.svg) | passed | finish | 23/23 | 2/2 | 160.6 |  |
