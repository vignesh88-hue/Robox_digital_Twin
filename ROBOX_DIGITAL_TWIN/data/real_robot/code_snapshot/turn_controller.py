"""
ROBOX 2026 - Phase 5: Gyro-Assisted Motion & Turn Controller
Uses verified calibration values from data/calibration.json:
- left_deadband = 0.10, right_deadband = 0.12
- counts_per_rev = 580.5, wheel_diameter_mm = 73.99
- turn_right_sign = -1, gyro_z_scale = 0.9851
"""

import time
from .pid import PID
from .odometry import Odometry


def _clamp(val, lo, hi):
    return lo if val < lo else hi if val > hi else val


def _apply_deadband(effort, deadband):
    if abs(effort) < 0.01:
        return 0.0
    if effort > 0:
        return _clamp(deadband + effort * (1.0 - deadband), -1.0, 1.0)
    return _clamp(-deadband + effort * (1.0 - deadband), -1.0, 1.0)


class MotionController:
    def __init__(self, left_motor, right_motor, imu, cal):
        self.left = left_motor
        self.right = right_motor
        self.imu = imu
        self.left_db = cal["motors"]["left_deadband"]
        self.right_db = cal["motors"]["right_deadband"]
        self.turn_right_sign = cal["imu"]["turn_right_sign"]
        self.gyro_scale = cal["imu"]["gyro_z_scale"]
        enc = cal["encoders"]
        self.odo = Odometry(
            wheel_diameter_mm=enc["wheel_diameter_mm"],
            counts_per_rev=enc["counts_per_rev"],
            wheel_separation_mm=enc["wheel_separation_mm"],
        )
        self.heading_pid = PID(kp=0.025, ki=0.0, kd=0.004, out_min=-0.35, out_max=0.35)
        self.turn_pid = PID(kp=0.018, ki=0.0, kd=0.003, out_min=-0.55, out_max=0.55)

    def stop(self):
        self.left.set_effort(0)
        self.right.set_effort(0)

    def set_drive(self, left_effort, right_effort):
        self.left.set_effort(_apply_deadband(left_effort, self.left_db))
        self.right.set_effort(_apply_deadband(right_effort, self.right_db))

    def get_heading_deg(self):
        # Returns positive degrees for CLOCKWISE (right) turns.
        return self.imu.get_yaw() * self.turn_right_sign * self.gyro_scale

    def drive_distance(self, target_mm, base_effort=0.35, timeout_ms=8000):
        direction = 1.0 if target_mm >= 0 else -1.0
        goal_mm = abs(target_mm)
        self.left.reset_encoder_position()
        self.right.reset_encoder_position()
        self.imu.reset_yaw()
        self.heading_pid.reset()

        t_start = time.ticks_ms()
        t_prev = t_start
        try:
            while time.ticks_diff(time.ticks_ms(), t_start) < timeout_ms:
                now = time.ticks_ms()
                dt_s = max(time.ticks_diff(now, t_prev), 1) / 1000.0
                t_prev = now

                lc = self.left.get_position_counts()
                rc = self.right.get_position_counts()
                # Use abs() on each wheel so opposite encoder signs never cancel to ~0
                traveled = self.odo.average_distance_mm(abs(lc), abs(rc))
                if traveled >= goal_mm:
                    break

                # Slow down smoothly in the last 50 mm
                rem = goal_mm - traveled
                spd = base_effort if rem > 50.0 else max(0.18, base_effort * (rem / 50.0))

                # Keep heading = 0 deg
                err_deg = 0.0 - self.get_heading_deg()
                corr = self.heading_pid.update(err_deg, dt_s)
                self.set_drive(direction * spd + corr, direction * spd - corr)
                time.sleep_ms(15)
        finally:
            self.stop()

    def turn_angle(self, deg_cw, tol_deg=2.0, timeout_ms=5000):
        """Positive deg_cw turns CLOCKWISE (right); negative turns CCW (left)."""
        self.imu.reset_yaw()
        self.turn_pid.reset()
        t_start = time.ticks_ms()
        t_prev = t_start
        settled = 0
        try:
            while time.ticks_diff(time.ticks_ms(), t_start) < timeout_ms:
                now = time.ticks_ms()
                dt_s = max(time.ticks_diff(now, t_prev), 1) / 1000.0
                t_prev = now

                err = deg_cw - self.get_heading_deg()
                if abs(err) <= tol_deg:
                    self.stop()
                    settled += 1
                    if settled >= 4:
                        break
                else:
                    settled = 0
                    u = self.turn_pid.update(err, dt_s)
                    self.set_drive(u, -u)
                time.sleep_ms(15)
        finally:
            self.stop()
