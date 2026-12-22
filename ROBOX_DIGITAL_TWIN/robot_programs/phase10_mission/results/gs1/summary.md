# Simulated results

21 December 2026 23:21. Gazebo simulation, not the real robot. 3 of 6 runs passed.

A run passes when the robot reaches the end, says so itself, and touches no wall and pushes no obstacle.
Part A = start to roadblock, part B = maze exit to finish. M = through the maze only, W = whole field with the maze, without the basket. `.svg` = map with the robot's way in red, `.txt` = what the program printed.

| Program | Level | Passed | Touched a wall | Pushed an obstacle |
|---|---|---|---|---|
| full | 3 | 2 of 3 | 1 | 0 |
| full | 4 | 1 of 3 | 1 | 0 |

| Run | Result | Ended with | Cells | Gaps | Seconds | Notes |
|---|---|---|---|---|---|---|
| [full_level3_field602_M](full_level3_field602_M.svg) | **failed** | through | 6/6 | 0/0 | 151.2 | touched a wall, maze 15 cells, shortest way 15, GYRO_SCALE=0.967 |
| [full_level3_field603_M](full_level3_field603_M.svg) | passed | through | 6/6 | 0/0 | 116.7 | maze 13 cells, shortest way 13, GYRO_SCALE=0.967 |
| [full_level3_field604_M](full_level3_field604_M.svg) | passed | through | 6/6 | 0/0 | 154.8 | maze 17 cells, shortest way 17, GYRO_SCALE=0.967 |
| [full_level4_field602_M](full_level4_field602_M.svg) | **failed** | through | 6/6 | 0/0 | 135.3 | touched a wall, maze 13 cells, shortest way 13, GYRO_SCALE=0.967 |
| [full_level4_field603_M](full_level4_field603_M.svg) | passed | through | 6/6 | 0/0 | 149.6 | maze 17 cells, shortest way 15, GYRO_SCALE=0.967 |
| [full_level4_field604_M](full_level4_field604_M.svg) | **failed** | lost | 3/6 | 0/0 | 36.3 | maze 0 cells, shortest way 17, GYRO_SCALE=0.967 |
