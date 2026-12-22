# ROBOX 2026 competition robot. Starts by itself when the robot is switched on.
#   LED blinks slowly  = ready, waiting for the user button
#   press and let go   = the robot measures its gyro for about 2 s (do not touch it), then drives
#   press for 2 s or longer = go on at the last checkpoint after a restart (it still knows about basket and maze)
#   press while driving = stop at once, ready for the next start (for a restart: put it on the line, press again)
#   LED blinks fast    = something is wrong, the text is in Thonny's shell and in the file error.txt
# The devices are made one by one, without XRPLib.defaults: that would load the web server (no wireless allowed).
import gc
import sys
import time

import settings as S
from route_follower import Stopped
from mission import Mission                                      # first of all, while the memory is still empty

gc.collect()
from XRPLib.board import Board
from XRPLib.encoded_motor import EncodedMotor

board = Board.get_default_board()
left = EncodedMotor.get_default_encoded_motor(1)
right = EncodedMotor.get_default_encoded_motor(2)


def stop():
    left.set_effort(0)
    right.set_effort(0)


def radio_off():
    """WiFi and Bluetooth are off unless a program starts them. This makes sure."""
    try:
        import network
        for kind in (network.STA_IF, network.AP_IF):
            network.WLAN(kind).active(False)
    except Exception as e:
        print("WiFi:", e)
    try:
        import bluetooth
        bluetooth.BLE().active(False)
    except Exception as e:
        print("Bluetooth:", e)


def wait_for_press(ms):
    """LED on and off every ms until the button has been pressed and let go."""
    count = 0
    while not board.is_button_pressed():
        (board.led_on if (count * 20 // ms) % 2 == 0 else board.led_off)()
        time.sleep_ms(20)
        count += 1
    board.led_off()
    count = 0
    while board.is_button_pressed():
        time.sleep_ms(20)
        count += 1
    return count >= 90


def measure_gyro(imu):
    """Standing still, the gyro must read zero. Repeated when somebody still touches the robot."""
    for _ in range(3):
        time.sleep_ms(400)
        imu.calibrate(1)
        before = imu.get_yaw()
        time.sleep_ms(300)
        if abs(imu.get_yaw() - before) < 0.15:
            return
    print("the robot was not still while the gyro was measured")


def main():
    stop()
    print("STATE POWER_ON")
    radio_off()
    from XRPLib.imu import IMU
    from XRPLib.rangefinder import Rangefinder
    from XRPLib.reflectance import Reflectance

    imu = IMU.get_default_imu()
    sonar = Rangefinder.get_default_rangefinder()
    sonar.timeout_us = 12000                # nothing nearer than 2 m: do not wait longer
    lines = Reflectance.get_default_reflectance()
    servo = None
    if S.BASKET:
        from XRPLib.servo import Servo
        servo = Servo.get_default_servo(S.SERVO)
        servo.set_angle(S.ARM_STOW)
        Mission.memory["arm"] = S.ARM_STOW
    while True:
        gc.collect()
        print("READY, battery %.1f V, free memory %d. Press the user button." % (board.get_battery_voltage(), gc.mem_free() if hasattr(gc, "mem_free") else 0))
        print("STATE WAIT_FOR_START")
        resume = wait_for_press(600)
        try:
            measure_gyro(imu)
            Mission(left, right, imu, lines, sonar, board, S.RUN_SECONDS, servo=servo).run(resume)
        except Stopped:
            print("stopped with the button")
            while board.is_button_pressed():
                time.sleep_ms(20)
        finally:
            stop()


try:
    main()
except KeyboardInterrupt:
    stop()
except Exception as e:
    stop()
    sys.print_exception(e)
    with open("error.txt", "w") as f:
        sys.print_exception(e, f)
    while True:
        board.led_on()
        time.sleep_ms(100)
        board.led_off()
        time.sleep_ms(100)
