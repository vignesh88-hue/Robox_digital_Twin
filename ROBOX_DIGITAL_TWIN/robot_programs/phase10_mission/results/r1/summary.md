# Simulated results

21 December 2026 20:38. Gazebo simulation, not the real robot. 0 of 1 runs passed.

A run passes when the robot reaches the end, says so itself, and touches no wall and pushes no obstacle.
Part A = start to roadblock, part B = maze exit to finish. M = through the maze only, W = whole field with the maze, without the basket. `.svg` = map with the robot's way in red, `.txt` = what the program printed.

| Program | Level | Passed | Touched a wall | Pushed an obstacle |
|---|---|---|---|---|
| full | 3 | 0 of 1 | 1 | 0 |

| Run | Result | Ended with | Cells | Gaps | Seconds | Notes |
|---|---|---|---|---|---|---|
| [full_level3_field602_W](full_level3_field602_W.svg) | **failed** | finish | 25/25 | 2/2 | 314.4 | touched a wall, maze 15 cells, shortest way 15, basket delivered fully (-3, -4 mm from the middle), FELL OVER, BASKET=1 |
