# Simulated results

21 December 2026 18:17. Gazebo simulation, not the real robot. 0 of 6 runs passed.

A run passes when the robot reaches the end, says so itself, and touches no wall and pushes no obstacle.
Part A = start to roadblock, part B = maze exit to finish. M = through the maze only, W = whole field with the maze, without the basket. `.svg` = map with the robot's way in red, `.txt` = what the program printed.

| Program | Level | Passed | Touched a wall | Pushed an obstacle |
|---|---|---|---|---|
| maze | 2 | 0 of 3 | 3 | 0 |
| maze | 3 | 0 of 3 | 2 | 0 |

| Run | Result | Ended with | Cells | Gaps | Seconds | Notes |
|---|---|---|---|---|---|---|
| [maze_level2_field21_M](maze_level2_field21_M.svg) | **failed** | lost | 3/6 | 0/0 | 64.1 | touched a wall, maze 0 cells, shortest way 7 |
| [maze_level2_field22_M](maze_level2_field22_M.svg) | **failed** | lost | 3/6 | 0/0 | 60.4 | touched a wall, maze 0 cells, shortest way 9 |
| [maze_level2_field23_M](maze_level2_field23_M.svg) | **failed** | lost | 3/6 | 0/0 | 65.5 | touched a wall, maze 0 cells, shortest way 7 |
| [maze_level3_field21_M](maze_level3_field21_M.svg) | **failed** | lost | 3/6 | 0/0 | 69.4 | maze 0 cells, shortest way 17 |
| [maze_level3_field22_M](maze_level3_field22_M.svg) | **failed** | gave up | 2/6 | 0/0 | 204.2 | touched a wall, maze 9 cells, shortest way 17 |
| [maze_level3_field23_M](maze_level3_field23_M.svg) | **failed** | gave up | 3/6 | 0/0 | 107.3 | touched a wall, maze 0 cells, shortest way 11 |
