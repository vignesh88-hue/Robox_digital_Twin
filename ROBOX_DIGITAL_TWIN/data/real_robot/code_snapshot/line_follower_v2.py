# line_follower_v2.py - ROBOX 2026, XRP (RP2040) MicroPython
# Two-sensor PD line follower with corner state machine (FOLLOW / PIVOT_SIDE / SWEEP / LOST).
# Wired without XRPLib.defaults so no webserver/phew/BLE is loaded (Rule 18).

import math
import time

# ---------------- tuning (from video analysis) ----------------
KP = 0.30
KI = 0.0
KD = 0.008          # effort per (error/second)
D_ALPHA = 0.35      # low-pass on derivative
IR_ALPHA = 0.50     # EMA on normalized IR
OUT_LIM = 0.40

BASE = 0.28         # straight-line effort (before deadband comp)
BASE_CURVE = 0.18   # effort when |error| ~ 1

BLACK_ON = 0.60     # hysteresis upper threshold
BLACK_OFF = 0.35    # hysteresis lower threshold
SIDE_E = 0.35       # |error| threshold to latch corner side
SIDE_MEM_MM = 60.0
WHITE_CONFIRM = 3   # consecutive both-white loops before corner recovery

PIVOT = 0.30
PIVOT_MAX_DEG = 110
SWEEP_MAX_DEG = 220
REACQ_SLOW_MS = 200

DB_L, DB_R = 0.10, 0.12
DEADBAND_COMP = True

LOOP_MS = 20
WHEEL_SEP_MM = 149.98

# Measured IR calibration
WHITE_L, WHITE_R = 0.868, 0.861
BLACK_L, BLACK_R = 0.938, 0.937

FOLLOW, PIVOT_SIDE, SWEEP, LOST = 0, 1, 2, 3


def _clamp(x, lo, hi):
    return lo if x < lo else hi if x > hi else x


def _comp(u, db):
    if not DEADBAND_COMP:
        return u
    if abs(u) < 0.02:
        return 0.0
    return math.copysign(db + (1.0 - db) * abs(u), u)


class LineFollowerV2:
    def __init__(self, read_raw_l, read_raw_r, set_effort, get_enc_mm):
        self.read_l, self.read_r = read_raw_l, read_raw_r
        self.set_effort = set_effort
        self.get_enc_mm = get_enc_mm
        self.reset()

    def reset(self):
        self.nl = self.nr = 0.5
        self.e_prev = 0.0
        self.d_f = 0.0
        self.i_acc = 0.0
        self.state = FOLLOW
        self.side = 0            # +1 line went left, -1 right, 0 unknown
        self.side_at_mm = -1e9
        self.white_cnt = 0
        self.slow_until = 0
        self.turn_start = None
        self.turn_dir = 0

    def _read(self):
        rl = (self.read_l() - WHITE_L) / (BLACK_L - WHITE_L)
        rr = (self.read_r() - WHITE_R) / (BLACK_R - WHITE_R)
        self.nl += IR_ALPHA * (_clamp(rl, 0.0, 1.0) - self.nl)
        self.nr += IR_ALPHA * (_clamp(rr, 0.0, 1.0) - self.nr)
        return self.nl, self.nr

    def _drive(self, l, r):
        self.set_effort(_comp(l, DB_L), _comp(r, DB_R))

    def _dist(self):
        l, r = self.get_enc_mm()
        return 0.5 * (abs(l) + abs(r))

    def _turned_deg(self):
        l, r = self.get_enc_mm()
        l0, r0 = self.turn_start
        arc = 0.5 * (abs(l - l0) + abs(r - r0))
        return arc / (WHEEL_SEP_MM / 2.0) * 180.0 / math.pi

    def _start_turn(self, direction):
        self.turn_dir = direction
        self.turn_start = self.get_enc_mm()
        self._drive(-PIVOT * direction, PIVOT * direction)  # +1 = pivot left

    def _back_to_follow(self, nl, nr):
        self.state = FOLLOW
        self.e_prev = nl - nr
        self.d_f = 0.0
        self.i_acc = 0.0
        self.white_cnt = 0
        self.slow_until = time.ticks_add(time.ticks_ms(), REACQ_SLOW_MS)

    def step(self, dt):
        nl, nr = self._read()
        on_l, on_r = nl > BLACK_ON, nr > BLACK_ON
        both_white = nl < BLACK_OFF and nr < BLACK_OFF
        now_mm = self._dist()

        if self.state == FOLLOW:
            e = nl - nr
            if abs(e) > SIDE_E:
                self.side = 1 if e > 0 else -1
                self.side_at_mm = now_mm

            if both_white:
                self.white_cnt += 1
                if self.white_cnt >= WHITE_CONFIRM:
                    self._drive(0, 0)
                    recent = (now_mm - self.side_at_mm) < SIDE_MEM_MM
                    if self.side != 0 and recent:
                        self.state = PIVOT_SIDE
                        self._start_turn(self.side)
                    else:
                        self.state = SWEEP
                        self._start_turn(self.side or 1)
                    return
            else:
                self.white_cnt = 0

            de = (e - self.e_prev) / dt
            self.d_f += D_ALPHA * (de - self.d_f)
            self.e_prev = e
            if KI:
                self.i_acc = _clamp(self.i_acc + e * dt, -0.5, 0.5)
            out = _clamp(KP * e + KI * self.i_acc + KD * self.d_f, -OUT_LIM, OUT_LIM)

            if time.ticks_diff(self.slow_until, time.ticks_ms()) > 0:
                base = BASE_CURVE
            else:
                base = BASE - (BASE - BASE_CURVE) * min(1.0, abs(e))
            self._drive(base - out, base + out)
            return

        if on_l or on_r:
            self._drive(0, 0)
            self._back_to_follow(nl, nr)
            return

        if self.state == PIVOT_SIDE:
            if self._turned_deg() > PIVOT_MAX_DEG:
                self.state = SWEEP
                self._start_turn(-self.turn_dir)
            return

        if self.state == SWEEP:
            if self._turned_deg() > SWEEP_MAX_DEG:
                self._drive(0, 0)
                self.state = LOST
            return

        self._drive(0, 0)

    def run(self, should_stop=lambda: False):
        last = time.ticks_ms()
        while not should_stop():
            now = time.ticks_ms()
            dt = max(1, time.ticks_diff(now, last)) / 1000.0
            last = now
            self.step(dt)
            if self.state == LOST:
                break
            spare = LOOP_MS - time.ticks_diff(time.ticks_ms(), now)
            if spare > 0:
                time.sleep_ms(spare)
        self._drive(0, 0)
