# Simulated results

21 December 2026 22:51. Gazebo simulation, not the real robot. 0 of 6 runs passed.

A run passes when the robot reaches the end, says so itself, and touches no wall and pushes no obstacle.
Part A = start to roadblock, part B = maze exit to finish. M = through the maze only, W = whole field with the maze, without the basket. `.svg` = map with the robot's way in red, `.txt` = what the program printed.

| Program | Level | Passed | Touched a wall | Pushed an obstacle |
|---|---|---|---|---|
| full | 3 | 0 of 3 | 3 | 0 |
| full | 4 | 0 of 3 | 3 | 0 |

| Run | Result | Ended with | Cells | Gaps | Seconds | Notes |
|---|---|---|---|---|---|---|
| [full_level3_field602_M](full_level3_field602_M.svg) | **failed** | through | 6/6 | 0/0 | 161.1 | touched a wall, maze 15 cells, shortest way 15, MAZE_SIDE=0 |
| [full_level3_field603_M](full_level3_field603_M.svg) | **failed** | through | 6/6 | 0/0 | 193.5 | touched a wall, maze 19 cells, shortest way 13, MAZE_SIDE=0 |
| [full_level3_field604_M](full_level3_field604_M.svg) | **failed** | through | 6/6 | 0/0 | 161.1 | touched a wall, maze 17 cells, shortest way 17, MAZE_SIDE=0 |
| [full_level4_field602_M](full_level4_field602_M.svg) | **failed** | through | 6/6 | 0/0 | 133.9 | touched a wall, maze 13 cells, shortest way 13, MAZE_SIDE=0 |
| [full_level4_field603_M](full_level4_field603_M.svg) | **failed** | through | 6/6 | 0/0 | 156.5 | touched a wall, maze 17 cells, shortest way 15, MAZE_SIDE=0 |
| [full_level4_field604_M](full_level4_field604_M.svg) | **failed** | gave up | 3/6 | 0/0 | 279.7 | touched a wall, maze 0 cells, shortest way 17, MAZE_SIDE=0 |
