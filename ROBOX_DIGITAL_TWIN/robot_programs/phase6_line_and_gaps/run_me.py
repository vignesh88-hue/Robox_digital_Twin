# Start this file on the robot, or in the simulation:
#   bash scripts/robot.sh run-code robot_programs/phase6_line_and_gaps/run_me.py
# Put the robot on the start of the line, wait two seconds without touching it, press the user button.
from XRPLib.defaults import board, imu, left_motor, rangefinder, reflectance, right_motor

import settings as S
from route_follower import RouteFollower

board.wait_for_button()
RouteFollower(left_motor, right_motor, imu, reflectance, rangefinder, board, S.RUN_SECONDS).run()
