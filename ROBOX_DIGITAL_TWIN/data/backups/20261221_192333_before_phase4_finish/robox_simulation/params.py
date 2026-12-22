"""Reads the two settings files. params.load() gives plain values: P["motor"]["pwm_hz"]."""
import os

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
CONFIG = os.path.join(ROOT, "robot_description", "config")


def _plain(x):
    if isinstance(x, dict):
        return x["v"] if "v" in x else {k: _plain(v) for k, v in x.items()}
    return x


def load(overrides=None):
    """All settings. `overrides` is text such as "battery.used=0.5 motor.gain_right=1.0"."""
    out = {}
    for name in ("robot_params.yaml", "sensor_params.yaml"):
        with open(os.path.join(CONFIG, name), encoding="utf8") as f:
            part = _plain(yaml.safe_load(f))
        for section, values in part.items():
            if not isinstance(values, dict):
                out[section] = values
                continue
            have = out.setdefault(section, {})
            double = set(have) & set(values)
            if double:
                raise ValueError(f"{section}: {double} is in both settings files")
            have.update(values)
    text = os.environ.get("ROBOX_SET", "") if overrides is None else overrides
    for item in text.split():
        path, _, value = item.partition("=")
        *sections, key = path.split(".")
        d = out
        for s in sections:
            d = d[s]
        if key not in d:
            raise KeyError(f"no setting called {path}")
        d[key] = yaml.safe_load(value)
    return out


def motor_constants(m):
    """Datasheet numbers turned into the motor equation  torque = k*volts - friction - drag*speed."""
    import math
    volts, stall = m["rated_voltage"], m["stall_torque_n_m"]
    k = stall / (1 - m["friction_effort"]) / volts
    return {"k": k, "friction": k * volts * m["friction_effort"],
            "drag": stall / (m["no_load_rpm"] * math.pi / 30),
            "ohm": volts / m["stall_current_a"]}
