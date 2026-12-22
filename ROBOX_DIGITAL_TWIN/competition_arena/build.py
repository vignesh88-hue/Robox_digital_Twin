"""Turns a drawn field into a Gazebo world, a description (arena.yaml) and a picture (map.svg)."""
import math
import random
from xml.sax.saxutils import quoteattr

from .layout import add, door, step
from .levels import LEVELS

CELL, SIDE = 0.35, 3.15
TAPE, BAR, BAR_SPACE = 0.019, 0.1, 0.03
WALL_H, MAZE_H, MAZE_T = 0.1, 0.15, 0.008
OBSTACLE, BLOCK_DEEP, BLOCK_H = (0.12, 0.12, 0.2), 0.12, 0.2
SENSOR_AHEAD = 0.0605           # m, robot axle this far behind the line start: line sensors 1 cm onto the tape
COLOURS = {"tape": "0.04 0.04 0.04", "mark": "0.95 0.35 0.1", "wall": "0.75 0.78 0.82", "maze": "0.88 0.82 0.7",
           "obstacle": "0.85 0.85 0.6", "roadblock": "0.8 0.55 0.5"}


class Field:
    """Collects boxes. Every place is given before turning and mirroring and stored after it."""

    def __init__(self, layout):
        self.l, self.boxes = layout, []

    def at(self, p):
        """Cell position (may be a fraction) to metres, the middle of the arena is 0, 0."""
        x, y = (p[0] + 0.5) * CELL - SIDE / 2, (p[1] + 0.5) * CELL - SIDE / 2
        return self._turn(x, y)

    def _turn(self, x, y):
        if self.l["mirror"]:
            y = -y
        for _ in range(self.l["turn"]):
            x, y = -y, x
        return round(x, 5) + 0.0, round(y, 5) + 0.0

    def yaw(self, d):
        x, y = self._turn(*d)
        return round(math.atan2(y, x), 5)

    def box(self, kind, name, p, d, length, width, height=0.001, shift=0.0):
        """length along direction d, centre moved by shift metres along d."""
        x, y = self.at(add(p, d, shift / CELL))
        self.boxes.append({"kind": kind, "name": f"{kind}_{name}", "x": x, "y": y, "yaw": self.yaw(d),
                           "size": (round(length, 5), round(width, 5), height)})

    def line(self, name, a, b, before=0.0, after=0.0):
        """Tape from cell a to cell b, longer by before/after metres."""
        d = step(a, b)
        n = max(abs(d[0]), abs(d[1]))
        d = d[0] / n, d[1] / n
        self.box("tape", name, a, d, n * CELL + before + after, TAPE, shift=(n * CELL + after - before) / 2)


