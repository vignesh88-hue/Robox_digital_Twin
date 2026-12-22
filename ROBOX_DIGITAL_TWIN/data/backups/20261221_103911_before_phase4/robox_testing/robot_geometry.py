"""Reads the robot description and works out its size, mass, balance and turning circle.

Uses only the URDF (no simulator), so it checks the model that Gazebo receives.
Lengths are in metres. Needs ROS sourced (scripts/run.sh does that).
"""
import math
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np

XACRO = Path(__file__).resolve().parent.parent / "robot_description" / "urdf" / "robox.urdf.xacro"
PARAMS = XACRO.parent.parent / "config" / "robot_params.yaml"


def urdf_text(gazebo=True):
    return subprocess.run(["xacro", str(XACRO), f"params:={PARAMS}", f"gazebo:={'true' if gazebo else 'false'}"],
                          check=True, capture_output=True, text=True).stdout


def _vec(text, default="0 0 0"):
    return np.array([float(v) for v in (text or default).split()])


def _rot(axis, a):
    """Rotation matrix about a unit axis."""
    x, y, z = axis
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + math.sin(a) * k + (1 - math.cos(a)) * k @ k


def _origin(el):
    t = np.eye(4)
    o = el.find("origin") if el is not None else None
    if o is not None:
        r, p, y = _vec(o.get("rpy"))
        t[:3, :3] = _rot((0, 0, 1), y) @ _rot((0, 1, 0), p) @ _rot((1, 0, 0), r)
        t[:3, 3] = _vec(o.get("xyz"))
    return t


class Robot:
    def __init__(self, text=None):
        self.root = ET.fromstring(text or urdf_text())
        self.links = {l.get("name"): l for l in self.root.findall("link")}
        self.joints = {j.get("name"): j for j in self.root.findall("joint")}

    def poses(self, **angles):
        """Pose (4x4) of every link relative to base_footprint for the given joint angles in rad."""
        out, todo = {"base_footprint": np.eye(4)}, list(self.joints.values())
        while todo:
            for j in [j for j in todo if j.find("parent").get("link") in out]:
                t = out[j.find("parent").get("link")] @ _origin(j)
                if j.get("type") != "fixed":
                    turn = np.eye(4)
                    turn[:3, :3] = _rot(_vec(j.find("axis").get("xyz")), angles.get(j.get("name"), 0.0))
                    t = t @ turn
                out[j.find("child").get("link")] = t
                todo.remove(j)
        return out

    def points(self, only=None, **angles):
        """Outline points of all collision shapes, as {link: Nx3}."""
        ring = np.linspace(0, 2 * math.pi, 73)
        out = {}
        for name, pose in self.poses(**angles).items():
            if only and name not in only:
                continue
            for c in self.links[name].findall("collision"):
                g = c.find("geometry")[0]
                if g.tag == "box":
                    h = _vec(g.get("size")) / 2
                    p = np.array([[sx, sy, sz] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]) * h
                elif g.tag == "cylinder":
                    r, h = float(g.get("radius")), float(g.get("length")) / 2
                    p = np.array([[r * math.cos(a), r * math.sin(a), z] for a in ring for z in (-h, h)])
                elif g.tag == "sphere":
                    r = float(g.get("radius"))
                    p = r * np.array([[math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)]
                                      for a in ring for b in np.linspace(-math.pi / 2, math.pi / 2, 37)])
                else:
                    raise ValueError(f"unsupported shape {g.tag}")
                t = pose @ _origin(c)
                out.setdefault(name, []).append(p @ t[:3, :3].T + t[:3, 3])
        return {k: np.vstack(v) for k, v in out.items()}

    def size(self, **angles):
        """(minimum corner, maximum corner) of the whole robot."""
        p = np.vstack(list(self.points(**angles).values()))
        return p.min(0), p.max(0)

    def turning_radius(self, **angles):
        """Farthest point from the middle of the wheel axle, and the link it belongs to."""
        return max((float(np.hypot(p[:, 0], p[:, 1]).max()), n) for n, p in self.points(**angles).items())

    def inertials(self):
        """{link: (mass, 3x3 inertia)} for links with mass."""
        out = {}
        for n, l in self.links.items():
            i = l.find("inertial")
            if i is not None:
                v = {k: float(x) for k, x in i.find("inertia").attrib.items()}
                out[n] = float(i.find("mass").get("value")), np.array(
                    [[v["ixx"], v["ixy"], v["ixz"]], [v["ixy"], v["iyy"], v["iyz"]], [v["ixz"], v["iyz"], v["izz"]]])
        return out

    def mass_and_com(self, **angles):
        poses, total, moment = self.poses(**angles), 0.0, np.zeros(3)
        for n, (m, _) in self.inertials().items():
            moment += m * (poses[n] @ _origin(self.links[n].find("inertial")))[:3, 3]
            total += m
        return total, moment / total

    def tip_margin(self, com):
        """Shortest horizontal distance from the centre of mass to an edge of the
        four-point support shape (two wheels, two casters). Negative = tips over."""
        p = self.poses()
        c = np.array([p[n][:2, 3] for n in ("right_wheel", "right_caster", "left_caster", "left_wheel")])
        edges = np.roll(c, -1, 0) - c
        rel = com[:2] - c
        return float(((edges[:, 0] * rel[:, 1] - edges[:, 1] * rel[:, 0]) / np.linalg.norm(edges, axis=1)).min())
