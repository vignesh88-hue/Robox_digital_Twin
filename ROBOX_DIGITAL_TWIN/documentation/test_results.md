# Test results of the competition program (22 December 2026)

**Every result here comes from a simulation or from MicroPython on a computer. Nothing has run on the real XRP yet.**
A pass in simulation does not mean a pass on the mat: the floor, the tape, the skidding left wheel, the battery, the
servo and the ultrasonic sensor of the real robot are only modelled. Treat these numbers as "the logic works in the
model", not as a promise.

Program tested: `robot_programs/competition_robot_full/` (the version to copy to the robot). Fallback:
`robot_programs/competition_robot/` (line, gaps and roadblock only).

## 1. Fast 2-D simulation, whole mission (`robot_programs/phase7_maze/fast_check.py`)

Levels 2, 3 and 4, fields 600 to 623 (24 new fields per level, 72 runs), `BASKET = 1`, left wheel skidding as measured,
noisy IR sensors, sonar and gyro. The real robot's gyro is unknown, so the gyro scale of the model was varied
(`--robot yaw=...`). "Touched" = touched a maze wall or the roadblock at least once (−5 / −15 points, the run goes on).

| Program | gyro 1.01513 (measured) | gyro 1.035 | gyro 0.995 |
|---|---|---|---|
| **v6 FINAL, 22 Dec 04:45** (v6 + `MAZE_SIDE = 1`, see below; this is the code in `competition_robot_full/`) | **72 / 72 finished**, 11 touched, basket delivered 72 | **72 / 72**, 9 touched, delivered 51 | **72 / 72**, 16 touched, delivered 50 |
| v6, 22 Dec 04:00 (gyro scale learnt at every corner and in the maze, see below) | 72 / 72, 11 touched, basket delivered 72 | 72 / 72, 10 touched, delivered 51 | 71 / 72, 12 touched, delivered 48 |
| v6 without the grid change after the maze (k1) | 72 / 72, 11 touched, delivered 71 | 72 / 72, 11 touched, delivered 51 | 71 / 72, 13 touched, delivered 46 |
| v6 line part only (learn1) | 72 / 72, 13 touched, delivered 72 | 72 / 72, 14 touched, delivered 51 | 71 / 72, 20 touched, delivered 49 |
| experiment: one full turn on the spot at the start to measure the gyro (`SPIN_CHECK = 1`, now off) | 72 / 72, **54 touched** (start walls), delivered 68 | 72 / 72, 52 touched, delivered 68 | 71 / 72, 59 touched, delivered 61 |
| v5 (corner fixes + gap fixes, see 3.), backup `data/backups/20261222_0345_full_before_spin_scale/` | **72 / 72 finished**, 10 touched, basket delivered 70 | 72 / 72, 16 touched, delivered 41 | 70 / 72, 30 touched, delivered 50 |
| corner fixes only (backup `data/backups/20261222_0240_full_before_grid_snap/`) | 72 / 72, 10 touched, delivered 69 | 72 / 72, 16 touched, delivered 41 | 70 / 72, 30 touched, delivered 49 |
| before the corner fixes (backup `data/backups/20261222_0215_full_before_corner_fix/`) | 71 / 72, 12 touched, delivered 70 | 72 / 72, 16 touched, delivered 43 | 69 / 72, 30 touched, delivered 46 |

Logs, one line per run: v6 in `robot_programs/phase7_maze/results/20261222_v6/`, v5 in `robot_programs/phase7_maze/results/20261222_final/`.

**What changed in v6** (all in `competition_robot_full/`, backups of every step in `data/backups/20261222_0345_*` and
`20261222_0410_*`):
1. `route_follower.py` `learn()`: the gyro scale learnt at the first corner now counts fully (it was halved), and a well
   measured line direction also moves the "grid" the robot snaps line directions to.
2. `maze.py`: heading and gyro scale are corrected from the maze walls (small Kalman filter, `correct()`), new setting
   `MAZE_SCALE = 0.02`; the learnt scale is kept in the memory; after the maze the line direction is learnt again.
