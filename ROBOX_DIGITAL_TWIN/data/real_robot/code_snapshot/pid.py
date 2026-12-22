"""
ROBOX 2026 - Phase 5: Lightweight PID Controller (MicroPython compatible)
"""


class PID:
    def __init__(self, kp=0.0, ki=0.0, kd=0.0, out_min=-1.0, out_max=1.0, i_limit=0.5):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.out_min = out_min
        self.out_max = out_max
        self.i_limit = i_limit
        self._integral = 0.0
        self._prev_error = 0.0

    def reset(self):
        self._integral = 0.0
        self._prev_error = 0.0

    def update(self, error, dt_s):
        if dt_s <= 0:
            return 0.0
        self._integral += error * dt_s
        if self._integral > self.i_limit:
            self._integral = self.i_limit
        elif self._integral < -self.i_limit:
            self._integral = -self.i_limit
        deriv = (error - self._prev_error) / dt_s
        self._prev_error = error
        out = (self.kp * error) + (self.ki * self._integral) + (self.kd * deriv)
        if out > self.out_max:
            return self.out_max
        if out < self.out_min:
            return self.out_min
        return out
