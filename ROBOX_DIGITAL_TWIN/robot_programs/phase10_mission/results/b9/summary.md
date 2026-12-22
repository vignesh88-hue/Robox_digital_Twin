# Simulated results

21 December 2026 19:57. Gazebo simulation, not the real robot. 4 of 5 runs passed.

A run passes when the robot reaches the end, says so itself, and touches no wall and pushes no obstacle.
Part A = start to roadblock, part B = maze exit to finish. M = through the maze only, W = whole field with the maze, without the basket. `.svg` = map with the robot's way in red, `.txt` = what the program printed.

| Program | Level | Passed | Touched a wall | Pushed an obstacle |
|---|---|---|---|---|
| full | 1 | 4 of 5 | 0 | 0 |

| Run | Result | Ended with | Cells | Gaps | Seconds | Notes |
|---|---|---|---|---|---|---|
| [full_level1_basket7](full_level1_basket7.svg) | passed | finish | 8/8 | 0/0 | 108.8 | basket delivered fully (-2, 6 mm from the middle), BASKET=1 PRACTICE=1 |
| [full_level1_basket8](full_level1_basket8.svg) | **failed** | finish | 8/8 | 0/0 | 144.1 | basket pushed 14 mm, BASKET=1 PRACTICE=1 |
| [full_level1_basket9](full_level1_basket9.svg) | passed | finish | 8/8 | 0/0 | 111.1 | basket delivered fully (-1, 18 mm from the middle), BASKET=1 PRACTICE=1 |
| [full_level1_basket10](full_level1_basket10.svg) | passed | finish | 8/8 | 0/0 | 97.5 | basket delivered fully (-3, 9 mm from the middle), BASKET=1 PRACTICE=1 |
| [full_level1_basket11](full_level1_basket11.svg) | passed | finish | 8/8 | 0/0 | 94.9 | basket delivered fully (-0, 27 mm from the middle), BASKET=1 PRACTICE=1 |
