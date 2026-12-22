# COMPETITION ROBOT. Everything you may have to change. mm, degrees, seconds, effort 0 to 1.
# After a change: save this file on the robot, then switch the robot off and on.

# ---- your robot ----
MM_PER_COUNT_WHEEL = 184.7     # mm per wheel turn that XRPLib reports, from your 250 mm tests (232.44 mm * 585 / 736.11)
WHEEL_TRACK = 149.98           # left wheel to right wheel, measured by you
GYRO_SCALE = 0.9851            # your 90 degree turn read 91.36
GOOD_WHEEL = "right"           # the wheel that does NOT skid: "right", "left" or "both"
SENSOR_AHEAD = 70.0            # wheel axle to line sensors
SENSORS_APART = 22.0           # middle of the left line sensor to middle of the right one
SONAR_OFFSET = 6.9             # the sonar reads this much too far
DEADBAND_L, DEADBAND_R = 0.10, 0.12     # your deadband test
SPEED_AT_FULL = 850.0          # mm/s that a wheel gains from dead band to full effort

# ---- how fast ----
RUN_SECONDS = 300              # then the robot stops by itself: after 5 minutes every 2 s cost a point
SPEED = 160.0                  # on the line and in the gap
SLOW = 90.0                    # after a turn and near something
TURN_RATE = 130.0              # degrees per second
LOOP_MS = 10                   # senses and motors are handled this often

# ---- line ----
SEEN = 0.30                    # 0 = floor, 1 = tape; above this a sensor sees tape
END_AFTER = 35.0               # this far without tape = the line has ended
FINISH_AFTER = 35.0            # both sensors on black this far = finish square (a side branch is 19 mm)
STOP_AT = 115.0                # tape under the robot and something this near to the sonar = roadblock. Not more: at a
                               # corner beside the arena wall the sonar gets as near as 121 mm
STAND_OFF = 180.0              # then back to here; the robot's front is 31 mm ahead of the sonar (rulebook: 100 to 300)

# ---- gap: 700 mm without tape, obstacle 120 x 120 within 100 mm of the middle ----
SIDE_STEP = 200.0              # how far to the side: half obstacle 60 + half robot 95 + 45 spare
PASS_UNTIL = 600.0             # drive beside the obstacle until here, seen from the start of the gap

SPIN_CHECK = 0                 # 1 = one whole turn on the spot at the start (needs 18 cm free all around): the start line tells the gyro what 360 degrees are
GRID_SLACK = 6.0               # degrees: the direction of a line is kept this near to the grid of the start line
START_NODE = 60.0              # at the start the wheel axle stands this far behind the beginning of the line; 0 = you started elsewhere

# ---- maze ----
MAZE_SECONDS = 420             # in the maze it may go on until here: the exit is worth more than the time costs
CELL = 350.0                   # rulebook
WALL_FACE = 171.0              # middle of a maze cell to the face of its wall
SONAR_AHEAD = 115.0            # wheel axle to the front of the sonar. Measure it!
CORNER = 174.0                 # wheel axle to the front corner of the robot, straight across. Measure it!
MAZE_SPEED = 170.0
MAZE_SCALE = 0.02               # how wrong the gyro's scale may still be in the maze; 0 = do not learn it there
MAZE_HEADING = 2.0             # degrees: how wrong the direction may be when the robot enters the maze
MAZE_SIDE = 1.0                # 1 = a heading error found at a wall also moves the robot's idea of where it is sideways; 0 = not

# ---- basket. Run arm_test.py first: it finds the four angles. ----
BASKET = 0                     # 0 = leave the basket alone, 1 = pick it up and deliver it
SERVO = 1                      # plug of the servo on the board: 1 or 2
ARM_STOW = 120.0               # servo angles: driving without basket
ARM_PICK = 165.0               # hook low enough to slip through the handle
ARM_CARRY = 120.0              # basket hangs about 15 mm above the floor
ARM_RELEASE = 165.0            # basket stands on the floor and the hook is free of the handle
HOOK_BEHIND = 106.5            # wheel axle back to the middle of the hook when it stands at ARM_PICK
PRACTICE = 0                   # 1 = deliver at the very next branch, to practise without a maze
