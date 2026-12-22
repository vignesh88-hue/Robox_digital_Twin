# Simulated results

21 December 2026 20:16. Gazebo simulation, not the real robot. 0 of 1 runs passed.

A run passes when the robot reaches the end, says so itself, and touches no wall and pushes no obstacle.
Part A = start to roadblock, part B = maze exit to finish. M = through the maze only, W = whole field with the maze, without the basket. `.svg` = map with the robot's way in red, `.txt` = what the program printed.

| Program | Level | Passed | Touched a wall | Pushed an obstacle |
|---|---|---|---|---|
| full | 2 | 0 of 1 | 1 | 0 |

| Run | Result | Ended with | Cells | Gaps | Seconds | Notes |
|---|---|---|---|---|---|---|
| [full_level2_field601_W](full_level2_field601_W.svg) | **failed** | finish | 23/23 | 2/2 | 242.5 | touched a wall, maze 5 cells, shortest way 5, basket delivered fully (-4, -11 mm from the middle), BASKET=1 ARM_CARRY=150 |
