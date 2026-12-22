"""Drives the maze program over many fields in a small, fast simulation (seconds instead of minutes per field).
Simple physics, for finding mistakes and for many mazes; try_fields.py checks the same in Gazebo. Not for the robot.

    python3 fast_check.py [--part M|W] [--level N ...] [--fields N] [--first N] [--show] [--set "NAME=VALUE ..."] [--robot "track=.. yaw=.. slip=.."]
"""
import argparse
import contextlib
import io
import math
import os
import random
import re
import sys
import types
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1]), os.environ.get("ROBOX_FULL", str(HERE.parent / "competition_robot_full"))]   # ROBOX_FULL = another copy of the program
sys.dont_write_bytecode = True
from competition_arena import build, layout  # noqa: E402
from robox_simulation.sensors.ultrasonic import Ultrasonic  # noqa: E402

FRONT, BACK, HALF = 145.7, -46.9, 95.2
SONAR = dict(min_cm=2, max_cm=400, timeout_us=30000, us_per_cm=29.1, invalid_value=65535, air_c=25, noise_cm=.3, offset_cm=.69, dropout=.03,
             false_echo=.006, beam_deg=15, mirror_deg=12, scatter=.02, threshold=.03)


class World:
    def __init__(self, info, boxes, seed, robot):
        self.rng = random.Random(seed)
        self.o = {"track": 149.98, "yaw": 1.01513, "slip": .25, "wheel": 184.7, "ahead": 70.5, "apart": 22, "drift": .03, "sonar": 115, **robot}
        self.t = 0
        self.x = self.y = self.a = 0.0                          # mm, rad
        self.v, self.turned, self.effort = [0., 0.], [0., 0.], [0., 0.]
        self.slip = [self.o["slip"], .02]
        self.sonar = Ultrasonic(SONAR, random.Random(seed + 1))
        self.h, self.up = np.radians(np.arange(-24, 24.1, 2)), np.radians([-3., 0., 3.])
        n = 3200
        self.black = np.zeros((n, n), bool)
        c = np.arange(n) - n / 2 + .5
        self.solid, segments = [], []
        for b in boxes:
            co, si = math.cos(b["yaw"]), math.sin(b["yaw"])
            l, w = 500 * b["size"][0], 500 * b["size"][1]
            X, Y = 1000 * b["x"], 1000 * b["y"]
            if b["kind"] == "tape":
                r = l + w + 2
                i = slice(max(0, int(X - r + n / 2)), int(X + r + n / 2)), slice(max(0, int(Y - r + n / 2)), int(Y + r + n / 2))
                gx, gy = np.meshgrid(c[i[0]] - X, c[i[1]] - Y, indexing="ij")
                self.black[i] |= (abs(gx * co + gy * si) <= l) & (abs(gy * co - gx * si) <= w)
            elif b["kind"] != "mark":
                p = [(X + co * e - si * f, Y + si * e + co * f) for e, f in ((l, w), (-l, w), (-l, -w), (l, -w))]
                self.solid.append((b["kind"], b["name"], p))
                segments += [(*p[k], *p[(k + 1) % 4]) for k in range(4)]
        self.seg = np.array(segments)
        self.hits, self.track = Counter(), []
        self.stop = lambda: False
        self.cells = [(1000 * x, 1000 * y) for column in info["maze"]["cells"] for x, y in column] if info.get("maze") else []
        self.base = 0.0                                         # direction of the walls
        self.leds = []                                          # (ms, 1 on / 0 off)
        self.roadblock = [p for kind, name, p in self.solid if kind == "roadblock"]
        self.gap_to_block = []                                  # (s, mm from the robot's front to the roadblock)

    def advance(self, ms):
        for _ in range(int(ms)):
            self.t += 1
            for k in (0, 1):
                e = self.effort[k]
                dead = (.10, .12)[k] * .9
                goal = 0 if abs(e) < dead else (abs(e) - dead) * 850 * (1 if e > 0 else -1)
                self.v[k] += (goal - self.v[k]) * .02
                self.turned[k] += self.v[k] * .001
            if self.t % 200 == 0:
                self.slip = [max(0, self.rng.gauss(self.o["slip"], .08)), abs(self.rng.gauss(0, .02))]
            l, r = (self.v[k] * (1 - self.slip[k]) for k in (0, 1))
            s, w = (l + r) / 2, (r - l) / self.o["track"]
            self.a += w * .001
            self.x += s * math.cos(self.a) * .001
            self.y += s * math.sin(self.a) * .001
            if self.t % 20 == 0:
                self.referee()

    def referee(self):
        self.track.append((self.t / 1000, self.x, self.y, self.a))
        c, s = math.cos(self.a), math.sin(self.a)
        me = [(self.x + c * a - s * b, self.y + s * a + c * b) for a, b in ((FRONT, HALF), (FRONT, -HALF), (BACK, -HALF), (BACK, HALF))]
        for p in self.roadblock:
            mx, my = sum(q[0] for q in p) / 4, sum(q[1] for q in p) / 4
            if math.dist((mx, my), (self.x, self.y)) < 800:
                self.gap_to_block.append((self.t / 1000, min(math.dist(a, b) for a in (me[0], me[1], ((me[0][0] + me[1][0]) / 2, (me[0][1] + me[1][1]) / 2)) for b in p + [((p[k][0] + p[k - 1][0]) / 2, (p[k][1] + p[k - 1][1]) / 2) for k in range(4)])))
        for kind, name, p in self.solid:
            if abs(p[0][0] + p[2][0] - 2 * self.x) < 5000 and self.overlap(me, p):
                if not any(h.startswith(f"{kind}_{name}@") for h in self.hits):
                    names, f = [], sys._getframe()
                    while f:
                        if "route_follower" in f.f_code.co_filename or f.f_code.co_filename.endswith("maze.py"):
                            names.append(f"{f.f_code.co_name}:{f.f_lineno}")
                        f = f.f_back
                    print(f"   HIT {name} {self.t / 1000:.1f} s in {' < '.join(names[1:-1][:4])}; {self.where()}")
                self.hits[f"{kind}_{name}@{self.t // 1000}"] += 1
        if self.stop():
            raise SystemExit

    def where(self):
        """How far the axle is from the middle of the cell (forward, left) and how far the robot points beside a maze direction."""
        if not self.cells:
            return ""
        x, y = min(self.cells, key=lambda c: math.dist(c, (self.x, self.y)))
        off = (self.a - self.base + math.pi / 4) % (math.pi / 2) - math.pi / 4
        a = self.a - off
        dx, dy = self.x - x, self.y - y
        return f"ahead {dx * math.cos(a) + dy * math.sin(a):.0f} left {dy * math.cos(a) - dx * math.sin(a):.0f} angle {math.degrees(off):.1f}"

    @staticmethod
    def overlap(p, q):
        for shape in (p, q):
            for k in range(4):
                nx, ny = shape[k][1] - shape[k - 1][1], shape[k - 1][0] - shape[k][0]
                a, b = [nx * x + ny * y for x, y in p], [nx * x + ny * y for x, y in q]
                if max(a) <= min(b) or max(b) <= min(a):
                    return False
        return True

    def line(self, side):
        c, s = math.cos(self.a), math.sin(self.a)
        n = 0
        for i, j in ((0, 0), (2, 0), (-2, 0), (0, 2), (0, -2)):
            f, g = self.o["ahead"] + i, side * self.o["apart"] / 2 + j
            u, v = int(self.x + c * f - s * g + 1600), int(self.y + s * f + c * g + 1600)
            n += 0 <= u < 3200 and 0 <= v < 3200 and self.black[u, v]
        return .8645 + .0145 * n + side * .002 + self.rng.gauss(0, .002)

    def distance(self):
        self.advance(3)
        c, s = math.cos(self.a), math.sin(self.a)
        ox, oy = self.x + c * self.o["sonar"], self.y + s * self.o["sonar"]
        dx, dy = np.cos(self.a + self.h)[:, None], np.sin(self.a + self.h)[:, None]
        x1, y1, x2, y2 = self.seg.T
        ex, ey = x2 - x1, y2 - y1
        cross = dx * ey - dy * ex
        cross = np.where(abs(cross) < 1e-9, 1e-9, cross)
        t = ((x1 - ox) * ey - (y1 - oy) * ex) / cross
        k = ((x1 - ox) * dy - (y1 - oy) * dx) / cross
        r = np.where((t > 0) & (k >= 0) & (k <= 1), t, np.inf).min(1) / 1000
        cm = self.sonar.reading(self.sonar.echo(r[None, :] / np.cos(self.up)[:, None], self.h, self.up))
        self.advance(1 if cm > 400 else int(cm / 17))
        return cm


