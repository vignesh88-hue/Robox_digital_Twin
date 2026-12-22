# ROBOX 2026: the whole mission. Adds the basket and the mission states to maze.py.
#
# Used from the rulebook: the first side branch of the route is the pick station, the first one behind the maze the drop station;
# a stop bar lies across the branch 175 mm from the line, the middle of basket or drop zone is 350 mm from it.
# The arm sits at the back, so the robot backs into the station. The line sensors in front then stand right on the stop bar.
import math
import time

import settings as S
from maze import MazeRunner, cos, sin
from route_follower import APART, TAPE, clamp

STATION = 350.0                 # line to the middle of the basket
AHEAD = 24.0                    # turning in two steps, so that no front corner reaches the arena wall opposite the station


class Mission(MazeRunner):
    # memory (survives a restart with the button): picked, delivered, through, side ...

    def __init__(self, *a, servo=None):
        super().__init__(*a)
        self.servo = servo
        self.name = ""
        self.quiet = 60.0                           # no branch before this s: just behind a corner, a gap or a station
        self.lon = self.ron = self.wait = None
        self.fast = self.mid = self.off = 0.0
        self.wrong = 0
        self.state("SELF_TEST")

    def state(self, name):
        """The mission progress monitor: one line for every change of state."""
        if name != self.name:
            self.name = name
            self.say("STATE " + name)

    # ------------------------------------------------------------------ side branches on the way
    def wanted(self):
        """Is the next side branch a station?"""
        m = self.memory
        if not self.servo or m.get("delivered") or self.wrong > 6:
            return None
        if not m.get("picked"):
            return None if self.past or m.get("missed") else "pick"
        return "drop" if self.past or S.PRACTICE else None

    def watch(self, l, r, s):
        super().watch(l, r, s)
        if s < self.quiet or not self.wanted():
            self.lon = self.ron = self.wait = None
            return False
        # a swerve of the robot looks like a branch too, but then the robot itself has moved sideways
        off = (self.y * cos(self.h) - self.x * sin(self.h)) + S.SENSOR_AHEAD * sin(self.th - self.h)
        if self.lon is None and self.ron is None:
            self.mid += (off - self.mid) * min(1.0, self.ds / 50) if abs(off - self.mid) < 30 else off - self.mid
            self.off = 0.0
        elif abs(off - self.mid) > abs(self.off):
            self.off = off - self.mid
        # to the left: the sensor that rides on the edge of the tape gets black at once. A swerve comes slowly.
        if l < 0.65:
            self.fast = s
            if self.lon is not None and 8 < s - self.lon < 45:
                self.mark_branch((self.lon + s) / 2, 1)
            self.lon = None
        elif l > 0.85 and self.lon is None and s - self.fast < 9:
            self.lon = self.fast
        if r > 0.6:
            if self.ron is None:
                self.ron = s
        elif self.ron is not None:
            if 8 < s - self.ron < 45:
                self.mark_branch((self.ron + s) / 2, -1)
            self.ron = None
        # a corner looks the same, but there the tape ends
        if self.wait and s - self.wait[0] > 28 and self.tape():
            return True
        return False

    def mark_branch(self, at, side):
        if self.on_grid(at + S.SENSOR_AHEAD):
            self.wait = at, side, self.off

    def corner(self, side):
        self.quiet, self.wait = self.s + 90, None
        self.state("LINE_FOLLOWING")
        return super().corner(side)

    def at_branch(self):
        at, side, off = self.wait
        self.wait = self.lon = self.ron = None
        what = self.wanted()
        self.state("PICKUP_STATION" if what == "pick" else "DROP_STATION")
        self.hold = self.s
        # a dark spot just before the branch gives a wrong place, the grid gives the right one within a few mm
        at += S.SENSOR_AHEAD
        grid = self.snap(at)
        self.say("branch? side %d, %.0f from the grid, sideways %.1f" % (side, at - grid, off))
        tries = [(0, 1), (0, -1), (-26, 1), (26, 1), (-26, -1), (26, -1)]
        if abs(at - grid) > 35:
            tries[2:2] = [(at - grid, 1), (at - grid, -1)]
        found = self.find_branch(grid, side, tries)
        got = self.station(what, *found) if found else False
        if got is None:                             # not a branch: this is a corner of the line
            # first 30 degrees without looking: the sensors may still be over the tape the robot came on, and a turn that
            # stops there at once leaves the robot facing the old way (Gazebo, level 3 and 4). Then the other side.
            for k in (found[1], -found[1]):
                self.turn(self.h + 30 * k)
                if self.turn(self.h + 100 * k, True):
                    return self.corner(k)
                self.turn(self.h)
            self.say("no line on either side")
            return self.corner(found[1])
        if got:
            self.memory["picked" if what == "pick" else "delivered"] = True
            self.wrong = 0
        else:
            self.wrong += 1
            self.say("no station here")
        if found:                                   # s counted the way into the station as well
            at, side = found
            now = self.s + (self.node[0] - self.x) * cos(self.h) + (self.node[1] - self.y) * sin(self.h)
            self.start += now - at
            self.found = [b + now - at for b in self.found if b < at - 60] + ([now] if side < 0 else [])
        self.on = None
        self.quiet = self.s + 60
        self.state("BASKET_CARRYING" if self.memory.get("picked") and not self.memory.get("delivered") else "LINE_FOLLOWING")

    # ------------------------------------------------------------------ in the station
    def arm(self, angle, speed=0):
        """speed in degrees per second, 0 = as fast as the servo can."""
        now = self.memory.get("arm", S.ARM_STOW)
        steps = int(abs(angle - now) * 50 / speed) if speed else 1
        for k in range(1, steps + 1):
            self.servo.set_angle(now + (angle - now) * k / steps)
            if speed:
                self.tick()
                self.tick()
        self.memory["arm"] = angle

    def station(self, what, at, side):
        """at = s of the axle on the junction. Backs in, takes or leaves the basket and comes back to the line.
        Returns True = done, False = no station, None = no branch but a corner."""
        h = self.h
        d = at - self.s
        jx, jy = self.x + d * cos(h), self.y + d * sin(h)
        half = h - 40 * side
        # first look 20 mm before the junction (sensors 50 mm past it): at a corner the robot stops here, as far from the
        # arena wall as at any other corner (Gazebo: the front touched the arena wall when it went on to the junction)
        self.go(d - 20, h, v=S.SLOW)
        if not self.tape() and not self.turn(h + 12, True) and not self.turn(h - 12, True):
            self.turn(h)
            self.say("the line does not go on: a corner")
            return None
        self.turn(h)
        self.go(20 + AHEAD, h, v=S.SLOW)
        self.turn(half)
        self.go(-31, half, v=S.SLOW)
        self.h = back = h - 90 * side               # the back of the robot points into the branch
        self.turn(back)
        self.rest()
        c, n = cos(back), sin(back)

        def deep():
            return -(self.x - jx) * c - (self.y - jy) * n

        aside = (self.y - jy) * c - (self.x - jx) * n
        self.p = aside + APART / 2 - TAPE / 2 + S.SENSOR_AHEAD * sin(self.th - back)
        goal = STATION - S.HOOK_BEHIND
        limit, bar, seen, low = goal + 25, None, 0, what == "drop"
        looked, last = False, 0.0                   # how deep the last tape was
        self.iv = self.ih = 0.0
        end = time.ticks_add(self.last, 9000)
        while self.tick() and time.ticks_diff(end, self.last) > 0:
            x = deep()
            if x > S.SENSOR_AHEAD + 30:
                if self.l > 0.6 and self.r > 0.6 and x > 200:
                    if bar is None:
                        bar = x                     # the edge of the stop bar: now the distance to the basket is known exactly
                        limit = x - 1.5 + goal - (175 - TAPE / 2 + S.SENSOR_AHEAD)
                else:
                    self.locate()
                if self.tape():
                    seen, last = seen + 1, x
            if x > 112 and seen < 3 and not looked:     # beside the tape: look left and right
                looked = True
                self.hold = self.s
                for a in (12, -12):
                    if self.turn(back + a, True):
                        self.p = (0.0 if self.l > self.r else APART) - (TAPE if a > 0 else 0)
                        break
            if x > 170 and seen < 5:
                break                               # no tape: this is no station
            if not low and x > 95:
                self.arm(S.ARM_PICK)
                low = True
            if x > limit - 1:
                break
            axle = self.p + (5 if x < 150 else 1.5) - S.SENSOR_AHEAD * sin(self.th - back)      # left sensor a little inside the edge of the tape
            v = min(S.SLOW, 25 + 3 * (limit - x)) if x > 60 else S.SLOW
            self.drive(-v, back + clamp(1.3 * axle, 9))
        self.hold = self.s
        self.stop()
        # tape that goes on and on is the main line, a bar 35 mm too early the double bar of the maze
        ok = seen >= 5 and (bar > 175 + S.SENSOR_AHEAD - TAPE / 2 - 18 if bar else deep() - last > 8 and last > 190)
        if not ok:
            self.say("in the branch: %.0f deep, tape seen %d times, last at %.0f, bar %s, %.1f beside" % (deep(), seen, last, bar, axle))
        if bar and not ok:
            self.say("bar at %d mm: this is the maze" % bar)
            if what == "pick":
                self.memory["missed"] = True
        if ok:
            self.say("station: %.0f deep, stop bar %s, direction %.1f, %.1f beside the line" % (deep(), bar and round(bar), self.th - back, axle))
            if bar is None:
                self.say("stop bar not seen, but the tape ended")
            self.state("BASKET_PICKUP" if what == "pick" else "BASKET_DELIVERY")
            if what == "pick":
                self.arm(S.ARM_CARRY, 60)
            else:
                self.arm(S.ARM_RELEASE, 60)
            for _ in range(30):
                self.tick()
        elif what == "pick":
            self.arm(S.ARM_STOW)
        self.iv = self.ih = 0.0
        if ok and what == "drop":
            self.go(60, self.th, v=50)              # the hook slides out of the handle
            self.arm(S.ARM_STOW)
        x0, y0 = self.x, self.y
        self.go(max(10, deep() - 20), back, v=S.SLOW)
        self.turn(half)
        self.go(31, half, v=S.SLOW)
        self.h = h
        self.turn(h)
        self.rest()
        self.p = (self.y - jy) * cos(h) - (self.x - jx) * sin(h) + APART / 2 - TAPE / 2 + S.SENSOR_AHEAD * sin(self.th - h)
        self.trust = 1500
        self.node = jx, jy
        return ok

    def limit_after(self):
        return 430 if self.memory.get("picked") and not self.memory.get("delivered") else S.RUN_SECONDS      # delivering earns 40

    # ------------------------------------------------------------------ names of the states around the methods of maze.py
    def calibrate(self):
        if self.servo and "arm" not in self.memory:
            self.arm(S.ARM_STOW)
        ok = super().calibrate()
        if ok and S.START_NODE:
            self.node = self.x + S.START_NODE * cos(self.h), self.y + S.START_NODE * sin(self.h)
        self.state("LINE_FOLLOWING" if ok else "ERROR_RECOVERY")
        return ok

    def cross(self, side, x0, y0):
        self.quiet, self.wait = self.s + 1000, None
        self.state("GAP_NAVIGATION")
        found = super().cross(side, x0, y0)
        self.quiet = self.s + 60
        if found:
            self.state("LINE_FOLLOWING")
        return found

    def line_ended(self):
        self.wait = self.lon = self.ron = None
        self.state("GAP_DETECTION")                 # corner or gap?
        x, y, s = self.x, self.y, self.s
        for again in (True, False):
            if super().line_ended():
                self.state("LINE_FOLLOWING")
                return True
            self.state("ERROR_RECOVERY")
            if again:                               # back to where the tape ended and once more
                far = math.sqrt((self.x - x) ** 2 + (self.y - y) ** 2)
                if far > 20:
                    a = math.degrees(math.atan2(y - self.y, x - self.x))
                    a += 360 * round((self.th - a) / 360)
                    self.turn(a)
                    self.go(far, a)
                self.turn(self.h)
                self.end_at += self.s - s
        return False

    def confirm(self):
        self.state("ROADBLOCK_DETECTION")           # the sonar saw something on the tape: stand still and look again
        self.state("ROADBLOCK_CONFIRMATION")
        super().confirm()

    def find_entrance(self):
        self.state("RETURN_TO_MAZE")
        if self.servo and not self.memory.get("picked"):
            self.memory["missed"] = True            # the pick station lies behind us
        side = super().find_entrance()
        self.state("MAZE_ENTRANCE" if side else "ERROR_RECOVERY")
        return side

    def solve(self):
        self.state("MAZE_MAPPING")
        self.memory["at"] = "maze"
        ok = super().solve()
        self.state("MAZE_EXIT" if ok else "ERROR_RECOVERY")
        return ok

    def distances(self):
        far = super().distances()
        if self.name == "MAZE_MAPPING":             # is the whole way to the exit known already?
            i, j = self.i, self.j
            while (i, j) in far and far[i, j]:
                for k, (a, b) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
                    if far.get((i + a, j + b), 99) == far[i, j] - 1 and self.edge(i, j, k) == 1:
                        i, j = i + a, j + b
                        break
                else:
                    return far
            self.state("MAZE_SOLVING")
        return far

    def leave(self):
        ok = super().leave()
        self.memory["at"] = "line"
        self.memory["through"] = True
        self.state("LINE_REACQUISITION" if ok else "ERROR_RECOVERY")
        return ok

    def run(self, resume=False):
        """resume = go on at the last checkpoint after a restart; otherwise everything starts from the beginning."""
        m = self.memory
        if not resume:
            arm = m.get("arm")
            m.clear()
            if arm is not None:
                m["arm"] = arm
        else:
            self.say("going on; %s" % m)
        self.past = bool(m.get("through"))
        result = super().run(resume and m.get("at") == "maze")
        if result == "finish":
            self.state("FINISH_DETECTION")
        self.state("MISSION_COMPLETE" if result == "finish" else "ERROR_RECOVERY")
        return result