3. `route_follower.py` `spin()` + setting `SPIN_CHECK = 0`: a full turn at the start that measures the gyro on the start
   line. **Off**, because in the simulation the robot touched the arena walls while spinning (row "experiment" above).
   Only for a free test area.
4. `maze.py` `look()` + setting `MAZE_SIDE = 1.0`: when a wall shows that the heading was wrong, the robot also moves its
   idea of where it is sideways (a wrong heading over the cells driven so far has pushed it sideways). Fast simulation,
   maze only, touched out of 48 at gyro 1.01513 / 1.035 / 0.995: `MAZE_SIDE = 1` 7 / 12 / 18 (37), `0` 5 / 20 / 13 (38),
   `0.5` 6 / 15 / 17, `-1` 17 / 29 / 27, so about even there. Gazebo maze only (each run its own random gyro error),
   12 mazes at levels 2 to 4, fields 602 to 607: `MAZE_SIDE = 1` **3 of 12 without a touch**, `MAZE_SIDE = 0` **0 of 12**.
   Kept at 1. Also new: setting `MAZE_HEADING = 2.0` (degrees, how wrong the heading may be when the maze starts; same
   value as before, only now a setting). `MAZE_HEADING = 4` in Gazebo: 3 of 12, no better, so 2 kept.
   Files: `experiment_maze_side_*`, `*_FINAL_side1_*` and `gazebo_maze_only_side_AB/` in the v6 folder.

Tried and **not kept** (results in the same folder, files `experiment_*`): turning in the maze as if the wall were 8 mm
nearer (more touches: 10 / 21 / 35 of 48), `MAZE_SCALE = 0.03` (no better than 0.02), and correcting the gyro from the
tape inside a station (the hook did not get nearer the handle).

Still open: with a gyro 2 % wrong about 21 of 72 baskets are "missed": the hook comes down 10 to 20 mm beside the handle
(the 90 degree turn into the station is about 3 degrees wrong before the program has learnt the scale). With
`GYRO_SCALE` measured on the robot this falls to 0 to 2 of 72.
What it shows: a gyro that is 2 % wrong costs about 20 to 30 baskets out of 72 ("missed": the hook passes beside the
handle) and doubles the wall touches. **Measure `GYRO_SCALE` with `check_robot.py` on the real robot.**

Maze only (`--part M`, levels 2 to 4, 48 mazes, fields 600 to 615), **v6 FINAL**: gyro as measured 48 / 48 through,
7 touched; gyro 1.035: 48 / 48, 12 touched; gyro 0.995: 47 / 48, 18 touched (files `maze_only_L2to4_FINAL_side1_*`).
Before `MAZE_SIDE`, v6: gyro as measured 48 / 48 through, 5 touched a
wall; gyro 1.035: 48 / 48, 20 touched (v5: 25); gyro 0.995: 47 / 48, 13 touched (v5: 25). All within 2 cells of the
shortest way. Files `maze_only_L2to4_gyro*.txt` in the v6 folder. v5 at the measured gyro: 48 / 48, 6 touched (file
`maze_only_levels2to4.txt` in the v5 folder).

Earlier: fields 400 to 423, levels 2 to 4: 72 / 72 (older program, before the basket was added).

## 2. MicroPython 1.28 (unix port, on a computer)

The whole mission runs in real MicroPython with a simulated XRP (`robox_simulation/adapters/xrp_sim.py`), level 3, field 603, `BASKET = 1`.

| Code | Heap | Result |
|---|---|---|
| **v6 FINAL `.py` source** (with `MAZE_SIDE`), level 4 field 602 | 256 KB | passed: finish at 251.2 s, basket picked up and delivered; most memory in use 257 920 bytes |
| **v6 FINAL `.mpy`** (spare/ folder rebuilt 22 Dec 04:45: maze 8449, mission 5714, route_follower 8662 bytes), level 3 field 603 | 192 KB | passed: finish, delivered |
| same | 160 KB | `MemoryError` in main.py line 76 (same as before) |
| v6 `.py` source before `MAZE_SIDE`, level 4 field 602 | 256 KB | passed: finish at 249.6 s, basket picked up and delivered; most memory in use 257 504 bytes (the heap is collected when full) |
| v6 `.mpy` (spare/ folder, mpy-cross armv6m) for route_follower, maze, mission, level 3 field 603 | 192 KB | passed: finish, delivered |
| same | 160 KB | `MemoryError` in main.py line 76 (same as v5) |
| v5 `.py` source | 256 KB | passed: finish, basket picked up and delivered, 199.4 s |

