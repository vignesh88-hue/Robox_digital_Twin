# Simulated results

21 December 2026 20:39. Gazebo simulation, not the real robot. 1 of 2 runs passed.

A run passes when the robot reaches the end, says so itself, and touches no wall and pushes no obstacle.
Part A = start to roadblock, part B = maze exit to finish. M = through the maze only, W = whole field with the maze, without the basket. `.svg` = map with the robot's way in red, `.txt` = what the program printed.

| Program | Level | Passed | Touched a wall | Pushed an obstacle |
|---|---|---|---|---|
| full | 3 | 1 of 2 | 1 | 0 |

| Run | Result | Ended with | Cells | Gaps | Seconds | Notes |
|---|---|---|---|---|---|---|
| [full_level3_field603_W](full_level3_field603_W.svg) | passed | finish | 22/22 | 2/2 | 296.9 | maze 13 cells, shortest way 13, basket delivered fully (-3, -5 mm from the middle), BASKET=1 |
| [full_level3_field604_W](full_level3_field604_W.svg) | **failed** | lost | 9/24 | 1/2 | 351.9 | touched a wall, maze 18 cells, shortest way 17, basket picked up, still on the arm, FELL OVER, BASKET=1 |
