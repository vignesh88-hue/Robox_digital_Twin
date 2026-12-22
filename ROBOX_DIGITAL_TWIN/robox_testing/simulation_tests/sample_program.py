# Written as for the real robot (MicroPython and XRPLib). test_arena.py runs it to test the program runner.
import time
from machine import ADC, Pin
from micropython import const
from XRPLib.board import Board
from XRPLib.defaults import *
from XRPLib.differential_drive import DifferentialDrive
from XRPLib.encoded_motor import EncodedMotor
from XRPLib.pid import PID
from XRPLib.timeout import Timeout

SPEED = const(15)
assert DifferentialDrive.get_default_differential_drive() is drivetrain
assert EncodedMotor.get_default_encoded_motor(index=1) is left_motor
Board.get_default_board().wait_for_button()
assert abs(ADC(Pin("LINE_L")).read_u16() / 65535 - reflectance.get_left()) < 0.05
pid = PID(kp=0.1, max_output=0.3)
assert 0 < pid.update(1.0) <= 0.3

start, limit = time.ticks_ms(), Timeout(2)
drivetrain.set_speed(SPEED, SPEED)
while not limit.is_done():
    time.sleep_ms(20)
drivetrain.stop()
waited = time.ticks_diff(time.ticks_ms(), start)
assert 1950 < waited < 2200, waited
assert left_motor.get_position() > 0.5 and imu.get_yaw() is not None and rangefinder.distance() > 0
print("SAMPLE OK")
