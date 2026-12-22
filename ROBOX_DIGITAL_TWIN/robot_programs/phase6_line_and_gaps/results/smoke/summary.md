# Simulated results

21 December 2026 17:03. Gazebo simulation, not the real robot. 4 of 4 runs passed.

A run passes when the robot reaches the end, says so itself, and touches no wall and pushes no obstacle.
Part A = start to roadblock, part B = maze exit to finish. Solving the maze is a later phase. `.svg` = map with the robot's way in red, `.txt` = what the program printed.

| Program | Level | Passed | Touched a wall | Pushed an obstacle |
|---|---|---|---|---|
| robot | 1 | 4 of 4 | 0 | 0 |

| Run | Result | Ended with | Cells | Gaps | Seconds | Notes |
|---|---|---|---|---|---|---|
| [robot_level1_line11](robot_level1_line11.svg) | passed | finish | 8/8 | 0/0 | 28.3 |  |
| [robot_level1_corner11](robot_level1_corner11.svg) | passed | finish | 19/19 | 0/0 | 96.6 |  |
| [robot_level1_junction11](robot_level1_junction11.svg) | passed | finish | 8/8 | 0/0 | 28.2 |  |
| [robot_level1_gap11](robot_level1_gap11.svg) | passed | finish | 8/8 | 1/1 | 45.1 |  |