The computer port is 64-bit; the RP2040 is 32-bit and needs less memory for the same objects, but **this was not checked
on the Pico**. If the robot shows a `MemoryError`, use the files in `spare/` (see the team guide).

## 3. Gazebo (3-D physics, real time, 4 to 6 minutes per run)

Gazebo is harder than the fast simulation: its gyro gets a random scale error each run (σ 1.5 %,
`robox_simulation/sensors/imu.py`), and the wheels, the basket and the walls are physical bodies. Folders in
`robot_programs/phase10_mission/results/`, each with `summary.md`, a picture per run and the full robot log.

| Run | What | Result |
|---|---|---|
| b1, b2, b5, b6, b9 | basket practice field (level 1 + pick and drop) | 0/5, 2/6, 1/3, 2/3, then **4/5** after the fixes |
| d1, d2 | whole mission, levels 2, 3, 4, field 602 | 0/3 and 0/3 |
| r1 | level 3, field 602, recorded | finished in 314 s and delivered, but touched maze wall `maze_y2_0` (fail) |
| **d3** | level 3, fields 603 and 604 | **603 passed: 296.9 s, maze 13 cells (shortest 13), basket delivered.** 604: lost after a corner, touched an arena wall |
| e1 | level 4, field 602, first corner fix | failed: lost after a corner at 97.7 s |
| e2 | level 3, fields 604 and 605, first corner fix | 605 finished in 287 s and delivered, but touched a maze wall; 604 finished in 425 s, touched an arena wall at 53.5 s, the basket was still on the arm |
| e3 | levels 2 and 4, field 602, both corner fixes, GYRO_SCALE 0.9654 | level 2 finished in 256 s, maze shortest way, basket only partly in the zone and fell over; level 4 lost after gap 2 |
| e4 | level 4, field 602, both corner fixes | lost after gap 2 (same place as e1 and e3) |
| e5 | **final program**, levels 3 and 4, fields 602 to 604 | 0 of 6 passed. Level 4 field 602 now gets past gap 2 and reaches the finish (404.8 s, all 30 route cells, maze 13 = shortest), but touched a maze wall and did not find the drop branch. Level 3 field 602 finished in 321 s and delivered the basket fully, but touched a maze wall. Level 3 field 603: lost in the maze after the heading drifted 7 degrees. Level 3 field 604: gave up in the maze. Level 4 field 603: took the pick branch for "no station", lost. Level 4 field 604: did not find the maze entrance beside the roadblock |

