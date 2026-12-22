# Simulated results

21 December 2026 20:57. Gazebo simulation, not the real robot. 0 of 2 runs passed.

A run passes when the robot reaches the end, says so itself, and touches no wall and pushes no obstacle.
Part A = start to roadblock, part B = maze exit to finish. M = through the maze only, W = whole field with the maze, without the basket. `.svg` = map with the robot's way in red, `.txt` = what the program printed.

| Program | Level | Passed | Touched a wall | Pushed an obstacle |
|---|---|---|---|---|
| full | 2 | 0 of 1 | 0 | 0 |
| full | 4 | 0 of 1 | 1 | 0 |

| Run | Result | Ended with | Cells | Gaps | Seconds | Notes |
|---|---|---|---|---|---|---|
| [full_level2_field602_W](full_level2_field602_W.svg) | **failed** | finish | 19/19 | 2/2 | 255.9 | maze 9 cells, shortest way 9, basket delivered partly (1, 78 mm from the middle), FELL OVER, BASKET=1 GYRO_SCALE=0.9654 |
| [full_level4_field602_W](full_level4_field602_W.svg) | **failed** | lost | 9/30 | 2/2 | 313.7 | touched a wall, maze 0 cells, shortest way 13, basket not touched, BASKET=1 GYRO_SCALE=0.9654 |
