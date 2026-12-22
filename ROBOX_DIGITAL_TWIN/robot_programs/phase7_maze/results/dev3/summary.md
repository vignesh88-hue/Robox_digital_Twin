# Simulated results

21 December 2026 18:50. Gazebo simulation, not the real robot. 0 of 6 runs passed.

A run passes when the robot reaches the end, says so itself, and touches no wall and pushes no obstacle.
Part A = start to roadblock, part B = maze exit to finish. M = through the maze only, W = whole field with the maze, without the basket. `.svg` = map with the robot's way in red, `.txt` = what the program printed.

| Program | Level | Passed | Touched a wall | Pushed an obstacle |
|---|---|---|---|---|
| maze | 2 | 0 of 2 | 2 | 0 |
| maze | 3 | 0 of 2 | 1 | 0 |
| maze | 4 | 0 of 2 | 1 | 0 |

| Run | Result | Ended with | Cells | Gaps | Seconds | Notes |
|---|---|---|---|---|---|---|
| [maze_level2_field21_M](maze_level2_field21_M.svg) | **failed** | through | 6/6 | 0/0 | 72.2 | touched a wall, maze 7 cells, shortest way 7 |
| [maze_level2_field22_M](maze_level2_field22_M.svg) | **failed** | through | 6/6 | 0/0 | 88.8 | touched a wall, maze 9 cells, shortest way 9 |
| [maze_level3_field21_M](maze_level3_field21_M.svg) | **failed** | gave up | 3/6 | 0/0 | 235.6 | touched a wall, maze 16 cells, shortest way 17 |
| [maze_level3_field22_M](maze_level3_field22_M.svg) | **failed** | lost | 2/6 | 0/0 | 27.6 | maze 0 cells, shortest way 17 |
| [maze_level4_field21_M](maze_level4_field21_M.svg) | **failed** | through | 6/6 | 0/0 | 124.4 | touched a wall, maze 13 cells, shortest way 13 |
| [maze_level4_field22_M](maze_level4_field22_M.svg) | **failed** | lost | 2/6 | 0/0 | 37.6 | maze 0 cells, shortest way 11 |
