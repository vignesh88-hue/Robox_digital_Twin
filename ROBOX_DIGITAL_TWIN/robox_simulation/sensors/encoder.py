"""Wheel encoder: turns the wheel angle into whole counts.

The magnet edges are not perfectly even, the pattern repeats with every motor turn. A slipping wheel
still turns, so slip shows up as counts without movement, just like on the real robot.
"""
import math


class Encoder:
    def __init__(self, settings, rng):
        self.per_rev = settings["counts_per_rev"]
        self.missed = settings["missed_chance"]
        self.rng = rng
        n = settings["counts_per_motor_rev"]
        self.pattern = [rng.uniform(-1, 1) * settings["edge_error"] for _ in range(n)]
        self.start = None
        self.edge = 0           # count position without lost counts
        self.counts = 0

    def _at(self, k):
        return k + self.pattern[k % len(self.pattern)]

    def update(self, wheel_rad):
        if self.start is None:
            self.start = wheel_rad
        raw = (wheel_rad - self.start) / (2 * math.pi) * self.per_rev + 0.5
        k = math.floor(raw)
        if raw < self._at(k):
            k -= 1
        elif raw >= self._at(k + 1):
            k += 1
        change = k - self.edge
        self.edge = k
        if change and self.missed:
            sign = 1 if change > 0 else -1
            change = sign * sum(self.rng.random() >= self.missed for _ in range(abs(change)))
        self.counts += change
        return self.counts
