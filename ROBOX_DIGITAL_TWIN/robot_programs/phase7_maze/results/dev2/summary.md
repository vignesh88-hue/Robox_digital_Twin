# Simulated results

21 December 2026 18:36. Gazebo simulation, not the real robot. 0 of 6 runs passed.

A run passes when the robot reaches the end, says so itself, and touches no wall and pushes no obstacle.
Part A = start to roadblock, part B = maze exit to finish. M = through the maze only, W = whole field with the maze, without the basket. `.svg` = map with the robot's way in red, `.txt` = what the program printed.

| Program | Level | Passed | Touched a wall | Pushed an obstacle |
|---|---|---|---|---|
| maze | 2 | 0 of 2 | 1 | 0 |
| maze | 3 | 0 of 2 | 2 | 0 |
| maze | 4 | 0 of 2 | 1 | 0 |

| Run | Result | Ended with | Cells | Gaps | Seconds | Notes |
|---|---|---|---|---|---|---|
| [maze_level2_field21_M](maze_level2_field21_M.svg) | **failed** | gave up | 5/6 | 0/0 | 90.7 | touched a wall, maze 7 cells, shortest way 7 |
| [maze_level2_field22_M](maze_level2_field22_M.svg) | **failed** | lost | 2/6 | 0/0 | 23.5 | maze 0 cells, shortest way 9 |
| [maze_level3_field21_M](maze_level3_field21_M.svg) | **failed** | gave up | 3/6 | 0/0 | 142.4 | touched a wall, maze 11 cells, shortest way 17 |
| [maze_level3_field22_M](maze_level3_field22_M.svg) | **failed** | through | 6/6 | 0/0 | 150.2 | touched a wall, maze 17 cells, shortest way 17 |
| [maze_level4_field21_M](maze_level4_field21_M.svg) | **failed** | through | 6/6 | 0/0 | 120.0 | touched a wall, maze 13 cells, shortest way 13 |
| [maze_level4_field22_M](maze_level4_field22_M.svg) | **failed** | lost | 2/6 | 0/0 | 24.0 | maze 0 cells, shortest way 11 |
