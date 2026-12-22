"""Notes ten times per second what the robot program senses, believes and does. For the dashboard only; not on the robot.

The program is not changed: its tick(), ping() and say() are wrapped from outside. `truth` is what only the
simulation knows (the real place); it is written next to the robot's own values and never given to the program.
"""
import time as clock

ENCODER = 585                   # counts per wheel turn


def attach(mission, write, truth=None, every=100):
    """mission = the module mission.py; write(dict) gets every note; truth() returns a dict with x, y, a (m, rad)."""
    import maze
    M, last = mission.Mission, {}
    tick, ping, say = M.tick, M.ping, M.say
    time = getattr(mission, "time", clock)

    def note(self):
        now = time.ticks_diff(self.last, self.begin)
        old = last.get("t")
        if old is not None and 0 <= now - old < every:
            return
        turns = self.cl, self.cr
        dt = (now - old) / 1000 if old is not None and now > old else 0
        import settings as S
        speed = [round((a - b) * S.MM_PER_COUNT_WHEEL / dt) if dt else 0 for a, b in zip(turns, last.get("turns", turns))]
        last.update(t=now, turns=turns)
        m = self.memory
        d = {"t": round(now / 1000, 2), "state": self.name, "x": round(self.x), "y": round(self.y), "th": round(self.th, 1),
             "yaw": round(self.yaw, 1), "rate": round(self.rate), "v": speed, "counts": [round(c * ENCODER) for c in turns],
             "ir": [round(self.l, 2), round(self.r, 2)], "sonar": last.get("sonar"), "arm": m.get("arm"),
             "basket": "delivered" if m.get("delivered") else "on the arm" if m.get("picked") else "not picked up"}
        if truth:
            d["true"] = truth()
        if hasattr(self, "i") and self.name.startswith("MAZE"):
            known = [[a, b, int(v == maze.WALL)] for (a, b), v in self.map.items()]
            cell = self.i, self.j
            seen = last.setdefault("cells", [])
            if not seen or seen[-1] != cell:
                seen.append(cell)
            key = len(known), cell, self.face, sum(k[2] for k in known)
            if key != last.get("key"):
                last["key"] = key
                d["maze"] = {"n": maze.N, "mirror": self.mirror, "walls": known, "cells": list(seen), "face": self.face, "plan": plan(self, maze)}
        write(d)

    def new_tick(self):
        go_on = tick(self)
        if self.name:
            note(self)
        return go_on

    def new_ping(self, *a):
        mm = ping(self, *a)
        last["sonar"] = None if mm > 3999 else round(mm)
        return mm

    def new_say(self, text):
        say(self, text)
        write({"t": round(time.ticks_diff(time.ticks_ms(), self.begin) / 1000, 1), "say": text})

    M.tick, M.ping, M.say = new_tick, new_ping, new_say


def plan(robot, maze):
    """The cells on the shortest way to the exit, as far as the robot knows the walls."""
    far, cell, way = maze.MazeRunner.distances(robot), (robot.i, robot.j), []
    while cell in far:
        way.append(cell)
        for k, (a, b) in enumerate(maze.STEP):
            c = cell[0] + a, cell[1] + b
            if far.get(c, 99) == far[cell] - 1 and robot.edge(*cell, k) != maze.WALL:
                cell = c
                break
        else:
            break
    return way