def devices(w):
    clock = types.ModuleType("time")
    clock.ticks_ms = lambda: w.t
    clock.ticks_diff = lambda a, b: a - b
    clock.ticks_add = lambda a, b: a + b
    clock.sleep_ms = w.advance

    def motor(k):
        return types.SimpleNamespace(set_effort=lambda e: w.effort.__setitem__(k, max(-1, min(1, e))), get_position=lambda: math.floor(w.turned[k] / w.o["wheel"] * 585) / 585)
    drift = w.rng.gauss(0, w.o["drift"])
    return clock, (motor(0), motor(1), types.SimpleNamespace(get_yaw=lambda: math.degrees(w.a) * w.o["yaw"] + drift * w.t / 1000),
                   types.SimpleNamespace(get_left=lambda: w.line(1), get_right=lambda: w.line(-1)), types.SimpleNamespace(distance=w.distance),
                   types.SimpleNamespace(get_battery_voltage=lambda: 6.0, led_on=lambda: w.leds.append((w.t, 1)), led_off=lambda: w.leds.append((w.t, 0)), is_button_pressed=lambda: False))


class Basket:
    """The basket as two places: where it stood and where it was put down. No physics: does the hook reach through the handle or not?"""

    def __init__(self, info, w):
        self.w, self.angle, self.at, self.said = w, None, [1000 * v for v in info["basket"][:2]], "not touched"
        drop = info["junctions"]["drop"]
        c, s = math.cos(drop["yaw"]), math.sin(drop["yaw"])
        self.goal = 1000 * drop["at"][0] + 350 * c, 1000 * drop["at"][1] + 350 * s, drop["yaw"]
        self.yaw = info["basket"][2]
        self.on = False

    def hook(self):
        return self.w.x - 106.5 * math.cos(self.w.a), self.w.y - 106.5 * math.sin(self.w.a)

    def arm(self, angle):
        old, self.angle = self.angle, angle
        if old is None:
            return
        x, y = self.hook()
        dx, dy = x - self.at[0], y - self.at[1]
        ahead, side = dx * math.cos(self.w.a) + dy * math.sin(self.w.a), dy * math.cos(self.w.a) - dx * math.sin(self.w.a)
        if not self.on and old > 150 and angle < old and not self.said.startswith(("del", "bes")):
            tilt = math.degrees((self.w.a - self.yaw + math.pi / 2) % math.pi - math.pi / 2)
            print(f"   hook: {ahead:.0f} mm ahead of the handle, {side:.0f} to the left, turned {tilt:.1f}")
            self.on = abs(ahead) < 9 and abs(side) < 9 and abs(tilt) < 12
            self.said = "picked up" if self.on else f"missed by {ahead:.0f} {side:.0f}"
        elif self.on and angle > 160 and old <= 160:
            self.on, self.at = False, [x, y]
            c, s = math.cos(self.goal[2]), math.sin(self.goal[2])
            dx, dy = x - self.goal[0], y - self.goal[1]
            a, b = dx * c + dy * s, dy * c - dx * s
            self.said = ("delivered" if max(abs(a), abs(b)) < 55 else "beside the zone") + f" {a:.0f} {b:.0f}"

    def result(self):
        return self.said


