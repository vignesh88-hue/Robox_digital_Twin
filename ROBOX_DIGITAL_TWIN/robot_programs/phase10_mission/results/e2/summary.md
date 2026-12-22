# Simulated results

21 December 2026 20:52. Gazebo simulation, not the real robot. 0 of 2 runs passed.

A run passes when the robot reaches the end, says so itself, and touches no wall and pushes no obstacle.
Part A = start to roadblock, part B = maze exit to finish. M = through the maze only, W = whole field with the maze, without the basket. `.svg` = map with the robot's way in red, `.txt` = what the program printed.

| Program | Level | Passed | Touched a wall | Pushed an obstacle |
|---|---|---|---|---|
| full | 3 | 0 of 2 | 2 | 0 |

| Run | Result | Ended with | Cells | Gaps | Seconds | Notes |
|---|---|---|---|---|---|---|
| [full_level3_field604_W](full_level3_field604_W.svg) | **failed** | finish | 24/24 | 2/2 | 424.8 | touched a wall, maze 21 cells, shortest way 17, basket picked up, still on the arm, FELL OVER, BASKET=1 |
| [full_level3_field605_W](full_level3_field605_W.svg) | **failed** | finish | 22/22 | 2/2 | 287.2 | touched a wall, maze 15 cells, shortest way 15, basket delivered fully (-2, 12 mm from the middle), BASKET=1 |
