# Maze mapping and solving (phase 9)

Code: `robot_programs/competition_robot_full/maze.py` (class `MazeRunner`). The rulebook maze has 5 x 5 cells of 350 mm,
entrance and exit are the two corner cells beside the line; the side on which the maze lies is found by the robot (the branch
it turns into).

## How the robot finds its way, without hidden information

* **Map.** Each wall place between two cells is unknown, OPEN or WALL. The robot knows nothing at the start except the outer
  border of the 5 x 5 grid (rulebook).
* **Plan (flood fill).** `distances()` counts the moves from every cell to the exit, treating every wall that was not seen yet
  as open. The robot moves to the neighbour cell with the smallest count; ties go to the move without turning, then to a known
  open edge (`solve`). Each new wall changes the counts at the next step.
* **Sense.** Standing in the middle of a cell and facing an edge, the ultrasonic sensor says wall or open (`look`). A wall also
  tells exactly how far the robot is from the middle of the cell: the position is corrected there, and after a long sideways
  drive the heading too.
* **Move.** `travel` drives to the next cell centred in the corridor; `quarter` turns by 90 degrees and first backs away from a
  wall if a front corner would touch it while turning. Half turns are done in two quarters in alternating directions (the gyro's
  scale error then cancels instead of adding up).
* **Heading and gyro scale (version of 22 December, 04:00).** Every wall the robot faces says where it really is along that
  axis. If it drove a long way across that axis since the last such wall, the difference between "where the program thought
  it was" and "where the wall says it is" comes from a heading error, and if it turned a lot in between, from a gyro scale
  error. A small Kalman filter (`correct()` in maze.py, 3 numbers of memory) splits the difference into both and corrects
  the heading at once and the gyro scale a little (at most `MAZE_SCALE` = 2 % away from `GYRO_SCALE` per fix, 6 % in all).
  The learnt scale is kept in the memory, so a restart after a reset keeps it.
* **No way left** (a wrongly seen wall): the map is forgotten once and the robot maps again.
* **Exit.** At the exit cell it faces out, leaves over the double bar, finds the line and turns the old way along the route.

## What is recorded

Every simulated run gives: maze entries (cells entered; the rulebook bonus needs at most shortest + 2), unique cells, the
shortest number of moves of that maze, wall touches, time in the maze, and the robot's own position error against the true
position after each move (`fast_check.py --show`: lines `true: ahead .. left .. angle ..; the program thinks ...`).

## Test results (simulation only)

Fast 2-D simulation, maze part only (`python3 robot_programs/phase7_maze/fast_check.py --part M --level 2 3 4 --fields 16 --first 600`):
48 of 48 mazes left through the exit, all 48 with at most 2 cells more than the shortest way; 6 touched a maze wall (one of them also the roadblock). Run again on 22 December 2026, same result.
Version of 22 December 04:00 (heading + scale learning): gyro as measured 5 of 48 touched; gyro 2 % too fast (yaw 1.035)
20 of 48 (before: 25); gyro 2 % too slow (yaw 0.995) 13 of 48 (before: 25); all 48 (47 at 0.995) left through the exit
within 2 cells of the shortest way. Logs: `robot_programs/phase7_maze/results/20261222_v6/`. With a perfectly known
gyro scale the same mazes give 5 to 6 touches: **most wall touches come from a wrong `GYRO_SCALE`.** More maze fields (whole missions) are in [testing.md](testing.md).
Gazebo results of whole missions are in `robot_programs/phase10_mission/results/`.

Mapping accuracy is limited by the sonar (beam 15 degrees, a wall seen at a slant can return no echo) and by the gyro: a
heading error of 2 degrees shifts the robot 12 mm sideways per cell. The program measures the distance to every wall it faces and moves to the middle of the cell; since 22 December the heading and the gyro scale are also corrected from these walls (see above). In Gazebo (gyro 2 % wrong, see test_results.md) the robot drifted up to 74 mm sideways and touched maze walls.

Not tested on the real robot. Measure SONAR_AHEAD and CORNER (settings.py) with a ruler before the competition: they decide how
close to the walls the robot turns.

**MAZE_SIDE (22 Dec, final):** when a wall shows the heading was wrong by `dh`, the robot also shifts its idea of where it
is sideways by `distance driven along the cell x sin(dh)` (setting `MAZE_SIDE = 1.0`, 0 = off). Fast simulation (48
mazes, three gyro errors): 37 touches against 38 without it. Gazebo maze only, 12 mazes: 3 without a touch against 0 of
12 without it. Logs in `robot_programs/phase7_maze/results/20261222_v6/`. Still many touches in Gazebo: the robot often
enters the maze 15 to 25 mm beside the cell middle and 3 to 6 degrees turned, and the sonar only looks ahead, so the
side error is only found at the next wall straight ahead.