def field(job):
    level, seed, part, values, robot, *record = job          # record: a list that gets the notes for the dashboard
    import maze
    import route_follower
    import settings
    if part == "M":
        settings.START_NODE = 0
    for k, v in values.items():
        setattr(settings, k, type(getattr(settings, k))(v))
    import mission
    maze.MazeRunner.memory = {}
    f = layout.draw(level, seed)
    info, boxes = build.make(f)
    w = World(info, boxes, seed, robot)
    route = [(1000 * x, 1000 * y) for x, y in info["route"]]
    i_in, i_out = (route.index(tuple(1000 * v for v in info["junctions"][k]["at"])) for k in ("entrance", "exit"))
    first = i_in - 1 if part == "M" else 0
    a, b = route[first], route[first + 1]
    w.a = math.atan2(b[1] - a[1], b[0] - a[0])
    w.base = w.a
    back = 20 if part == "M" else -60.5
    w.x, w.y = a[0] + back * math.cos(w.a), a[1] + back * math.sin(w.a)
    goal = route[i_out + 1] if part == "M" else None
    w.stop = lambda: goal is not None and math.dist((w.x, w.y), goal) < 120
    clock, parts = devices(w)
    route_follower.time = maze.time = mission.time = clock
    out = io.StringIO()
    j = route[i_in]
    basket = Basket(info, w)
    servo = types.SimpleNamespace(set_angle=basket.arm) if settings.BASKET else None
    enter = maze.MazeRunner.enter

    def told(self, at, side):
        c, n = math.cos(w.a), math.sin(w.a)
        print("   true: junction %.0f mm ahead of the axle, the program thinks %.0f, %d; all %s" % ((j[0] - w.x) * c + (j[1] - w.y) * n, at - self.s, side,
              [round(q - self.s) for q in self.found]))
        got = enter(self, at, side)
        for text, a in (("line", self.along if got else self.h), ("branch", self.h)):
            off = (w.a - math.radians(self.th - a) - w.base + math.pi / 4) % (math.pi / 2) - math.pi / 4
            print(f"   true: the {text} direction is {math.degrees(off):.1f} degrees wrong")
        return got
    maze.MazeRunner.enter = told
    probe = maze.MazeRunner.probe

    def probed(self, d, side):
        got = probe(self, d, side)
        c, n = math.cos(w.a), math.sin(w.a)
        for name in ("pick", "drop"):
            q = info["junctions"][name]["at"]
            dx, dy = 1000 * q[0] - w.x, 1000 * q[1] - w.y
            if abs(dx) + abs(dy) < 420:
                side0 = 1 if math.sin(info["junctions"][name]["yaw"] - w.a) > 0 else -1
                print("   %s: ahead %.0f, left %.0f, branch %d" % (name, dx * c + dy * n, dy * c - dx * n, side0))
        c, n = math.cos(w.a), math.sin(w.a)
        print("   probe %d: %s mm, true: ahead %.0f, left %.0f" % (side, got and round(got), (j[0] - w.x) * c + (j[1] - w.y) * n, (j[1] - w.y) * c - (j[0] - w.x) * n))
        return got
    maze.MazeRunner.probe = probed
    travel = maze.MazeRunner.travel

    def moved(self, k):
        travel(self, k)
        a = math.radians(self.th - self.heading(self.face))
        print(f"   true: {w.where()}; the program thinks ahead {self.rel(self.face):.0f} left {self.rel((self.face + self.mirror) % 4):.0f} angle {math.degrees(a):.1f}")
    maze.MazeRunner.travel = moved
    look, quarter = maze.MazeRunner.look, maze.MazeRunner.quarter

    def compare(self, name, call, *a):
        def off():
            t = w.where().split()
            return self.rel(self.face) - float(t[1]), self.rel((self.face + self.mirror) % 4) - float(t[3])
        b = off()
        got = call(self, *a)
        c = off()
        print(f"   {name} {got}: error ahead {b[0]:.0f} -> {c[0]:.0f}, left {b[1]:.0f} -> {c[1]:.0f}")
        return got
    maze.MazeRunner.look = lambda self: compare(self, "look", look)
    maze.MazeRunner.quarter = lambda self, k: compare(self, "quarter", quarter, k)
    if record:
        from robox_control.mission import recorder

        def truth():
            at = basket.hook() if basket.on else basket.at
            return {"x": round(w.x / 1000, 3), "y": round(w.y / 1000, 3), "a": round(w.a, 3), "basket": [round(v / 1000, 3) for v in at], "hits": len(w.hits)}
        recorder.attach(mission, record[0].append, truth)
    said = "through"
    with contextlib.redirect_stdout(out):
        try:
            said = mission.Mission(*parts, 300, servo=servo).run()
        except SystemExit:
            pass
        except Exception as e:
            import traceback
            said = f"{type(e).__name__}"
            print(traceback.format_exc())
    maze.MazeRunner.probe = probe
    maze.MazeRunner.enter, maze.MazeRunner.travel, maze.MazeRunner.look, maze.MazeRunner.quarter = enter, travel, look, quarter
    spots = [(1000 * x, 1000 * y) for column in info["maze"]["cells"] for x, y in column]
    entries, cell = 0, None
    for _, x, y, a in w.track:
        bx, by = x + 49 * math.cos(a), y + 49 * math.sin(a)
        now = next((k for k, c in enumerate(spots) if max(abs(bx - c[0]), abs(by - c[1])) < 170), None)
        if now is not None and now != cell:
            entries, cell = entries + 1, now
    ok = said == ("through" if part == "M" else "finish") and entries > 0
    return dict(level=level, seed=seed, ok=ok, said=said, seconds=w.t / 1000, entries=entries, shortest=info["maze"]["shortest_moves"] + 1,
                hits=dict(w.hits), basket=basket.result() if servo else "", log=out.getvalue(),
                skid=(re.findall(r"lost (-?[\d.]+) %", out.getvalue()) or [None])[-1], track=w.track if record else None,
                leds=w.leds, near_block=min((d for _, d in w.gap_to_block), default=None),
                at_led=next((d for t, d in w.gap_to_block if w.leds and t >= w.leds[0][0] / 1000), None), gaps=len(info.get("gaps", [])) if isinstance(info.get("gaps"), list) else None)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--part", default="M")
    p.add_argument("--level", type=int, nargs="*", default=[2, 3, 4])
    p.add_argument("--fields", type=int, default=20)
    p.add_argument("--first", type=int, default=100)
    p.add_argument("--set", default="")
    p.add_argument("--robot", default="")
    p.add_argument("--show", action="store_true")
    p.add_argument("--workers", type=int, default=12)
    a = p.parse_args()
    values = dict(i.split("=") for i in a.set.split())
    robot = {k: float(v) for k, v in (i.split("=") for i in a.robot.split())}
    jobs = [(l, s, a.part, values, robot) for l in a.level for s in range(a.first, a.first + a.fields)]
    with ProcessPoolExecutor(a.workers) as pool:
        got = list(pool.map(field, jobs))
    for r in got:
        near = r["entries"] <= r["shortest"] + 2
        print(f"{'ok  ' if r['ok'] else 'FAIL'} L{r['level']} {r['seed']:4} {r['said']:17} {r['seconds']:6.1f} s cells {r['entries']:2}/{r['shortest']:2} {'+40' if near else ''} {r['basket']} {r['hits'] or ''}")
        if a.show:
            print(r["log"])
    n = len(got)
    done = [r for r in got if r["ok"]]
    if any(r["basket"] for r in got):
        print("basket:", Counter(r["basket"].partition(" by")[0].rstrip("-0123456789 ") for r in got))
    print(f"{len(done)} of {n} through, {sum(bool(r['hits']) for r in got)} touched something, {sum(r['entries'] <= r['shortest'] + 2 for r in done)} with at most 2 cells extra, "
          f"{sum(r['seconds'] for r in done) / max(1, len(done)):.0f} s on average")


if __name__ == "__main__":
    main()
