# Simulated results

21 December 2026 20:24. Gazebo simulation, not the real robot. 0 of 3 runs passed.

A run passes when the robot reaches the end, says so itself, and touches no wall and pushes no obstacle.
Part A = start to roadblock, part B = maze exit to finish. M = through the maze only, W = whole field with the maze, without the basket. `.svg` = map with the robot's way in red, `.txt` = what the program printed.

| Program | Level | Passed | Touched a wall | Pushed an obstacle |
|---|---|---|---|---|
| full | 2 | 0 of 1 | 1 | 1 |
| full | 3 | 0 of 1 | 1 | 0 |
| full | 4 | 0 of 1 | 1 | 0 |

| Run | Result | Ended with | Cells | Gaps | Seconds | Notes |
|---|---|---|---|---|---|---|
| [full_level2_field602_W](full_level2_field602_W.svg) | **failed** | lost | 14/19 | 1/2 | 412.1 | touched a wall, maze 9 cells, shortest way 9, pushed an obstacle, basket picked up, still on the arm, FELL OVER, BASKET=1 |
| [full_level3_field602_W](full_level3_field602_W.svg) | **failed** | finish | 25/25 | 2/2 | 345.6 | touched a wall, maze 15 cells, shortest way 15, basket delivered fully (-2, 11 mm from the middle), FELL OVER, BASKET=1 |
| [full_level4_field602_W](full_level4_field602_W.svg) | **failed** | time | 9/30 | 2/2 | 306.8 | touched a wall, maze 0 cells, shortest way 13, basket not touched, BASKET=1 |