def make(layout):
    f, path = Field(layout), layout["path"]
    missing = {k for g, _ in layout["gaps"] for k in (g, g + 1)}        # pieces path[k]..path[k+1] without tape
    run = 0
    for k in range(1, len(path)):
        last = k == len(path) - 1
        if k - 1 in missing:
            run = k
            continue
        turn = not last and step(path[k - 1], path[k]) != step(path[k], path[k + 1])
        if turn or last or k in missing:
            corner_before = run > 0 and run - 1 not in missing
            f.line(f"route_{run}", path[run], path[k], TAPE / 2 if corner_before else 0, TAPE / 2 if turn else 0)
            run = k
    f.box("tape", "finish", path[-1], (1, 0), 0.1, 0.1)

    for name, (i, d) in layout["stations"].items():
        half = CELL / 2
        if name in ("pick", "drop"):
            f.box("tape", name + "_branch", path[i], d, half, TAPE, shift=half / 2)
            f.box("tape", name + "_bar", path[i], d, TAPE, BAR, shift=half)
            for size, what in ((CELL - 0.01, "cell"), (0.2, "zone")):
                if name == "drop" or what == "cell":
                    side = (-d[1], d[0])
                    for s in (-1, 1):
                        f.box("mark", f"{name}_{what}_a{s}", path[i], d, 0.004, size, 0.0006, CELL + s * size / 2)
                        c = add(add(path[i], d), side, s * size / 2 / CELL)
                        f.box("mark", f"{name}_{what}_b{s}", c, d, size, 0.004, 0.0006)
        else:
            inner = half - TAPE - BAR_SPACE
            f.box("tape", name + "_branch", path[i], d, inner, TAPE, shift=inner / 2)
            f.box("tape", name + "_bar_1", path[i], d, TAPE, BAR, shift=inner)
            f.box("tape", name + "_bar_2", path[i], d, TAPE, BAR, shift=half)

    for k, d in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
        f.box("wall", str(k), (4, 4), (-d[1], d[0]), SIDE + 0.04, 0.02, WALL_H)
        b = f.boxes[-1]
        nx, ny = f._turn(*d)
        b["x"], b["y"] = round(nx * (SIDE / 2 + 0.01), 5), round(ny * (SIDE / 2 + 0.01), 5)

    maze = layout["maze"]
    if maze:
        n, corner = maze["n"], maze["corner"]
        doors = {(0, 0), (0, n - 1)}
        for i in range(n + 1):                                  # walls along the rows, between i - 1 and i
            solid = [not ((i == 0 and (0, j) in doors) or (0 < i < n and door((i - 1, j), (i, j)) in maze["open"])) for j in range(n)]
            _walls(f, f"x{i}", solid, lambda j: add(corner, (i - 0.5, j)), (0, 1))
        for j in range(n + 1):
            solid = [not (0 < j < n and door((i, j - 1), (i, j)) in maze["open"]) for i in range(n)]
            _walls(f, f"y{j}", solid, lambda i: add(corner, (i, j - 0.5)), (1, 0))
        width = corner[0] * CELL - MAZE_T / 2                       # arena wall to the outer face of the maze
        f.box("roadblock", "0", (-0.5, layout["roadblock"]), (1, 0), width, BLOCK_DEEP, BLOCK_H, shift=width / 2)

    gaps = []
    for k, (g, shift) in enumerate(layout["gaps"]):
        d = step(path[g], path[g + 1])
        f.box("obstacle", str(k), path[g + 1], d, *OBSTACLE, shift=shift)
        gaps.append({"from": f.at(path[g]), "to": f.at(path[g + 2]), "obstacle": [f.boxes[-1]["x"], f.boxes[-1]["y"]]})

    d = step(path[0], path[1])
    pick = layout["stations"].get("pick")
    info = {"level": layout["level"], "seed": layout["seed"], "name": layout["name"],
            "start": [*f.at(add(path[0], d, -SENSOR_AHEAD / CELL)), f.yaw(d)],
            "basket": [*f.at(add(path[pick[0]], pick[1])), f.yaw(pick[1])] if pick else None,
            "settings": settings(layout), "route": [list(f.at(p)) for p in path],
            "junctions": {n: {"at": list(f.at(path[i])), "yaw": f.yaw(d)} for n, (i, d) in layout["stations"].items()},
            "gaps": [{k: list(v) for k, v in g.items()} for g in gaps],
            "maze": maze and {"cells": [[list(f.at(add(maze["corner"], (i, j)))) for j in range(maze["n"])] for i in range(maze["n"])],
                              "shortest_moves": maze["steps"]}}
    return info, f.boxes


def _walls(f, name, solid, place, d):
    start = None
    for k, s in enumerate(solid + [False]):
        if s and start is None:
            start = k
        elif not s and start is not None:
            n = k - start
            f.box("maze", f"{name}_{start}", place(start + (n - 1) / 2), d, n * CELL + MAZE_T, MAZE_T, MAZE_H)
            start = None


def settings(layout):
    rng = random.Random(f"robox settings {layout['level']} {layout['seed']}")
    return " ".join(f"{k}={round(rng.uniform(*v), 4) if isinstance(v, tuple) else v}" for k, v in LEVELS[layout["level"]]["settings"].items())


