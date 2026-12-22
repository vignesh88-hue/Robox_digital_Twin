"""
ROBOX 2026 - Phase 6: Two-IR-Sensor PD Line Follower
Uses measured calibration values from data/calibration.json:
  left_white=0.868, left_black=0.938, right_white=0.861, right_black=0.937
  left_threshold=0.903, right_threshold=0.899, black_is_higher=True
"""

from .pid import PID


def _clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


class LineFollower:
    def __init__(self, ir, motion, cal, kp=0.48, kd=0.06):
        self.ir = ir
        self.motion = motion
        cfg = cal["ir"]
        self.l_white = cfg["left_white"]
        self.l_black = cfg["left_black"]
        self.r_white = cfg["right_white"]
        self.r_black = cfg["right_black"]
        self.black_is_higher = cfg["black_is_higher"]
        self.l_span = max(abs(self.l_black - self.l_white), 0.01)
        self.r_span = max(abs(self.r_black - self.r_white), 0.01)
        self.on_black_level = 0.55  # normalized 0.0 (white) -> 1.0 (black)
        self.pid = PID(kp=kp, ki=0.0, kd=kd, out_min=-0.65, out_max=0.65)
        self.last_error = 0.0

    def reset(self):
        self.pid.reset()
        self.last_error = 0.0

    def read_normalized(self):
        """Returns (left_norm, right_norm) where 0.0 = white, 1.0 = black."""
        raw_l = self.ir.get_left()
        raw_r = self.ir.get_right()
        if self.black_is_higher:
            nl = (raw_l - self.l_white) / self.l_span
            nr = (raw_r - self.r_white) / self.r_span
        else:
            nl = (self.l_white - raw_l) / self.l_span
            nr = (self.r_white - raw_r) / self.r_span
        return _clamp(nl, -0.2, 1.2), _clamp(nr, -0.2, 1.2)

    def classify(self, nl, nr):
        lb = nl >= self.on_black_level
        rb = nr >= self.on_black_level
        if lb and rb:
            return "BOTH_BLACK"
        if lb:
            return "LEFT_BLACK"
        if rb:
            return "RIGHT_BLACK"
        return "BOTH_WHITE"

    def step(self, base_effort=0.28, dt_s=0.02):
        """One non-blocking PD line-following step. Returns (state, error)."""
        nl, nr = self.read_normalized()
        state = self.classify(nl, nr)

        # Positive error = black line under LEFT sensor -> steer left
        error = nl - nr
        if state == "BOTH_WHITE":
            # Sharp 90-deg corner recovery: pivot in place toward last seen side
            if self.last_error > 0.05:
                self.motion.set_drive(-0.26, 0.26)
                return state, 1.0
            elif self.last_error < -0.05:
                self.motion.set_drive(0.26, -0.26)
                return state, -1.0
        else:
            self.last_error = error

        corr = self.pid.update(error, dt_s)
        left_cmd = _clamp(base_effort - corr, -0.65, 0.65)
        right_cmd = _clamp(base_effort + corr, -0.65, 0.65)
        self.motion.set_drive(left_cmd, right_cmd)
        return state, error
