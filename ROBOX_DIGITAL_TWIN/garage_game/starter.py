# Two sensors at the front, one each side of the line:
#   robot.left_ir, robot.right_ir   0.0 floor, 1.0 line
#   robot.drive(left, right)        motor power, -1 to 1
#   robot.time                      seconds since the start
#
# This code follows gentle curves, but a sharp one
# throws it off. Can you get it all the way round?

SPEED = 0.5   # how fast to drive
TURN = 0.2    # how hard to steer


def step(robot):
    # The game calls step() 50 times a second.

    # Above 0: the line is to the right.
    # Below 0: the line is to the left.
    error = robot.right_ir - robot.left_ir

    # To turn right, the left wheel goes faster.
    robot.drive(SPEED + TURN * error, SPEED - TURN * error)

    # Ideas to try:
    # 1. Change SPEED and TURN. What does a bigger
    #    TURN do?
    # 2. When both sensors read 0, error is 0 too, so
    #    the robot drives straight on. Could it remember
    #    which side it last saw the line on?
