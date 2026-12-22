# Everything you may have to change for the real robot. mm, degrees, seconds, effort 0 to 1.

# ---- your robot ----
MM_PER_COUNT_WHEEL = 188.5     # mm per wheel turn that XRPLib reports. Simulation 188.5 (60 mm wheel).
                               # Your 250 mm tests on the real robot gave 184.7 (232.44 mm * 585 / 736.11).
WHEEL_TRACK = 155.0            # left wheel to right wheel. You measured 149.98 on the real robot
GYRO_SCALE = 1.0               # real robot: 0.9851 (your 90 degree test read 91.36)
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
