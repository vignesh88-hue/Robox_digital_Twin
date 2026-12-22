# Simulated results

21 December 2026 17:46. Gazebo simulation, not the real robot. 4 of 4 runs passed.

A run passes when the robot reaches the end, says so itself, and touches no wall and pushes no obstacle.
Part A = start to roadblock, part B = maze exit to finish. Solving the maze is a later phase. `.svg` = map with the robot's way in red, `.txt` = what the program printed.

| Program | Level | Passed | Touched a wall | Pushed an obstacle |
|---|---|---|---|---|
| robot | 1 | 4 of 4 | 0 | 0 |

| Run | Result | Ended with | Cells | Gaps | Seconds | Notes |
|---|---|---|---|---|---|---|
| [robot_level1_line21](robot_level1_line21.svg) | passed | finish | 8/8 | 0/0 | 28.8 |  |
| [robot_level1_corner21](robot_level1_corner21.svg) | passed | finish | 19/19 | 0/0 | 102.1 |  |
| [robot_level1_junction21](robot_level1_junction21.svg) | passed | finish | 8/8 | 0/0 | 28.8 |  |
| [robot_level1_gap21](robot_level1_gap21.svg) | passed | finish | 8/8 | 1/1 | 47.4 |  |
