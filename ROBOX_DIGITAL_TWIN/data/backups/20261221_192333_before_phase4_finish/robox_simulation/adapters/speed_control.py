"""XRPLib's PID and wheel speed controller, rewritten from its published behaviour.

Used by the Gazebo side (for /cmd_vel) and by the simulated EncodedMotor, so both act like the robot.
"""


class PID:
    def __init__(self, kp=1.0, ki=0.0, kd=0.0, min_output=0.0, max_output=1.0, max_derivative=None,
                 max_integral=None, tolerance=0.1, tolerance_count=1, integral_zone=None):
        self.kp, self.ki, self.kd = kp, ki, kd
        self.min_output, self.max_output, self.max_derivative = min_output, max_output, max_derivative
        self.max_integral, self.integral_zone = max_integral, integral_zone
        self.tolerance, self.tolerance_count = tolerance, tolerance_count
        self.clear_history()

    def clear_history(self):
        self.prev_error = self.prev_integral = self.prev_slope = self.prev_output = 0.0
        self.prev_time = None
        self.times = 0

    def update(self, error, now_ms):
        """now_ms: current time in ms (the real library reads its own clock)."""
        dt = 0.01 if self.prev_time is None else (now_ms - self.prev_time) / 1000
        self.prev_time = now_ms
        self.times = self.times + 1 if abs(error) < self.tolerance else 0
        if self.integral_zone is None or abs(error) <= self.integral_zone:
            integral = self.prev_integral + error * dt
            if self.max_integral is not None:
                integral = max(-self.max_integral, min(self.max_integral, integral))
        else:
            integral = 0.0
        if dt > 0:
            self.prev_slope = (error - self.prev_error) / dt
        out = self.kp * error + self.ki * integral + self.kd * self.prev_slope
        self.prev_error, self.prev_integral = error, integral
        out = max(self.min_output, min(self.max_output, out)) if out > 0 else \
            min(-self.min_output, max(-self.max_output, out))
        if self.max_derivative is not None:
            step = self.max_derivative * dt
            out = max(self.prev_output - step, min(self.prev_output + step, out))
        self.prev_output = out
        return out

    def is_done(self):
        return self.times >= self.tolerance_count


def voltage_scale(volts):
    return min(max(6.0 / max(volts, 3.5), 0.7), 1.6)


class SpeedControl:
    """Call update() every 20 ms with the wheel's encoder counts; returns the motor effort."""
    KS, KV = 0.12, 0.02
    PERIOD_MS = 20

    def __init__(self, counts_per_rev, scale=1.0, pid=None):
        self.per_rpm = counts_per_rev * self.PERIOD_MS / 60000        # counts per update for 1 rpm
        self.scale = scale
        self.pid = pid or PID(kp=0.1)
        self.target = None              # counts per update
        self.prev_rpm = 0.0
        self.prev = None
        self.speed = 0                  # counts in the last period

    def set_rpm(self, rpm):
        if not rpm:
            self.target, self.prev_rpm = None, 0.0
            self.pid.clear_history()
            return
        if rpm * self.prev_rpm < 0:
            self.pid.clear_history()
        self.prev_rpm = rpm
        self.target = rpm * self.per_rpm

    def update(self, counts, now_ms):
        self.speed = 0 if self.prev is None else counts - self.prev
        self.prev = counts
        if self.target is None:
            return None
        push = (self.KS if self.target > 0 else -self.KS) + self.KV * self.target
        effort = (push + self.pid.update(self.target - self.speed, now_ms)) * self.scale
        return max(-1.0, min(1.0, effort))
