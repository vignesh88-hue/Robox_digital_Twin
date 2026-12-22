# Arena (Phase 5)

The competition field in four levels of difficulty, drawn from the rulebook, with a new layout for every field number.
You can run your own MicroPython program on it without changing the program.

![Level 3, field 1](images/arena_level3_field1.png)

Blue = start, black = 19 mm tape, yellow = obstacles in the two gaps, red = roadblock, green = basket at the pick zone,
the empty zone at the top = drop zone, black square = finish.

## Use it

Two Ubuntu terminals, both starting with `cd /mnt/d/RoboX/ROBOX_DIGITAL_TWIN`.

```bash
bash scripts/robot.sh arena 2          # terminal 1: open level 2. Leave it open, Ctrl+C closes it
bash scripts/robot.sh follow           # terminal 2: run your LineFollowerV2 and show how far it gets
bash scripts/robot.sh run-code FILE    # terminal 2: run any other robot program
bash scripts/robot.sh restart          # terminal 2: everything back to the start, without closing Gazebo
```

- `arena 3 17` opens field 17 of level 3. The same number always gives the same field.
- `arena 1 gap` opens one practice piece: `line`, `corner`, `junction`, `gap` or `maze`.
- `ROBOX_GUI=false bash scripts/robot.sh arena 2` runs without the window.
- `run-code` presses the user button for you. A referee prints how many route cells the robot has passed.
- A map of each field is in `competition_arena/generated/<name>/map.svg`. Open it in a browser.

The files in `generated` are for the simulator only. A robot program must not read them: it would not have the map
in the competition.

## The four levels

| | 1 Practice | 2 Basic | 3 Competition | 4 Extra hard |
|---|---|---|---|---|
| Field | one piece at a time | full field, short route | full field, longer route | longest route, many corners |
| Shortest way through the maze | small practice maze | 4 to 9 moves | 9 to 16 | 10 to 24, with loops |
| Obstacle leaves only one side free | no | no | in 1 gap | in both gaps |
| Floor reading (tape 0.938) | 0.865 | 0.865 | 0.78 to 0.87 | 0.865 to 0.88, tape 0.922 to 0.932 |
| Shiny tape patches | none | none | 5 % | 12 % |
| Battery used | 0 % | 5 % | 10 to 35 % | 40 to 65 % |
| Left wheel skid | as measured below | same | same | up to 3 times stronger |

Field sizes follow the rulebook. Everything about light, shine, noise, skid and battery is a **guess** meant to train the program.
It is all in `competition_arena/levels.py` and can be changed there.

## Changes to the robot in this phase

- **Line sensors** now use your readings: 0.8645 on the light grey floor, 0.9375 on black tape. The difference is only
  0.07. The official mat may read differently, so black and white values fixed in the program must be calibrated again there.
- **Left wheel** skids. While driving it loses 3.3 % of its movement, the right wheel almost nothing. The amount is a guess (`slip_left` in `robot_params.yaml`; 0 = none, 2 = about 12 %).
- **Ultrasonic sensor and gyro** use the offset, drift and scale error found in your data.

## Test results, 21 December 2026

| Test | Result | Report |
|---|---|---|
| `test-arena` | 44 of 44 | [report](../data/logs/arena_20261221_152358.md) |
| `test-sensors` | 56 of 56, three runs in a row | [report](../data/logs/sensors_20261221_152235.md) |
| `test` (robot model) | 18 of 18; rulebook size limits 1 of 4 met | [report](../data/logs/robot_model_20261221_152615.md) |
| `test-models` | 33 of 33 | |

`test-arena` made 180 fields and checked each against the rulebook with a separate program: none broke a rule. That
program also found all 8 faults planted on purpose.

Earlier today `test-sensors` failed now and then. Two causes were found:

- The reset check failed when Gazebo's answer got lost, although the reset had happened. It now looks at the clock.
- The motor checks changed from run to run because of the random motor torque. It is switched off in this test.

The skid is switched off there too, because it would hide the other motor checks. It has two checks of its own in
`test-arena`. So `test-sensors` tests the parts one by one, not the robot with all its faults together.

### Your LineFollowerV2

A PASS here means that it ran unchanged and was followed by the referee, **not** that it finished.

| Field | How far | What happened |
|---|---|---|
| Level 1, straight line | 5 of 8 cells in 15 s | still following when the time ended |
| Level 1, corners | 13 of 19 cells in 40 s | still following; run before the skid was set to its final strength |
| Level 2, field 1 | 1 of 19 cells | lost the line at the first gap |
| Level 3, field 1 | 3 of 21 cells | lost the line at the first gap |
| Level 4, field 1 | 0 to 2 of 36 cells | lost the line before the first gap |

Losing the line at a gap is expected: the program has no part yet for crossing one.
In some of your videos the real robot lost the line at the first corner, but the simulated one took its corners.
**The simulation may be easier than reality there.**

## Assumptions and what is not tested

- Your sample track was black tape on a light grey floor. The reading of the official white mat is unknown.
- Weight of the obstacles (0.5 kg) is a guess. They can be pushed over; maze walls and roadblock are fixed.
- The Gazebo window was not looked at in this phase; the tests ran without it. One map was checked by eye.
- Only field 1 of each level was driven in Gazebo. The other fields were checked against the rules only.
- Nobody has yet crossed a gap, solved the maze, carried the basket or finished a field in the simulation. Those are later phases.
- The servo angles from your notes (90, 45, 30, 90) differ from the simulated ones (0, 160, 120, 165). To be settled with the arm.
- Nothing was compared with the real robot by driving both on the same track.
