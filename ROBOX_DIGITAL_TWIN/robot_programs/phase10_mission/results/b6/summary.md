# Simulated results

21 December 2026 19:47. Gazebo simulation, not the real robot. 2 of 3 runs passed.

A run passes when the robot reaches the end, says so itself, and touches no wall and pushes no obstacle.
Part A = start to roadblock, part B = maze exit to finish. M = through the maze only, W = whole field with the maze, without the basket. `.svg` = map with the robot's way in red, `.txt` = what the program printed.

| Program | Level | Passed | Touched a wall | Pushed an obstacle |
|---|---|---|---|---|
| full | 1 | 2 of 3 | 0 | 0 |

| Run | Result | Ended with | Cells | Gaps | Seconds | Notes |
|---|---|---|---|---|---|---|
| [full_level1_basket4](full_level1_basket4.svg) | **failed** | finish | 8/8 | 0/0 | 66.0 | basket picked up, still on the arm, BASKET=1 PRACTICE=1 |
| [full_level1_basket5](full_level1_basket5.svg) | passed | finish | 8/8 | 0/0 | 90.0 | basket delivered fully (-3, -0 mm from the middle), BASKET=1 PRACTICE=1 |
| [full_level1_basket6](full_level1_basket6.svg) | passed | finish | 8/8 | 0/0 | 107.4 | basket delivered fully (-1, 9 mm from the middle), BASKET=1 PRACTICE=1 |
