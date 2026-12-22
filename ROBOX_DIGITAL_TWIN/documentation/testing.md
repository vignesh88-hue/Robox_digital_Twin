# Testing (phase 11)

Every test here ran in a simulation or in MicroPython on a computer. **None ran on the real robot.** A pass shows that the
program does what it should under the simulated conditions, not that the real robot will.

## One command for all tests A to M

```bash
cd /mnt/d/RoboX/ROBOX_DIGITAL_TWIN
bash scripts/robot.sh test-all                     # about 20 s, 12 processor cores
bash scripts/robot.sh test-all --groups A B C D    # only some groups
bash scripts/robot.sh test-all --first 900 --fields 12 --level 3 4   # other fields, more of them
bash scripts/robot.sh test-all --gazebo            # also the Gazebo sensor tests, about 2 minutes more
```

The report goes to `robox_testing/reports/<time>/report.md` (table) and `report.json` (for the dashboard and for programs).
The same command with the same options gives the same fields and the same results: every random number comes from the field
number.

| Group | What | How |
|---|---|---|
| A Sensors | ultrasonic, line sensors, gyro models | unit tests of the formulas (`unit_tests/test_models.py`) |
| B Motors | motor, battery, servo models | unit tests |
| C Encoders | counts per turn, noise | unit tests |
| D Speed control | the speed controller reaches and holds its speed | unit tests |
| E Turning | 90 and 180 degree turns of the robot program, three different robots | fast simulation, pass within 4 degrees |
| F Line following | reaches the maze entrance | whole missions in the fast simulation |
| G Junctions and stations | finds the maze branch, the pick and drop branches | same |
| H Gaps | back on the line behind every gap | same |
| I Roadblock | stops 100 to 300 mm before it, LED at least 1 s, no touch | same |
| J Basket pick-up | basket hangs on the arm | same |
| K Basket delivery | basket stands in the drop zone; position error from the middle | same |
| L Maze | leaves through the exit, entries at most shortest + 2, no wall touched | same |
| M Full mission | reaches the finish square, nothing touched | same |

Every row has: test ID, configuration (level, field, robot faults), expected, actual, simulated time, position error, angle
error, collisions, maze cells, pass or fail.

Faults that are tested on purpose (phase 8 failure tests): the hook 20 mm off (wrong alignment / missed handle), left wheel
skidding 40 % (slipping), gyro reading 4.5 % too much, line sensors 8 mm further ahead than in settings.py, sonar 15 mm
further back. Collisions with walls, obstacles and the roadblock are counted in every run; a basket left outside the drop zone
is the wrong release position.

## Results

See the newest report in `robox_testing/reports/` and the summary in [test_results.md](test_results.md).
