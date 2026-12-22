# Checks the robot and measures the numbers for settings.py. Open it in Thonny and press Run (F5), robot on the USB cable,
# battery switched ON. Each step says what to do; then press the USER BUTTON on the robot. All answers also go to check.txt.
import json
import math
import time

import settings as S
from route_follower import RouteFollower
from XRPLib.board import Board
from XRPLib.encoded_motor import EncodedMotor
from XRPLib.imu import IMU
from XRPLib.rangefinder import Rangefinder
from XRPLib.reflectance import Reflectance

board = Board.get_default_board()
left, right = EncodedMotor.get_default_encoded_motor(1), EncodedMotor.get_default_encoded_motor(2)
imu, sonar, lines = IMU.get_default_imu(), Rangefinder.get_default_rangefinder(), Reflectance.get_default_reflectance()
file = open("check.txt", "w")
bad = 0
got = {}                                  # for data/calibration/measurements.json on the computer


def say(text, ok=True):
    global bad
    bad += not ok
    text = ("" if ok else "PROBLEM: ") + text
    print(text)
    file.write(text + "\n")
    file.flush()


def step(text):
    print("\n>> " + text + " Then press the user button.")
    board.led_on()
    while not board.is_button_pressed():
        time.sleep_ms(20)
    while board.is_button_pressed():
        time.sleep_ms(20)
    board.led_off()
    time.sleep_ms(700)


def look(ms=600):
    """Average of both line sensors."""
    a = b = 0.0
    n = ms // 5
    for _ in range(n):
        a += lines.get_left()
        b += lines.get_right()
        time.sleep_ms(5)
    return a / n, b / n


def main():
    volts = board.get_battery_voltage()
    got["battery_v"] = round(volts, 2)
    say("battery %.2f V" % volts, volts > 5.0)
    say("motion sensor " + ("found" if imu.is_connected() else "not found"), imu.is_connected())

    step("1. LIFT the robot, wheels in the air.")
    for motor, name in ((left, "left"), (right, "right")):
        before = motor.get_position()
        motor.set_effort(0.4)
        time.sleep_ms(800)
        motor.set_effort(0)
        turned = motor.get_position() - before
        time.sleep_ms(300)
        say("%s wheel turned %.2f; it must turn FORWARD" % (name, turned), turned > 0.3)

    step("2. Put both line sensors on the bare floor.")
    floor = look()
    step("3. Put both line sensors on black: across the tape, or on the finish square.")
    tape = look()
    got["line"] = {"floor": [round(v, 4) for v in floor], "tape": [round(v, 4) for v in tape]}
    for i, name in ((0, "left"), (1, "right")):
        say("%s line sensor: floor %.3f, black %.3f, difference %.3f" % (name, floor[i], tape[i], tape[i] - floor[i]), tape[i] - floor[i] > 0.03)

    step("4. Hold a flat box 200 mm in front of the ultrasonic sensor.")
    echoes = []
    for _ in range(9):
        echoes.append(sonar.distance() * 10 - S.SONAR_OFFSET)
        time.sleep_ms(60)
    middle = sorted(echoes)[4]
    got["ultrasonic"] = [[200.0, round(middle + S.SONAR_OFFSET, 1)]]
    say("sonar says %.0f mm (should be 200)" % middle, 170 < middle < 230)

    step("5. Put the robot on the floor beside a straight edge and leave it still.")
    imu.calibrate(1)
    before = imu.get_yaw()
    time.sleep_ms(3000)
    drift = (imu.get_yaw() - before) / 3
    got["gyro_drift_deg_per_s"] = round(drift, 3)
    say("gyro drift %.3f degrees per second" % drift, abs(drift) < 0.2)
    before = imu.get_yaw()
    step("6. Turn the robot BY HAND one full turn to the LEFT, slowly, back to the same edge.")
    turned = imu.get_yaw() - before
    got["turn"] = {"true_deg": 360.0, "gyro_raw_deg": round(turned, 2)}
    say("one full turn reads %.1f; GYRO_SCALE = %.4f (now %.4f)" % (turned, 360 / turned if turned else 0, S.GYRO_SCALE), 340 < turned < 385)

    step("7. Free floor 700 mm ahead. Mark where the robot stands. It will drive 500 mm.")
    imu.calibrate(1)
    robot = RouteFollower(left, right, imu, lines, sonar, None)
    robot.button = None
    l0, r0 = left.get_position(), right.get_position()
    robot.go(500, robot.h)
    robot.stop()
    say("measure how far it went. MM_PER_COUNT_WHEEL = %.1f * measured / %.0f" % (S.MM_PER_COUNT_WHEEL, robot.x))
    say("left wheel turned %.3f, right wheel %.3f (more on the left = it skids)" % (left.get_position() - l0, right.get_position() - r0))
    got["straight"] = {"encoder_mm": round(robot.x, 1), "left_mm": round((left.get_position() - l0) * S.MM_PER_COUNT_WHEEL, 1),
                       "right_mm": round((right.get_position() - r0) * S.MM_PER_COUNT_WHEEL, 1)}
    say("one round of the program takes %.1f ms" % (time.ticks_diff(robot.last, robot.begin) / max(1, robot.rounds)))

    step("8. Free space around the robot. It turns 90 degrees left and back.")
    robot = RouteFollower(left, right, imu, lines, sonar, None)
    robot.button = None
    robot.turn(robot.h + 90)
    robot.stop()
    time.sleep_ms(1500)
    robot.turn(robot.h)
    robot.stop()
    say("it stands %.1f degrees beside its start, by its own gyro" % (robot.th - robot.h), abs(robot.th - robot.h) < 5)
    say("CHECK DONE, %d problems" % bad)
    say("For data/calibration/measurements.json (add ruler_mm, what you measured, to straight): %s" % json.dumps(got))


try:
    main()
finally:
    left.set_effort(0)
    right.set_effort(0)
    file.close()
