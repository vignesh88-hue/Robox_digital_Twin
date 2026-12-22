# Competition robot, full version

Everything in the rulebook: line, corners, both gaps, the roadblock (stops about 150 mm before it, LED on 1.5 s), back to the
maze entrance, mapping and solving the maze with the ultrasonic sensor, out of the maze, the finish. With `BASKET = 1` in
`settings.py` it also picks the basket up in the pick station and puts it down in the drop station (one servo only).

Copy these seven files to the top folder of the XRP: `main.py route_follower.py maze.py mission.py settings.py check_robot.py arm_test.py`.
How to copy, check and run: `TEAM_GUIDE.pdf` (page 1 = guide, page 2 = settings to change when something goes wrong).
`TEAM_GUIDE.html` is the source of the PDF.

| File | What |
|---|---|
| `main.py` | starts at power-on: waits for the button, short press = new run, hold 2 s = go on at the last checkpoint |
| `route_follower.py` | line following, corners, gaps, roadblock, skidding left wheel |
| `maze.py` | maze entrance, mapping and flood fill, way out |
| `mission.py` | basket and the 22 mission states (`STATE ...` lines in Thonny) |
| `settings.py` | every number you may have to change |
| `check_robot.py` | 8 checks on the real robot; prints GYRO_SCALE and MM_PER_COUNT_WHEEL |
| `arm_test.py` | finds the four servo angles for the basket |
| `spare/*.mpy` | only for a `MemoryError`: the same program already translated (mpy-cross, armv6m). Replace the `.py` file of the same name and delete the `.py` |

If this version does not work on the practice mat in time, use `../competition_robot/` (line, gaps and roadblock only).

**Tested in simulation (fast 2-D and Gazebo) and in MicroPython 1.28 on a computer, never on the real robot.**
Results and their limits: `documentation/test_results.md`. The arm angles in `settings.py` are guesses: run `arm_test.py`.
