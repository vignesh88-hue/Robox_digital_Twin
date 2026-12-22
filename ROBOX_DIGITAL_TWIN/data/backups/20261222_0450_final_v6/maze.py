# ROBOX 2026: from the roadblock back to the branch of the maze, through the maze and on along the line.
#
# Used from the rulebook: the last side branch before the roadblock is the maze entrance (C11, C13); the maze has 5 x 5 cells;
# entrance and exit are the two corner cells beside the line (C14, C15); after the exit the way goes on in the old direction (C17).
#
# Maze map: cell (i, j), i = how deep in the maze, j = how far along the line. Entrance (0, 0), exit (0, 4).
# Directions: 0 deeper, 1 along the line, 2 out, 3 back along the line. Position u, w in mm from the entrance junction.
import gc
import math
import time

import settings as S
from route_follower import APART, TAPE, RouteFollower, clamp

N = 5
STEP = ((1, 0), (0, 1), (-1, 0), (0, -1))
OPEN, WALL = 1, 2
RIDE = APART - TAPE / 2 - 2.5                      # p on the way back: right sensor on the tape, left one 10 mm beside it
GAP = 7.0                                           # mm that a corner of the robot keeps from a wall
WIDE = 34.0                                         # degrees from straight ahead to a front corner
TOP = S.WALL_FACE - S.CORNER - GAP - 3              # with a wall ahead the axle must be this far from the middle to turn


def sin(a):
    return math.sin(math.radians(a))


def cos(a):
    return math.cos(math.radians(a))