| e6 | v6 without the last grid change (k1: scale learning on the line and in the maze), levels 3 and 4, fields 602 to 604 | 0 of 6 passed. Level 3 field 603 now **finishes and delivers the basket fully** (301.5 s, maze 13 = shortest; in e5 it got lost in the maze) but touched maze wall `maze_y3_1` once. Level 3 field 602: finish, delivered, maze 15 = shortest, touched `maze_y2_0` (same as e5). Level 3 field 604: in the maze a wall was seen where there was none ("no way left: forgetting the map", 182.9 s), then the robot pushed against maze walls (left wheel 72 % slip) and ran out of time in the maze (e5: gave up in the maze too). Level 4 field 602: out of time after touching arena wall 3 before the maze (e5: reached the finish). Level 4 field 603: touched maze wall `maze_y0_0` at 26 s and 69 s, then took the maze entrance for the pick-up station ("stop bar not seen, but the tape ended") and got lost after it. Level 4 field 604: lost before gap 1, touched the roadblock. Each Gazebo run draws its own gyro error, so one run per field says little |
| gm1, gm1b | **maze only** (`--parts M`), v6 FINAL code with `MAZE_SIDE = 1`, levels 3 and 4 fields 602 to 604, levels 2 and 3 fields 605 to 607 | **3 of 12 without a wall touch** (L4 602, L3 604, L2 606). 10 of 12 got through the maze. Touches: L3 603 `maze_x5_0`, L3 602 `maze_y2_0`, L4 603 `maze_x3_1`, L3 605 and L3 607 `maze_y1_0` (second cell), L2 607 `maze_x2_1`; L2 605 lost in the maze, L3 606 and L4 604 gave up (both entered the maze far beside the entrance cell: 130 to 234 mm) |
| gm0, gm0b | the same 12 mazes with `MAZE_SIDE = 0` | **0 of 12.** 11 of 12 through the maze, every one touched a wall at least once; L4 604 gave up |
| gh4, gh4b | `MAZE_SIDE = 1` and `MAZE_HEADING = 4` | 3 of 12 (L3 603, L3 604, L4 603); not better than gm1, not kept |
| gs1, gs1b | v6 FINAL with `GYRO_SCALE = 0.967` (what the maze learnt in gm1: 0.961 to 0.977 in every level 3 and 4 run, so the Gazebo gyro reads about 2 % more than the 0.9851 setting expects) | **5 of 12 without a wall touch** (L3 603, L3 604, L4 603, L2 606, L2 607), 11 of 12 through the maze. Entering a left maze branch the robot was 14 to 24 mm and 3 to 7 degrees off with 0.9851 (10 of 10 runs); with 0.967 only 4 to 7 mm and 1.3 degrees. L4 604 was lost on the line before the maze. **So most Gazebo maze touches come from the gyro scale: measure `GYRO_SCALE` on the robot.** |

So: **1 clean pass in 25 whole-mission Gazebo runs at levels 2 to 4** (e6 used the k1 code, not the final code; the final code was only run in Gazebo maze-only, rows gm1 / gm1b) (d3, level 3 field 603, older program). Several more reached the finish with a penalty.
The fast simulation is much more optimistic than Gazebo. The main causes found in the Gazebo logs:

1. **Gyro scale.** In r1 the program believed it turned 2 % more than it did. In the maze this adds up to 6 to 8 degrees
   and the robot drifts sideways into a wall. On the real robot this depends only on `GYRO_SCALE`: measure it.
2. **Corner taken for a branch** (levels 3 and 4): the robot probes, decides "a corner", but the sensors are still over
   the tape it came on, so the turn stopped after about 15 degrees. Two fixes were made (look 30 degrees first, then
   watch; and decide "corner" 20 mm before the junction, so it does not drive up to the arena wall). They did not
   break anything in the fast simulation (table 1).
4. **Back to the line after gap 2** (level 4 field 602, three times): the direction learnt on the 350 mm piece between
   the gaps was about 10 degrees wrong, so the robot passed the obstacle 300 mm beside the line, missed it with its 45
   degree return and then searched on the wrong side. Two fixes: a line direction is kept within `GRID_SLACK` (6
   degrees) of the grid of the start line, and a missed return goes on 180 mm the same way before trying the other
   side. In e5 this run got past gap 2 for the first time. The other e5 failures are in the maze and at the stations
   and are not fixed.
3. **Maze wall touches** of a few mm when the heading is off: −5 points each.

## 4. Automated test suite A to M (`robox_testing`, report `robox_testing/reports/20261221_202629/`)

A 17/17, B 9/9, C 2/2, D 3/3, E 2/3, F 35/35, G 35/35, H 35/35, I 34/35, J 28/29, K 27/29, L 26/35, M 28/38.
(Older program version of 21 December; see `documentation/testing.md` for what each letter tests.)

## 5. Not tested at all

- Anything on the real XRP: motors, encoders, gyro, IR sensors, ultrasonic sensor, servo, button, LED.
- The four arm angles in `settings.py` (guesses: find them with `arm_test.py`).
- `SONAR_AHEAD`, `CORNER`, `HOOK_BEHIND`, `SENSOR_AHEAD` (estimates: measure them on the robot).
- Memory use on the Pico itself.
- Lighting of the competition hall (the program learns the floor brightness at the start and slowly while driving).
