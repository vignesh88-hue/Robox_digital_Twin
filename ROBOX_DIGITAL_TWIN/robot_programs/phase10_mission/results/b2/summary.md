# Simulated results

21 December 2026 19:31. Gazebo simulation, not the real robot. 2 of 6 runs passed.

A run passes when the robot reaches the end, says so itself, and touches no wall and pushes no obstacle.
Part A = start to roadblock, part B = maze exit to finish. M = through the maze only, W = whole field with the maze, without the basket. `.svg` = map with the robot's way in red, `.txt` = what the program printed.

| Program | Level | Passed | Touched a wall | Pushed an obstacle |
|---|---|---|---|---|
| full | 1 | 2 of 6 | 0 | 0 |

| Run | Result | Ended with | Cells | Gaps | Seconds | Notes |
|---|---|---|---|---|---|---|
| [full_level1_basket1](full_level1_basket1.svg) | passed | finish | 8/8 | 0/0 | 92.9 | basket delivered fully (-1, -5 mm from the middle), BASKET=1 PRACTICE=1 |
| [full_level1_basket2](full_level1_basket2.svg) | **failed** | gave up | 2/8 | 0/0 | 91.1 | basket not touched, BASKET=1 PRACTICE=1 |
| [full_level1_basket3](full_level1_basket3.svg) | **failed** | gave up | 5/8 | 0/0 | 128.2 | basket lost -693, -637 mm from the drop zone, BASKET=1 PRACTICE=1 |
| [full_level1_basket4](full_level1_basket4.svg) | **failed** | lost | 2/8 | 0/0 | 123.6 | basket not touched, BASKET=1 PRACTICE=1 |
| [full_level1_basket5](full_level1_basket5.svg) | **failed** | lost | 2/8 | 0/0 | 123.8 | basket not touched, BASKET=1 PRACTICE=1 |
| [full_level1_basket6](full_level1_basket6.svg) | passed | finish | 8/8 | 0/0 | 128.9 | basket delivered fully (-1, 14 mm from the middle), BASKET=1 PRACTICE=1 |