def _part(b, solid):
    x, y, z = b["size"]
    shape = f"<geometry><box><size>{x} {y} {z}</size></box></geometry>"
    c = COLOURS[b["kind"]]
    out = f'<visual name={quoteattr(b["name"])}>%s{shape}<material><ambient>{c} 1</ambient><diffuse>{c} 1</diffuse></material></visual>'
    if solid:
        out += (f'<collision name={quoteattr(b["name"])}>%s{shape}<surface><friction><ode><mu>0.5</mu><mu2>0.5</mu2></ode></friction>'
                "</surface></collision>")
    return out


def world(boxes, header):
    """header: the part of sensor_test.sdf before its floor (physics, plugins, light)."""
    out = [header, """    <model name="floor"><static>true</static><link name="link">
      <collision name="collision"><geometry><plane><normal>0 0 1</normal><size>10 10</size></plane></geometry>
        <surface><friction><ode><mu>1.0</mu><mu2>1.0</mu2></ode></friction></surface></collision>
      <visual name="visual"><geometry><plane><normal>0 0 1</normal><size>5 5</size></plane></geometry>
        <material><ambient>0.85 0.85 0.85 1</ambient><diffuse>0.85 0.85 0.85 1</diffuse></material></visual>
    </link></model>
"""]
    for model, kinds in (("lines", ("tape", "mark")), ("walls", ("wall", "maze", "roadblock"))):
        out.append(f'    <model name="{model}"><static>true</static><link name="link">\n')
        for b in boxes:
            if b["kind"] in kinds:
                pose = f'<pose>{b["x"]} {b["y"]} {b["size"][2] / 2} 0 0 {b["yaw"]}</pose>'
                out.append("      " + _part(b, model == "walls").replace("%s", pose) + "\n")
        out.append("    </link></model>\n")
    for b in boxes:
        if b["kind"] == "obstacle":         # it can be pushed; the rulebook gives no mass, 0.5 kg is a guess
            i = 0.5 / 12 * (0.12 ** 2 + 0.2 ** 2)
            out.append(f'    <model name="{b["name"]}"><pose>{b["x"]} {b["y"]} 0.1 0 0 {b["yaw"]}</pose><link name="link"><inertial><mass>0.5</mass>'
                       f"<inertia><ixx>{i:.6f}</ixx><iyy>{i:.6f}</iyy><izz>0.0012</izz></inertia></inertial>"
                       + _part(b, True).replace("%s", "") + "</link></model>\n")
    return "".join(out) + "  </world>\n</sdf>\n"


def picture(info, boxes):
    """SVG seen from above, 1 unit = 1 mm."""
    rgb = lambda c: "rgb(" + ",".join(str(round(255 * float(v))) for v in c.split()) + ")"
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-1650 -1760 3300 3410" width="900" height="930">'
           '<rect x="-1650" y="-1760" width="3300" height="3410" fill="white"/>'
           f'<text x="-1600" y="-1650" font-size="80" font-family="sans-serif">Level {info["level"]} {info["name"]}, field {info["seed"]}</text>']
    for b in boxes:
        x, y, a = b["x"] * 1000, -b["y"] * 1000, -math.degrees(b["yaw"])
        w, h = b["size"][0] * 1000, b["size"][1] * 1000
        out.append(f'<rect x="{-w / 2:.1f}" y="{-h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{rgb(COLOURS[b["kind"]])}"'
                   + (' stroke="black" stroke-width="3"' if b["kind"] != "tape" else "")
                   + f' transform="translate({x:.1f} {y:.1f}) rotate({a:.1f})"/>')
    x, y, a = info["start"]
    out.append(f'<path d="M145 0 L-47 95 L-47 -95 Z" fill="royalblue" transform="translate({x * 1000:.0f} {-y * 1000:.0f}) rotate({-math.degrees(a):.0f})"/>')
    if info["basket"]:
        out.append(f'<rect x="{info["basket"][0] * 1000 - 40:.0f}" y="{-info["basket"][1] * 1000 - 40:.0f}" width="80" height="80" fill="seagreen"/>')
    return "\n".join(out) + "\n</svg>\n"
