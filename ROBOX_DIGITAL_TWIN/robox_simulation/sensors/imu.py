"""LSM6DSO gyroscope and accelerometer: bias, drift, noise, scale error, rounding and limits."""
import math

G = 9.80665


class Imu:
    """Give update() the true turn rate [deg/s] and acceleration [mg] in the robot frame."""

    def __init__(self, settings, rng):
        s = self.s = settings
        self.rng = rng
        self.dt = 1.0 / s["rate_hz"]
        self.gyro_bias = [rng.gauss(0, s["gyro_bias_dps"]) for _ in range(3)]
        self.gyro_scale = [1 + rng.gauss(0, s["gyro_scale_error"]) for _ in range(3)]
        self.acc_bias = [rng.gauss(0, s["acc_bias_mg"]) for _ in range(3)]
        self.gyro = [0.0] * 3           # mdps, as XRPLib reports it
        self.acc = [0.0] * 3            # mg
        self.gyro_sum = [0.0] * 3
        self.acc_sum = [0.0] * 3
        self.samples = 0

    def update(self, rate_dps, acc_mg, moving=0.0):
        """`moving` 0..1: how fast the wheels turn, adds vibration."""
        s, gauss = self.s, self.rng.gauss
        drift = s["gyro_drift_dps"] * math.sqrt(self.dt)
        noise = math.hypot(s["gyro_noise_mdps"] / 1000, s["vibration_dps"] * moving)
        for i in range(3):
            self.gyro_bias[i] += gauss(0, drift)
            dps = rate_dps[i] * self.gyro_scale[i] + self.gyro_bias[i] + gauss(0, noise)
            dps = max(-s["gyro_range_dps"], min(s["gyro_range_dps"], dps))
            self.gyro[i] = round(dps * 1000 / s["gyro_lsb_mdps"]) * s["gyro_lsb_mdps"]
            mg = acc_mg[i] + self.acc_bias[i] + gauss(0, s["acc_noise_mg"] * (1 + 5 * moving))
            mg = max(-16000, min(16000, mg))
            self.acc[i] = round(mg / s["acc_lsb_mg"]) * s["acc_lsb_mg"]
            self.gyro_sum[i] += self.gyro[i]
            self.acc_sum[i] += self.acc[i]
        self.samples += 1
