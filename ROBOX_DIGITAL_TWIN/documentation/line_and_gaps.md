# Line following and gap crossing (Phase 6)

21 December 2026. Files for the robot: `robot_programs/competition_robot`. Tests: `robot_programs/phase6_line_and_gaps`.

## What it does

Follows the line, takes corners, passes side branches, crosses the gaps around the obstacle, stops at the roadblock (140 to 150 mm away,
LED on for 2 s) and stops on the finish marker. **It does not solve the maze and does not handle the basket.** On a full field it ends at the roadblock.

## The skidding left wheel

- Direction comes from the gyro, distance from the right wheel (`GOOD_WHEEL`). The left wheel is only used to measure the skid.
- The robot stands still for a moment at every corner and gap. What the gyro shows then is its own error, which is subtracted from there on.
- The true direction of the line is measured from the tape while driving.

## Tests (simulation)

| Test | Passed |
|---|---|
| Final version, 12 new fields, levels 2 to 4, both parts | 24 of 24 |
| Final version, level 4 fields 1 to 5, both parts | 9 of 10; the tenth test (field 1, part A) hung before a result, and passed when repeated (`final_hard_field1_again`) |
| Final version, level 1 practice pieces | 4 of 4 |
| Final version, one wrong setting each: line sensors 10 mm nearer or further, 4 mm closer or wider, gyro 2 % wrong, wheel 4 % wrong, slow chip, speed 120, others | 12 of 12 |
| MicroPython 1.28 with XRPLib 26.10.1, imitated chip | 3 of 3 |

"Both parts": start to roadblock, and maze exit to finish. A run passes when the robot arrives, says so, touches no wall and pushes no obstacle.

## Serious faults found and corrected on the last evening

- Out of memory when it measured the floor for a second time (a restart). Now it uses a fixed amount of memory.
- Growing gyro error: up to 27 degrees after 80 s in level 4, and the robot hit a wall (23 of 24 fields before the correction; with wrong
  settings 10 of 12). Now measured while standing.

## Assumptions and what was not tested

- **The real robot has never run this program.**
- Guesses: line sensors 70 mm ahead of the axle and 22 mm apart, top speed 850 mm/s, how bright the competition mat is. Measure the first two.
- From your tests: 184.7 mm per wheel turn, track 149.98 mm, gyro scale 0.9851, dead bands.
- The memory check ran on a computer. The robot's chip has less memory; `spare/route_follower.mpy` is there if it is too little.
- The model of the robot is larger than the rulebook allows in 3 of 4 sizes (`robot_model.md`). Measure the real one.
- Friction, glare and gyro drift in the simulation are estimates.
