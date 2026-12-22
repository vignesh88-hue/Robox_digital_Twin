"""HC-SR04 ultrasonic sensor, made from a fan of simulated rays.

A real sensor does not measure the nearest point. It hears the first echo that is loud enough:
flat faces reflect like a mirror, so a face turned away can stay unnoticed, and small or far
objects are quiet. Every ray gets a loudness from the beam shape, the angle at which it hits the
surface and the distance. The first distance where 2 cm of echoes together exceed the threshold wins.
Echoes that bounce over two surfaces (room corners) are not simulated.
"""
import math

import numpy as np

WINDOW = 0.02           # m, echoes this close together add up


class Ultrasonic:
    def __init__(self, settings, rng):
        self.s, self.rng = settings, rng
        self.grid = None
        speed = 331.3 + 0.606 * settings["air_c"]                       # m/s
        self.scale = (1e4 / settings["us_per_cm"]) / speed              # library's speed / real speed

    def _prepare(self, h_angles, v_angles):
        a, v = np.meshgrid(h_angles, v_angles)
        self.rays = np.stack([np.cos(v) * np.cos(a), np.cos(v) * np.sin(a), np.sin(v)], axis=-1)
        off_axis = np.degrees(np.arccos(np.clip(self.rays[..., 0], -1, 1)))
        self.beam = 0.5 ** ((off_axis / (self.s["beam_deg"] / 2)) ** 2)
        # a big wall straight ahead at 1 m has loudness 1
        self.full = float(np.sum(self.beam * self._reflect(np.radians(off_axis))))
        self.grid = (len(h_angles), len(v_angles))

    def _reflect(self, hit_angle):
        return (np.exp(-(np.degrees(hit_angle) / self.s["mirror_deg"]) ** 2)
                + self.s["scatter"] * np.cos(hit_angle) ** 2)

    @staticmethod
    def _slope(points, ranges, axis):
        """Difference to the neighbour ray, taken on the side where the surface continues."""
        ahead = np.roll(points, -1, axis) - points
        back = points - np.roll(points, 1, axis)
        jump_a = np.abs(np.roll(ranges, -1, axis) - ranges)
        jump_b = np.abs(ranges - np.roll(ranges, 1, axis))
        last = [slice(None)] * 2
        last[axis] = -1
        jump_a[tuple(last)] = np.inf
        last[axis] = 0
        jump_b[tuple(last)] = np.inf
        return np.where((jump_a <= jump_b)[..., None], ahead, back)

    def echo(self, ranges, h_angles, v_angles):
        """True distance in m of the first loud echo, or None. ranges[vertical][horizontal]."""
        if self.grid != (len(h_angles), len(v_angles)):
            self._prepare(h_angles, v_angles)
        r = np.asarray(ranges, dtype=float)
        too_near = np.isneginf(r)
        r = np.where(np.isfinite(r), r, 1e3)
        points = self.rays * r[..., None]
        normal = np.cross(self._slope(points, r, 0), self._slope(points, r, 1))
        size = np.linalg.norm(normal, axis=-1)
        cos = np.abs(np.sum(normal * self.rays, axis=-1)) / np.maximum(size, 1e-12)
        loud = self.beam * self._reflect(np.arccos(np.clip(cos, 0, 1))) / self.full
        loud = np.where(r < 100, loud / np.maximum(r, 0.02), 0)
        if np.sum(self.beam[too_near]) > 0.2 * np.sum(self.beam):
            return 0.0
        order = np.argsort(r, axis=None)
        dist, total = r.ravel()[order], np.cumsum(loud.ravel()[order])
        before = np.searchsorted(dist, dist - WINDOW, side="left")
        heard = total - np.where(before > 0, total[before - 1], 0)
        hits = np.nonzero(heard >= self.s["threshold"])[0]
        return float(dist[hits[0]]) if len(hits) else None     # the moment it gets loud enough

    def reading(self, metres):
        """What XRPLib's distance() returns in cm for a true echo distance (None = no echo)."""
        s, rng = self.s, self.rng
        if metres is not None and rng.random() < s["false_echo"]:
            metres = rng.uniform(0.03, max(0.04, metres))
        if metres is None or rng.random() < s["dropout"]:
            return s["invalid_value"]
        cm = metres * 100 * self.scale + s["offset_cm"] + rng.gauss(0, s["noise_cm"])
        pulse_us = round(cm * 2 * s["us_per_cm"])
        cm = pulse_us / 2 / s["us_per_cm"]
        if cm - s["offset_cm"] < s["min_cm"] or cm > s["max_cm"] or pulse_us >= s["timeout_us"]:
            return s["invalid_value"]
        return cm
