# Simulated results

21 December 2026 21:16. Gazebo simulation, not the real robot. 0 of 6 runs passed.

A run passes when the robot reaches the end, says so itself, and touches no wall and pushes no obstacle.
Part A = start to roadblock, part B = maze exit to finish. M = through the maze only, W = whole field with the maze, without the basket. `.svg` = map with the robot's way in red, `.txt` = what the program printed.

| Program | Level | Passed | Touched a wall | Pushed an obstacle |
|---|---|---|---|---|
| full | 3 | 0 of 3 | 3 | 0 |
| full | 4 | 0 of 3 | 2 | 0 |

| Run | Result | Ended with | Cells | Gaps | Seconds | Notes |
|---|---|---|---|---|---|---|
| [full_level3_field602_W](full_level3_field602_W.svg) | **failed** | finish | 25/25 | 2/2 | 321.0 | touched a wall, maze 15 cells, shortest way 15, basket delivered fully (-0, -5 mm from the middle), FELL OVER, BASKET=1 |
| [full_level3_field603_W](full_level3_field603_W.svg) | **failed** | lost | 8/22 | 1/2 | 287.5 | touched a wall, maze 13 cells, shortest way 13, basket picked up, still on the arm, FELL OVER, BASKET=1 |
| [full_level3_field604_W](full_level3_field604_W.svg) | **failed** | gave up | 9/24 | 1/2 | 336.2 | touched a wall, maze 19 cells, shortest way 17, basket picked up, still on the arm, FELL OVER, BASKET=1 |
| [full_level4_field602_W](full_level4_field602_W.svg) | **failed** | finish | 30/30 | 2/2 | 404.8 | touched a wall, maze 13 cells, shortest way 13, basket picked up, still on the arm, FELL OVER, BASKET=1 |
| [full_level4_field603_W](full_level4_field603_W.svg) | **failed** | lost | 11/30 | 1/2 | 312.0 | touched a wall, maze 0 cells, shortest way 15, basket picked up, still on the arm, BASKET=1 |
| [full_level4_field604_W](full_level4_field604_W.svg) | **failed** | lost | 10/36 | 0/2 | 102.9 | maze 0 cells, shortest way 17, basket not touched, BASKET=1 |