class MazeRunner(RouteFollower):
    memory = {}                                     # survives a restart with the button

    def __init__(self, *a):
        super().__init__(*a)
        self.found = []                             # on this straight piece, branches to the right: s of the axle
        self.on = None
        self.beside = None                          # on the way in: until which s, mm left of the tape, and where that was
        self.strict = True
        self.start = 0.0                            # s where this straight piece begins: nothing to look for before that
        self.prefer = self.memory.get("after", 0)

    # ------------------------------------------------------------------ the entrance
    def watch(self, l, r, s):
        """The left sensor rides on the left edge of the tape, so the right one only gets black at a branch to the right
        (or when the robot swerves: enter() finds that out)."""
        if self.beside and s < self.beside[0] and 0.15 < l < 0.85 and r < 0.35:
            self.beside = self.beside[0], self.p - APART / 2 + TAPE / 2 - S.SENSOR_AHEAD * sin(self.th - self.h), self.x, self.y
        if r > 0.6 and (l > 0.15 or self.p < 3 or self.on is not None):
            if self.on is None:
                self.on = s
        elif self.on is not None:
            at = self.on + TAPE / 2 - 2 + S.SENSOR_AHEAD         # 2: the filter in tick() is late
            if 9 < s - self.on < 45 and self.on_grid(at):
                self.found.append(at)
                del self.found[:-8]
            self.on = None

    def on_grid(self, at):
        """Branches are whole cells away from the last corner or gap. Not so: only a swerve or a dark spot."""
        if not self.node or not self.strict:
            return True
        return abs(at - self.snap(at)) < 50

    def snap(self, at):
        """The nearest place (as s of the axle) where a branch can be: whole cells away from the last corner, gap or station."""
        if not self.node:
            return at
        d = (self.x - self.node[0]) * cos(self.h) + (self.y - self.node[1]) * sin(self.h) + at - self.s
        return at - (d + S.CELL / 2) % S.CELL + S.CELL / 2

    def corner(self, side):
        self.found, self.start = [], self.s + 35
        return super().corner(side)

    def cross(self, side, x0, y0):
        self.found, self.start = [], self.s + 35
        return super().cross(side, x0, y0)

    def back_along(self, mm):
        """Backwards on the line. The right sensor rides in the middle of the tape, the left one beside it: a branch to the left shows
        clearly. Returns True at such a branch."""
        goal = max(self.s - mm, self.start)
        black, last_tape = 0, self.s
        end = time.ticks_add(self.last, int(2500 + 14 * abs(mm)))
        while self.tick() and self.s > goal and time.ticks_diff(end, self.last) > 0:
            self.locate()
            if self.tape():
                last_tape = self.s
            elif last_tape - self.s > 60:
                break
            axle = self.p - S.SENSOR_AHEAD * sin(self.th - self.h)      # how far the axle is beside its way
            self.drive(-min(S.SPEED if self.strict else 70, 40 + 3 * (self.s - goal)), self.h + clamp(0.7 * (axle - RIDE), 6))
            black = black - self.ds if self.l > (0.6 if self.strict else 0.45) and self.r > 0.3 else 0
            if black > (9 if self.strict else 7):
                self.hold = self.s
                return True
        self.hold = self.s
        return False

    def probe(self, d, side):
        """Goes to 53 mm before a branch that should be d mm ahead and looks. Returns the true distance, None = not seen.
        A branch 41 to 72 mm ahead can be seen."""
        if abs(d - 53) > 3:
            aside = self.p + TAPE / 2 - APART / 2 - S.SENSOR_AHEAD * sin(self.th - self.h)     # every turn on the spot shifts the robot
            self.go(d - 53, self.h + clamp(-57 * aside / (d - 53), 9), v=S.SLOW)
        self.turn(self.h)
        self.iv = self.ih = 0.0
        on = off = 0
        early = found = None
        end = time.ticks_add(self.last, 1500)
        while (self.th - self.h) * side < (46 if early and off < 2 else 41) and time.ticks_diff(end, self.last) > 0 and self.tick():
            self.drive(clamp(4 * (self.hold - self.s), 60), self.h + 50 * side, 80)
            t = (self.th - self.h) * side
            if t < 12 or (self.p < 9 if side > 0 else self.p - APART > -TAPE - 9):       # still over the main line
                continue
            black = (self.l if side > 0 else self.r) > 0.5
            on = on + 1 if black else 0
            if early is None:
                early = black                       # on the branch already: then its near edge counts
            off = 0 if black else off + 1
            if found is None and (off == 2 if early else on == 2):
                t -= self.rate * side * 0.02
                found = S.SENSOR_AHEAD * cos(t) - APART / 2 * sin(t) + (TAPE / 2 if early else -TAPE / 2)
        self.turn(self.h)
        return found

    def find_branch(self, at, side, tries=((0, 1), (0, -1), (-26, 1), (26, 1), (-26, -1), (26, -1))):
        """Looks for a branch near s = at, first on this side. Returns (exact s of the axle on the junction, side) or None."""
        # Beside the line stands the wall of the maze, 171 mm away, and a front corner of the turning robot reaches 174 mm. So look
        # first from 53 mm before the place: there 41 degrees are enough to bring the sensors over the branch.
        # The angle at which the sensor gets black also tells exactly where the branch is.
        d = None
        for shift, k in tries:
            d = self.probe(at + shift - self.s, side * k)       # a branch to the left makes the robot swerve: can look like one to the right
            if d is not None:
                side *= k
                break
        else:
            self.say("no branch here (%d)" % (at - self.s))
            return None
        return self.s + d, side

    def enter(self, at, side):
        """Axle to the junction, turn to the branch. Returns its side, 0 = there is none."""
        found = self.find_branch(at, side)
        if not found:
            return 0
        at, side = found
        self.go(at - self.s, self.h, v=S.SLOW)
        self.turn(self.h)
        self.rest()
        goal = self.h + 90 * side
        self.turn(goal)
        self.along = self.h                         # direction of the main route
        self.h = goal
        self.trust = 300000                         # the branch leaves the line at exactly 90 degrees
        self.p = APART / 2 - TAPE / 2
        self.say("maze branch to the " + ("left" if side > 0 else "right"))
        self.beside = self.s + 40, 0.0, self.x, self.y      # after that the sensors see the double bar, not the edge
        return side if self.follow() == "end" else 0

    def find_entrance(self):
        side = self.search()
        if not side:
            self.say("once more, slowly")
            self.strict = False
            self.found = []
            self.turn(self.h)
            self.p, self.trust = RIDE, 1500
            if self.follow() == "blocked":
                self.confirm()
                side = self.search()
            self.strict = True
        return side

    def search(self):
        """The last branch before the roadblock. To the right: noticed on the way. To the left: shows while driving back."""
        here, right = self.s, self.found[:]
        while self.s > max(here - 1350, self.start):
            while right and right[-1] > self.s + 60:
                right.pop()                         # already behind us
            at = right[-1] if right else here - 1350
            if self.s > at and self.back_along(self.s - at):
                if not self.on_grid(self.s + S.SENSOR_AHEAD + 2):
                    continue
                side = self.enter(self.s + S.SENSOR_AHEAD + 2, 1)
                if side:
                    return side
                self.back_along(110)
            elif right:
                right.pop()
                side = self.enter(at, -1)
                if side:
                    return side
            else:
                break
        return 0

    # ------------------------------------------------------------------ map and position
    def heading(self, k):
        a = self.hm + 90 * k * self.mirror
        return a + 360 * round((self.th - a) / 360)

    def anchor(self, u, w):
        self.u0, self.w0, self.x0, self.y0 = u, w, self.x, self.y

    def pos(self):
        dx, dy, c, s = self.x - self.x0, self.y - self.y0, cos(self.hm), sin(self.hm)
        return self.u0 + dx * c + dy * s, self.w0 + self.mirror * (dy * c - dx * s)

    def rel(self, k):
        """mm from the middle of this cell to the axle, in direction k."""
        u, w = self.pos()
        d = (u - S.CELL * (self.i + 1), w - S.CELL * self.j)[k % 2]
        return -d if k >= 2 else d

    def edge(self, i, j, k):
        a, b = STEP[k]
        if not (0 <= i + a < N and 0 <= j + b < N):
            return OPEN if (i, j, k) in ((0, N - 1, 2), (0, 0, 2)) else WALL
        return self.map.get((2 * i + a, 2 * j + b), 0)

    def mark(self, i, j, k, what):
        a, b = STEP[k]
        if 0 <= i + a < N and 0 <= j + b < N:
            self.map[2 * i + a, 2 * j + b] = what

    def distances(self):
        """Moves from every cell to the exit, when all walls that were not seen yet are open."""
        far = {(0, N - 1): 0}
        todo = [(0, N - 1)]
        for i, j in todo:
            for k in range(4):
                c = i + STEP[k][0], j + STEP[k][1]
                if 0 <= c[0] < N and 0 <= c[1] < N and c not in far and self.edge(i, j, k) != WALL:
                    far[c] = far[i, j] + 1
                    todo.append(c)
        return far

    # ------------------------------------------------------------------ senses
    def look(self):
        """Stands in front of an edge: wall or not? A wall also tells exactly where the robot is."""
        k = self.face
        near = S.WALL_FACE - S.SONAR_AHEAD          # reading from the middle of the cell
        for _ in range(3):
            d = self.ping(5)
            f = self.rel(k)
            if d > 230 or abs(d - (near - f)) < 45:
                break
        if d > 230:
            self.mark(self.i, self.j, k, OPEN)
            a, b = STEP[k]
            if abs(d - (near + S.CELL - f)) < 20 and 0 <= self.i + a < N and 0 <= self.j + b < N and not self.edge(self.i + a, self.j + b, k):
                self.mark(self.i + a, self.j + b, k, WALL)
            return OPEN
        self.mark(self.i, self.j, k, WALL)
        change = near - d - f                       # along k
        if abs(change) < 60:
            u, w = self.pos()
            if k >= 2:
                change = -change
            axis = k % 2
            far, turned = self.gone[1 - axis], self.turned[1 - axis]     # how far the robot went across since this was last known
            if abs(far) > 150 or abs(turned) > 9000:    # it came out beside its way: the direction was a little wrong
                dh = math.radians(self.correct(math.degrees(change) * self.mirror * (1 if axis else -1), far, turned))
                side = S.MAZE_SIDE * self.mirror * self.gone[axis] * math.sin(dh)     # the drive along k went beside its way as well
                if axis:
                    u -= side
                else:
                    w += side
            self.gone[1 - axis] = self.turned[1 - axis] = 0.0
            self.anchor(u + (0 if axis else change), w + (change if axis else 0))
        return WALL

    def correct(self, z, g, t):
        """A small Kalman filter. The direction the robot believes in is wrong by b degrees, plus e times every degree it turned
        since then (the gyro's scale). z = how far it came out beside its way, in mm * degrees; g = mm it went across,
        t = the same mm times the degrees it had turned. Then it corrects both, and counts the turns from here on."""
        pb, pc, pe = self.pk
        hb, he = pb * g + pc * t, pc * g + pe * t
        s = g * hb + t * he + 573.0 ** 2            # 10 mm
        b, e = hb * z / s, clamp(he * z / s, 0.04)
        self.pk = [pb - hb * hb / s + 0.3, pc - hb * he / s, max(1e-6, pe - he * he / s + 1e-6)]
        r = self.heading(self.face) - self.ref
        dh = clamp(b + e * r, 4)
        self.hm -= dh
        self.scale = S.GYRO_SCALE + clamp(self.scale * (1 + e) - S.GYRO_SCALE, 0.06)
        self.ref = self.heading(self.face)
        self.turned = [x - y * r for x, y in zip(self.turned, self.gone)]
        return dh

    # ------------------------------------------------------------------ movement in a cell
    def quarter(self, k):
        """Turn by 90 degrees. The front corners reach further than the wall is away, so it moves back a little while turning."""
        old = self.face
        h = self.heading(old)
        sign = self.mirror * (1 if (k - old) % 4 == 1 else -1)
        top = TOP if self.edge(self.i, self.j, old) != OPEN else 15
        side = self.edge(self.i, self.j, k) != OPEN
        f, g = self.rel(old), self.rel(k)
        if side and g > 0:                          # too near to that wall: first away from it
            m = (g + 2) / sin(25)
            if f + 0.9 * m > top:
                self.go(top - 0.9 * m - f, h, v=S.SLOW)
            self.turn(h - 25 * sign)
            self.go(m, h - 25 * sign, v=S.SLOW)
            f, g = self.rel(old), self.rel(k)
        if f > top + 2:
            self.go(top - f, h, v=S.SLOW)
        if side:
            # the corner on that side may come up to GAP from the wall while turning
            a = max(18, min(35, math.degrees(math.asin(min(1, (S.WALL_FACE - GAP - g) / S.CORNER))) - WIDE))
            m = (g - (S.WALL_FACE - S.CORNER - 2 * GAP)) / sin(a)
            if m > 4:
                self.turn(h + a * sign)
                self.go(-m, h + a * sign, v=S.SLOW)
        self.turn(h + 90 * sign)
        self.face = k

    def travel(self, k):
        """To the next cell in direction k, forwards or backwards, in the middle of the corridor."""
        ahead = k == self.face
        sign = 1 if ahead else -1
        h = self.heading(self.face)
        left = (self.face + self.mirror) % 4
        self.i += STEP[k][0]
        self.j += STEP[k][1]
        before = self.pos()
        stop = S.WALL_FACE - S.SONAR_AHEAD - TOP
        ping_at, echo = self.last, [9999.0] * 3
        target = TOP if ahead else 0.0              # along k
        end = time.ticks_add(self.last, 6000)
        self.iv = self.ih = 0.0
        while self.tick() and time.ticks_diff(end, self.last) > 0:
            rest = target - self.rel(k)
            if rest < 2:
                break
            self.drive(sign * min(S.MAZE_SPEED, 40 + 3 * rest), h - sign * clamp(0.4 * self.rel(left), 15))
            if ahead and rest < 200 and time.ticks_diff(self.last, ping_at) > 50:
                ping_at = self.last
                echo = [echo[1], echo[2], self.ping()]
                if sorted(echo)[1] < stop:
                    break
        self.hold = self.s
        self.turn(h)
        after = self.pos()
        r = h - self.ref
        for a in (0, 1):
            self.gone[a] += after[a] - before[a]
            self.turned[a] += (after[a] - before[a]) * r
        self.entries += 1

    # ------------------------------------------------------------------ the maze
    def solve(self):
        """From the entrance cell to the exit cell, facing out. False = no way."""
        rested, asked = self.last, 0
        while self.tick():
            here = self.i, self.j
            if time.ticks_diff(self.last, rested) > 6000:
                self.rest()
                rested = self.last
            if not self.edge(*here, self.face):
                self.look()
            elif self.edge(*here, self.face) == WALL and self.gone[1 - self.face % 2]:
                self.look()                         # a known wall: only to know the place
            if here == (0, N - 1):
                break
            far = self.distances()
            if here not in far:
                self.say("no way left: forgetting the map")
                if self.memory.get("forgot"):
                    return False
                self.memory["forgot"] = True
                self.map = {}
                continue
            blind = 0 if abs(self.gone[1]) > 900 else 1 if abs(self.gone[0]) > 900 else None
            if blind is not None and asked != self.entries:
                # three cells without seeing how far it is to the side: look at a wall there
                asked = self.entries
                sides = [k for what in (WALL, 0) for k in (blind, blind + 2) if self.edge(*here, k) == what]
                if sides and self.face % 2 != blind:
                    self.quarter(sides[0])
                    continue
            best = None
            for k in range(4):
                c = here[0] + STEP[k][0], here[1] + STEP[k][1]
                what = self.edge(*here, k)
                if what == WALL or c not in far:
                    continue
                turns = (0, 1, 0 if what == OPEN else 2, 1)[(k - self.face) % 4]
                value = far[c] * 10 + turns * 2 + (0 if what == OPEN else 1)
                if best is None or value < best[0]:
                    best = value, k, what, turns
            _, k, what, turns = best
            if (k - self.face) % 4 == 2 and what != OPEN:
                # half a turn in two parts, always back towards the direction it came in: turning on and on adds up the gyro's error
                self.quarter((self.face + (-1 if (self.th - self.hm) * self.mirror > 45 else 1)) % 4)
            elif turns == 1:
                self.quarter(k)
            else:
                self.travel(k)
                self.say("cell %d %d" % (self.i, self.j))
        else:
            return False
        if abs(self.gone[0]) > 500 and self.face != 1:      # not sure how far to the side: the wall of the corner cell tells
            if self.face == 3:
                self.quarter(0)
            self.quarter(1)
            self.look()
        while self.face != 2:
            self.quarter(2 if self.face % 2 else 1)
        return True

    def leave(self):
        """Over the double bar to the main route and away from the roadblock."""
        self.rest()
        self.h = h = self.heading(2)
        self.grid = self.hm                         # the walls of the maze showed where the grid is
        left = (2 + self.mirror) % 4
        side = -self.mirror
        self.travel_out(h, left)
        self.p = clamp(self.rel(left), 45) + APART / 2 - TAPE / 2
        for _ in range(4):
            self.trust = 1500
            if self.follow() != "end":
                return False
            u = self.pos()[0] + self.s - self.end_at         # where the tape ended
            if u < 70:
                break
            self.hold = self.s                      # beside the line: look for it left and right
            for goal in (20, -20):
                if self.turn(self.h + goal, True):
                    self.p = (0.0 if self.l > self.r else APART) - (TAPE if goal > 0 else 0)
                    break
            else:
                self.turn(self.h)
                self.end_at = self.s + self.pos()[0] + TAPE / 2
                break
        self.turn(self.h)
        self.go(self.end_at - 30 - self.s, self.h)
        if not self.turn(self.h + 92 * side, True):
            self.turn(self.h + 115 * side, True)
        self.corner(side)
        self.bend, self.trust = 0, 1500             # the direction after the maze is not sure: learn it again
        return True

    def travel_out(self, h, left):
        end = time.ticks_add(self.last, 5000)
        while self.tick() and time.ticks_diff(end, self.last) > 0 and self.rel(2) < 230:
            self.drive(S.SLOW, h - clamp(0.4 * self.rel(left), 15))
            if self.rel(2) > 60 and self.tape():
                break

    def maze(self, resume=False):
        gc.collect()
        self.limit = S.MAZE_SECONDS * 1000
        self.map, self.gone, self.turned, self.entries = {}, [0.0, 0.0], [0.0, 0.0], 1
        self.pk = [S.MAZE_HEADING ** 2, 0.0, S.MAZE_SCALE ** 2]    # how unsure: b in degrees squared, -, e squared
        self.memory["forgot"] = False
        self.i = self.j = self.face = 0
        if resume:                                  # put by hand into the entrance, line sensors on the outer bar
            self.mirror = self.memory["side"]
            self.hm = self.th
            self.anchor(S.CELL / 2 - S.SENSOR_AHEAD, 0)
        else:
            self.mirror = self.find_entrance()
            if not self.mirror:
                self.say("maze entrance not found")
                return False
            # find_entrance() turned to this side of the main route; the route goes on to the other side of the way in
            self.mirror = -self.mirror
            self.memory.update(side=self.mirror, after=self.mirror * -1, white=self.white, black=self.black, scale=self.scale)
            self.hm = self.h
            self.anchor(0, 0)
            _, w, x, y = self.beside
            w = (w + (self.y - y) * cos(self.h) - (self.x - x) * sin(self.h)) * self.mirror
            self.beside = None
            self.anchor(S.CELL / 2 + TAPE / 2 + self.s - self.end_at, clamp(w, 25))
        self.ref = self.hm
        self.i = -1
        self.travel(0)
        self.entries = 1
        self.say("in the maze")
        begin = self.last
        if not self.solve():
            self.say("maze not solved")
            return False
        self.say("maze solved: %d cells, %d s, gyro scale %.4f" % (self.entries, time.ticks_diff(self.last, begin) // 1000, self.scale))
        return self.leave()

    def limit_after(self):
        return S.RUN_SECONDS

    # ------------------------------------------------------------------ the whole route
    def run(self, resume=False):
        if resume and "side" in self.memory:
            self.white, self.black = self.memory["white"], self.memory["black"]
            self.scale = self.memory.get("scale", self.scale)
            result = "maze"
        else:
            result = "end" if self.calibrate() else "lost"
            if result == "end":
                result = self.follow()
        through = False
        while True:
            if result == "end":
                if not self.line_ended():
                    result = "lost"
                    break
            elif result == "branch":                # only mission.py stops at branches
                self.at_branch()
            elif result == "maze" or (result == "blocked" and not through):
                if result == "blocked":
                    self.confirm()
                if not self.maze(result == "maze"):
                    result = "lost in the maze"
                    break
                through = self.past = True
                # after 5 minutes every 2 s cost a point, more than the rest of the way can earn
                self.limit = max(self.limit_after() * 1000, time.ticks_diff(self.last, self.begin) + 6000)
                self.say("on the line behind the maze")
            else:
                break
            result = self.follow()
        if result == "finish":
            self.go(15, self.th)
        self.stop()
        each = time.ticks_diff(self.last, self.begin) / max(1, self.rounds)
        skid = 100 * self.lost / self.rolled if self.rolled else 0
        self.say("result: %s; left wheel lost %.1f %% by skidding; %.0f ms per round" % (result, skid, each))
        return result

    def confirm(self):
        """Rulebook: LED on for at least 1 s while the front stands 100 to 300 mm from the roadblock."""
        # backwards at a small angle, so that the sensors come to where back_along() wants them
        mm = max(50, min(150, S.STAND_OFF - self.ping(5)))
        self.go(-mm, self.h + clamp(math.degrees((self.p - RIDE) / mm), 15), v=S.SLOW)
        self.turn(self.h)
        self.stop()
        self.say("roadblock; branches %s" % [round(a - self.s) for a in self.found])
        if self.board:
            self.board.led_on()
            time.sleep_ms(1500)
            self.board.led_off()
            self.next = time.ticks_ms()
