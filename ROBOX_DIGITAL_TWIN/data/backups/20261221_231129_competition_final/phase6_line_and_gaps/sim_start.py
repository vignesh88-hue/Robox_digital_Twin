"""Starts a robot program in the simulation for try_fields.py. Not for the robot.

    sim_start.py START_FILE
Two things of the real robot that the simulated one lacks can be added with the environment variable TRY_ROBOT:
  yaw=1.01513    the gyro reads this much too far        sonar_ms=30    every sonar reading takes this much longer
Any name of settings.py can be changed there as well: SENSOR_AHEAD=80
"""
import os
import runpy
import sys

from XRPLib.imu import IMU
from XRPLib.rangefinder import Rangefinder

sys.dont_write_bytecode = True
start = os.path.abspath(sys.argv[1])
sys.path.insert(0, os.path.dirname(start))
import settings  # noqa: E402

extra = dict(item.split("=") for item in os.environ.get("TRY_ROBOT", "").split())
imu, sonar = IMU.get_default_imu(), Rangefinder.get_default_rangefinder()
yaw, distance, factor, wait = imu.get_yaw, sonar.distance, float(extra.pop("yaw", 1)), int(extra.pop("sonar_ms", 0))
imu.get_yaw = lambda: yaw() * factor


def slow_distance():
    cm = distance()
    if wait:
        import time
        time.sleep_ms(wait)
    return cm


sonar.distance = slow_distance
for name, value in extra.items():
    old = getattr(settings, name)
    setattr(settings, name, type(old)(value))
runpy.run_path(start, run_name="__main__")
