"""Your LineFollowerV2 (data/real_robot/code_snapshot), connected the way it is on the robot.

    bash scripts/robot.sh follow [SECONDS]

It has no gap, maze or basket program, so on a full field it ends at the first gap at the latest.
"""
import os
import sys
import time

from XRPLib.defaults import board, drivetrain, left_motor, reflectance, right_motor

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "real_robot"))
from code_snapshot.line_follower_v2 import LineFollowerV2  # noqa: E402

MM_PER_TURN = 188.496           # 60 mm wheel
STATES = "FOLLOW", "PIVOT_SIDE", "SWEEP", "LOST"
seconds = float(sys.argv[1]) if len(sys.argv) > 1 else 60.0

follower = LineFollowerV2(reflectance.get_left, reflectance.get_right, drivetrain.set_effort,
                          lambda: (left_motor.get_position() * MM_PER_TURN, right_motor.get_position() * MM_PER_TURN))
board.wait_for_button()
begin = time.ticks_ms()
follower.run(lambda: time.ticks_diff(time.ticks_ms(), begin) > seconds * 1000)
print(f"LineFollowerV2 ended in state {STATES[follower.state]} after {time.ticks_diff(time.ticks_ms(), begin) / 1000:.1f} s")
