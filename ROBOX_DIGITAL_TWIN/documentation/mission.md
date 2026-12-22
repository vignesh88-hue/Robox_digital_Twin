# Mission: roadblock, basket and the state machine (phases 7, 8 and 10)

Program: `robot_programs/competition_robot_full/` (`main.py`, `route_follower.py`, `maze.py`, `mission.py`, `settings.py`,
plus `check_robot.py` and `arm_test.py` for the real robot). It runs unchanged in the simulations and as MicroPython on the XRP.
The robot uses only its own sensors: two line sensors, the ultrasonic sensor, gyro, wheel encoders, the user button.
Nothing from Gazebo (no true position, no camera) reaches the program.

Older, simpler versions stay as they were: `competition_robot/` (line, gaps, roadblock; phase 6, the safe fallback)
and `competition_robot_maze/`.

## Phase 7: gaps and roadblock

* **Gap.** The line ends (35 mm without tape). The sonar looks for the obstacle; the robot steps 200 mm to the side that is
  free, drives past the obstacle to 600 mm from the start of the gap, comes back and looks for the tape (`route_follower.cross`).
* **Roadblock.** Tape under the robot and the sonar reads 115 mm or less: stop, back off to 180 mm (sonar reading; the robot's
  front is then about 150 mm from the block; rulebook: 100 to 300 mm), LED on for 1.5 s, then back along the line to the last
  side branch before the roadblock, which is the maze entrance (`maze.confirm`, `mission.find_entrance`).
* **False positive** (it stops although there is no roadblock): only possible with something within 115 mm in front of the
  sonar while the robot is on tape. An arena wall at a corner comes as near as 121 mm: that is why STOP_AT is 115 and not more.
  The middle value of the last three sonar readings must be below 115 mm, so a single false echo does not stop it. If the robot finds no maze branch behind a false roadblock it says
  `maze entrance not found` and stops (the team then restarts at the last checkpoint).
* **False negative** (it does not stop): a lost echo reads "nothing there"; one lost reading of three does not matter. As soon as
  something is nearer than 260 mm the robot slows down and pings every 60 ms instead of 150 ms. Not tested with a real roadblock.

Tested: the automated tests (group I, see [testing.md](testing.md)) measure in every simulated mission how far the front of
the robot stops from the roadblock and how long the LED is on.

## Phase 8: the basket (one servo)

The arm sits at the back of the robot, so the robot **backs** into the station branch (`mission.station`):

| Step | Pick-up | Delivery |
|---|---|---|
| approach | the first side branch of the route is the pick station (rulebook); turn in two steps so no corner reaches the arena wall | the first side branch behind the maze |
| align | back in along the branch tape; the left line sensor rides on the edge of the tape | same |
| engage / lower | arm to ARM_PICK when 95 mm deep; the stop bar (175 mm) fixes the distance exactly; stop with the hook in the handle (HOOK_BEHIND) | arm stays at carry until the basket stands over the zone |
| lift / release | arm to ARM_CARRY, slowly | arm to ARM_RELEASE, then drive 60 mm forward so the hook slides out, arm to ARM_STOW |
| confirm | there is no sensor that can feel the basket: the program counts it as picked up when the station was found (stop bar seen and the tape ended where it should) | same |

Failure cases and what the program does:

| Case | What happens |
|---|---|
| incorrect alignment | the robot steers on the branch tape until the end; the fast simulation counts a pick-up only within 9 mm and 12 degrees of the handle |
| missed handle | not detectable (no sensor). The robot drives on with an empty hook and still delivers "nothing"; the rest of the mission is not affected. Tested with HOOK_BEHIND 20 mm wrong (group J fault test) |
| basket slips | the carry angle holds the basket about 15 mm above the floor (model estimate); a falling basket is not noticed |
| collision | a station 350 mm from the line is reached backwards; front corners are kept away from the arena wall (AHEAD = 24 mm before turning) |
| wrong release position | release only at a branch whose tape and stop bar match a station; a branch with a double bar (maze) is refused |
| branch is not a station | `bar at ... mm: this is the maze` or `no tape`: the arm goes back to stow and the robot returns to the line |

**The real arm angles are unknown.** The team reported servo positions stow 90, pickup 45, carry 30, release 90, but not which
way the arm moves or whether it works at the front or the back. The program's angles (120/165/120/165) come from the model.
Before using `BASKET = 1`, run `arm_test.py` on the robot (it finds the four angles) and measure HOOK_BEHIND with a ruler.
The settings ship with `BASKET = 0` (the robot leaves the basket alone and does everything else).

## Phase 10: the state machine and the progress monitor

Every change of state is printed as `STATE <NAME>` (Thonny's shell on the robot, the log in the simulation, the dashboard's
mission panel). All 22 states of the specification exist:

```
POWER_ON > SELF_TEST > WAIT_FOR_START > LINE_FOLLOWING
  > PICKUP_STATION (a side branch: is it the station?) > BASKET_PICKUP > BASKET_CARRYING
  > GAP_DETECTION > GAP_NAVIGATION > LINE_FOLLOWING ...
  > ROADBLOCK_DETECTION > ROADBLOCK_CONFIRMATION > RETURN_TO_MAZE > MAZE_ENTRANCE
  > MAZE_MAPPING <> MAZE_SOLVING > MAZE_EXIT > LINE_REACQUISITION
  > DROP_STATION > BASKET_DELIVERY > ... > FINISH_DETECTION > MISSION_COMPLETE
any state > ERROR_RECOVERY (lost line, no maze entrance, time over); the user button stops the robot at once
```

Restarts (rulebook: up to 3, at the last checkpoint): hold the user button 2 s or longer at the start. The program keeps in
memory what is done (basket picked or delivered, maze passed, which side the maze lies) and goes on from there.

Run time: the robot stops by itself after RUN_SECONDS (300 s, the par time). In the maze it may go on until MAZE_SECONDS
(420 s) and with a basket on the arm until 430 s, because leaving the maze (60 + 40 points) and delivering (40) earn more
than the time costs (1 point per 2 s).

## Settings that matter most on the real robot

See `robot_programs/competition_robot_full/settings.py`; every line says what it does. Measure with a ruler: SENSOR_AHEAD,
SONAR_AHEAD, CORNER, HOOK_BEHIND. Measure with `check_robot.py`: GYRO_SCALE, MM_PER_COUNT_WHEEL, SONAR_OFFSET, line sensors.
Then `python3 robox_hardware/calibration_transfer.py` (see [hardware_integration.md](hardware_integration.md)).
