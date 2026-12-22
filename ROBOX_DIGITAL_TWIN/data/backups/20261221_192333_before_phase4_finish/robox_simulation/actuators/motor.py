"""One drive motor with its gearbox, driven by PWM like on the XRP Controller Beta.

Torque at the wheel = k * volts * pulse - friction - drag * speed.
Friction and drag are put into the simulated wheel joint (see robox.urdf.xacro), because the physics
engine handles them best. This class therefore returns only the part made by the voltage.

While the PWM pulse is off the motor is assumed to be short-circuited by the driver chip, so it
slows down by its own drag. Not confirmed on the real board: see documentation/sensor_model.md.
"""
import math

from ..params import motor_constants


class Motor:
    def __init__(self, settings, gain, rng):
        self.s, self.gain, self.rng = settings, gain, rng
        self.c = motor_constants(settings)
        # volts made by the turning motor per rad/s of the wheel, so that no-load speed fits
        top_speed = settings["no_load_rpm"] * math.pi / 30
        self.volts_per_speed = settings["rated_voltage"] * (1 - settings["friction_effort"]) / top_speed
        self.effort = 0.0
        self.amps = 0.0
        self._ripple = 0.0

    def set_effort(self, effort):
        self.effort = max(-1.0, min(1.0, effort))

    def pulse(self, t, dt):
        """Part of the time step t..t+dt in which the PWM output is on (0 to 1)."""
        duty = abs(self.effort)
        if not self.s["pwm_pulses"] or duty >= 1.0:
            return duty
        period = 1.0 / self.s["pwm_hz"]
        start = math.fmod(t + 1e-9, period)
        end = start + dt
        on = max(0.0, min(end, duty * period) - start)
        if end > period:
            on += min(end - period, duty * period)
        return on / dt

    def step(self, t, dt, volts, speed):
        """Torque in N m for this time step. `speed` is the wheel speed in rad/s."""
        tau = self.s["ripple_time_s"]
        self._ripple += (-self._ripple * dt / tau
                         + self.s["ripple"] * math.sqrt(2 * dt / tau) * self.rng.gauss(0, 1))
        on = self.pulse(t, dt)
        sign = 1.0 if self.effort >= 0 else -1.0
        self.amps = on * (volts - sign * self.volts_per_speed * speed) / self.c["ohm"]
        return self.c["k"] * self.gain * (1 + self._ripple) * volts * on * sign
