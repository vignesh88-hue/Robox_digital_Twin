# Simulated results

21 December 2026 23:26. Gazebo simulation, not the real robot. 2 of 6 runs passed.

A run passes when the robot reaches the end, says so itself, and touches no wall and pushes no obstacle.
Part A = start to roadblock, part B = maze exit to finish. M = through the maze only, W = whole field with the maze, without the basket. `.svg` = map with the robot's way in red, `.txt` = what the program printed.

| Program | Level | Passed | Touched a wall | Pushed an obstacle |
|---|---|---|---|---|
| full | 2 | 2 of 3 | 1 | 0 |
| full | 3 | 0 of 3 | 3 | 0 |

| Run | Result | Ended with | Cells | Gaps | Seconds | Notes |
|---|---|---|---|---|---|---|
| [full_level2_field605_M](full_level2_field605_M.svg) | **failed** | gave up | 5/6 | 0/0 | 282.8 | touched a wall, maze 7 cells, shortest way 7, GYRO_SCALE=0.967 |
| [full_level2_field606_M](full_level2_field606_M.svg) | passed | through | 6/6 | 0/0 | 101.2 | maze 7 cells, shortest way 7, GYRO_SCALE=0.967 |
| [full_level2_field607_M](full_level2_field607_M.svg) | passed | through | 6/6 | 0/0 | 121.8 | maze 9 cells, shortest way 9, GYRO_SCALE=0.967 |
| [full_level3_field605_M](full_level3_field605_M.svg) | **failed** | through | 6/6 | 0/0 | 138.5 | touched a wall, maze 15 cells, shortest way 15, GYRO_SCALE=0.967 |
| [full_level3_field606_M](full_level3_field606_M.svg) | **failed** | through | 6/6 | 0/0 | 196.5 | touched a wall, maze 13 cells, shortest way 13, GYRO_SCALE=0.967 |
| [full_level3_field607_M](full_level3_field607_M.svg) | **failed** | through | 6/6 | 0/0 | 134.4 | touched a wall, maze 13 cells, shortest way 13, GYRO_SCALE=0.967 |
