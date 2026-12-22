"""The four levels of difficulty.

Field sizes come from the rulebook. Everything about light, glare, noise, slip and battery is a GUESS made to
train the robot program, not a measurement of the real arena. Change it freely.

`settings` may name any setting in robot_description/config. A pair (low, high) is drawn from the seed.
The reading of the official white mat is unknown. The measured 0.8645 is a light grey floor, so levels 3 and 4
also use lighter floors: a program with fixed black and white values has to be calibrated again there.
"""
LEVELS = {
    1: {"name": "practice", "settings": {
        "line_sensor.noise": 0.001, "motor.gain_right": 1.0, "battery.used": 0.0}},
    2: {"name": "basic", "cells": (18, 30), "corners": (4, 10), "maze_steps": (4, 9), "loops": 0, "turned": False,
        "blocked_gaps": 0, "settings": {
            "line_sensor.noise": 0.002, "line_sensor.floor_uneven": 0.003, "motor.gain_right": 0.98,
            "battery.used": 0.05}},
    3: {"name": "competition", "cells": (22, 48), "corners": (6, 24), "maze_steps": (9, 16), "loops": 0, "turned": True,
        "blocked_gaps": 1, "settings": {
            "line_sensor.white": (0.78, 0.87), "line_sensor.noise": 0.003, "line_sensor.floor_uneven": 0.007,
            "line_sensor.glare_share": 0.05, "line_sensor.glare_loss": 0.3,
            "motor.gain_right": (0.93, 1.0), "battery.used": (0.1, 0.35), "imu.gyro_drift_dps": 0.02}},
    4: {"name": "extra hard", "cells": (28, 60), "corners": (12, 40), "maze_steps": (10, 24), "loops": 3, "turned": True,
        "blocked_gaps": 2, "settings": {
            "line_sensor.white": (0.865, 0.88), "line_sensor.black": (0.922, 0.932), "line_sensor.noise": 0.004,
            "line_sensor.floor_uneven": 0.010, "line_sensor.glare_share": 0.12, "line_sensor.glare_loss": 0.45,
            "wheel.friction_left": (0.25, 0.4), "wheel.slip_left": (0.5, 1.5), "wheel.friction_right": 0.7,
            "motor.gain_right": (0.90, 1.05), "motor.ripple": 0.05, "battery.used": (0.4, 0.65),
            "imu.gyro_drift_dps": 0.03, "ultrasonic.dropout": 0.04, "ultrasonic.false_echo": 0.01,
            "ultrasonic.noise_cm": 0.4}},
}
PIECES = ("line", "corner", "junction", "gap", "maze", "basket")          # level 1, one at a time
