"""Four AA alkaline cells: the voltage drops with use and while the motors draw current."""


def interpolate(x, xs, ys):
    if x <= xs[0]:
        return ys[0]
    for i in range(1, len(xs)):
        if x <= xs[i]:
            return ys[i - 1] + (ys[i] - ys[i - 1]) * (x - xs[i - 1]) / (xs[i] - xs[i - 1])
    return ys[-1]


class Battery:
    def __init__(self, settings):
        self.s = settings
        self.used = settings["used"]
        self.volts = self._volts(settings["controller_a"])

    def _volts(self, amps):
        rest = interpolate(self.used, self.s["curve_used"], self.s["curve_volts"])
        return max(0.0, rest - amps * self.s["resistance_ohm"])

    def step(self, dt, motor_amps):
        amps = max(0.0, motor_amps) + self.s["controller_a"]
        self.used = min(1.0, self.used + amps * dt / 3600 / self.s["charge_ah"])
        self.volts = self._volts(amps)
        return self.volts
