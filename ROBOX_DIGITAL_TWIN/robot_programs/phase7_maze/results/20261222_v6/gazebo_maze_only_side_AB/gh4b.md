# Simulated results

21 December 2026 23:10. Gazebo simulation, not the real robot. 0 of 6 runs passed.

A run passes when the robot reaches the end, says so itself, and touches no wall and pushes no obstacle.
Part A = start to roadblock, part B = maze exit to finish. M = through the maze only, W = whole field with the maze, without the basket. `.svg` = map with the robot's way in red, `.txt` = what the program printed.

| Program | Level | Passed | Touched a wall | Pushed an obstacle |
|---|---|---|---|---|
| full | 2 | 0 of 3 | 3 | 0 |
| full | 3 | 0 of 3 | 3 | 0 |

| Run | Result | Ended with | Cells | Gaps | Seconds | Notes |
|---|---|---|---|---|---|---|
| [full_level2_field605_M](full_level2_field605_M.svg) | **failed** | lost | 4/6 | 0/0 | 201.1 | touched a wall, maze 5 cells, shortest way 7, MAZE_SIDE=1 MAZE_HEADING=4 |
| [full_level2_field606_M](full_level2_field606_M.svg) | **failed** | through | 6/6 | 0/0 | 206.9 | touched a wall, maze 9 cells, shortest way 7, MAZE_SIDE=1 MAZE_HEADING=4 |
| [full_level2_field607_M](full_level2_field607_M.svg) | **failed** | through | 6/6 | 0/0 | 170.5 | touched a wall, maze 9 cells, shortest way 9, MAZE_SIDE=1 MAZE_HEADING=4 |
| [full_level3_field605_M](full_level3_field605_M.svg) | **failed** | through | 6/6 | 0/0 | 157.5 | touched a wall, maze 15 cells, shortest way 15, MAZE_SIDE=1 MAZE_HEADING=4 |
| [full_level3_field606_M](full_level3_field606_M.svg) | **failed** | gave up | 3/6 | 0/0 | 214.2 | touched a wall, maze 2 cells, shortest way 13, MAZE_SIDE=1 MAZE_HEADING=4 |
| [full_level3_field607_M](full_level3_field607_M.svg) | **failed** | through | 6/6 | 0/0 | 137.7 | touched a wall, maze 13 cells, shortest way 13, MAZE_SIDE=1 MAZE_HEADING=4 |
