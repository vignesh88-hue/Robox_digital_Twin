# ROBOX 2026, phase 6: follow the line, take the corners, cross the gaps around the obstacle.
# Runs unchanged on the XRP (MicroPython) and in the simulation. Change numbers in settings.py only.
#
# Made for a robot whose left wheel skids:
#   - which way it points comes from the gyro, never from the wheels
#   - how far it went comes from the right wheel (GOOD_WHEEL) plus the gyro
#   - while turning on the spot the right wheel is watched, so that the robot does not creep away
# Black and white are measured at the start, so no fixed values are needed.
import gc
import math
import time
from array import array

import settings as S

TAPE = 19.0             # mm, width of the tape
APART = S.SENSORS_APART
SPOT = 5.0              # mm of floor that one sensor sees
STEER = 2.0             # degrees of steering for every mm beside the line
                        # The left sensor rides on the left edge of the tape: there black always means "too far right"
                        # and white "too far left". In the middle of the tape, or between the sensors, nothing would show.
BEFORE_END = 30.0       # the axle stops this far before the end of the tape: the front corners swing 174 mm wide,
                        # and an arena wall is only 175 mm from the middle of the line


def clamp(x, limit):
    return -limit if x < -limit else limit if x > limit else x


class Stopped(Exception):
    """The user button was pressed during the run (for a restart)."""


class RouteFollower:
    prefer = 0
    past = False            # True behind the maze: there is no roadblock any more

    def watch(self, l, r, s):
        """maze.py notes the side branches here."""

    def __init__(self, left_motor, right_motor, imu, reflectance, rangefinder, board=None, seconds=300):
        self.lm, self.rm, self.imu, self.ir, self.sonar = left_motor, right_motor, imu, reflectance, rangefinder
        self.limit = seconds * 1000
        self.begin = self.last = self.next = time.ticks_ms()
        self.board = board
        self.button = getattr(board, "is_button_pressed", None)
        self.good = {"right": 1, "left": -1, "both": 0}[S.GOOD_WHEEL]
        self.power = 1.0
        try:
            self.power = min(1.6, 6.0 / max(3.5, board.get_battery_voltage()))
        except AttributeError:
            pass
        self.x = self.y = self.s = 0.0              # mm since the start; s counts forward travel
        self.v = self.rate = 0.0
        self.yaw = self.imu.get_yaw()
        self.creep = 0.0                            # degrees per second that the gyro turns while the robot stands still
        self.scale, self.bends = S.GYRO_SCALE, 0    # every corner of the line is exactly 90 degrees: learn() improves the scale there
        self.bend, self.sure, self.bent = 0, False, -999
        self.node = None                            # the last corner or gap: the field is a grid of 350 mm
        self.th = self.yaw * self.scale
        self.cl, self.cr = self.lm.get_position(), self.rm.get_position()
        self.rolled = self.lost = 0.0               # left wheel: mm turned, mm of that lost by skidding
        self.iv = self.ih = 0.0
        self.white = [0.0, 0.0]
        self.black = [1.0, 1.0]
        self.l = self.r = 0.0
        self.h = self.th                            # direction of the line we are on
        self.grid = self.th                         # calibrate() sets it from the start line
        self.trust = 7000                           # in that direction: 7000 = about 2 degrees, 1500 = about 5
        self.p = 0.0                                # mm: left sensor to the left edge of the tape, positive = left of it
        self.rounds = 0
        self.hold = 0.0                             # turning on the spot keeps the robot at this s

    # ------------------------------------------------------------------ senses, every LOOP_MS
    def tick(self):
        wait = time.ticks_diff(self.next, time.ticks_ms())
        if wait > 0:
            time.sleep_ms(wait)
        now = time.ticks_ms()
        self.next = time.ticks_add(now, S.LOOP_MS)
        if self.button and self.button():
            self.lm.set_effort(0)
            self.rm.set_effort(0)
            raise Stopped
        dt = max(1, time.ticks_diff(now, self.last)) / 1000
        self.last = now
        self.rounds += 1
        yaw = self.imu.get_yaw()
        th = self.th + (yaw - self.yaw) * self.scale - self.creep * dt
        self.yaw = yaw
        cl, cr = self.lm.get_position(), self.rm.get_position()
        dl, dr = (cl - self.cl) * S.MM_PER_COUNT_WHEEL, (cr - self.cr) * S.MM_PER_COUNT_WHEEL
        turned = math.radians(th - self.th)
        half = S.WHEEL_TRACK / 2 * turned
        ds = dr - half if self.good > 0 else dl + half if self.good < 0 else (dl + dr) / 2
        self.rolled += abs(dl)
        self.lost += (dl - (ds - half)) * (1 if dl > 0 else -1)
        middle = math.radians((th + self.th) / 2)
        self.x += ds * math.cos(middle)
        self.y += ds * math.sin(middle)
        self.s += ds
        a = min(1.0, dt / 0.04)
        self.v += a * (ds / dt - self.v)
        self.rate += a * ((th - self.th) / dt - self.rate)
        away = math.radians(th - self.h)
        self.p += ds * math.sin(away) + (S.SENSOR_AHEAD * math.cos(away) - APART / 2 * math.sin(away)) * turned
        self.th, self.cl, self.cr, self.dt, self.ds = th, cl, cr, dt, ds
        raw = self.ir.get_left(), self.ir.get_right()
        n = [(raw[i] - self.white[i]) / (self.black[i] - self.white[i]) for i in (0, 1)]
        self.l += 0.5 * (min(1.3, max(-0.3, n[0])) - self.l)
        self.r += 0.5 * (min(1.3, max(-0.3, n[1])) - self.r)
        if self.r < S.SEEN and self.l < 1.4 and ds > 0:         # the floor is not equally bright everywhere
            shift = clamp(raw[1] - self.white[1], 0.02) * ds / 150
            for i in (0, 1):
                self.white[i] += shift
                self.black[i] += shift
        return time.ticks_diff(now, self.begin) < self.limit

    def say(self, text):
        t = time.ticks_diff(time.ticks_ms(), self.begin) / 1000
        print("%6.1f s  %s" % (t, text))

    def tape(self):
        return self.l > S.SEEN or self.r > S.SEEN

    def locate(self):
        """Corrects p, which tick() keeps up to date from the movement, with what the two sensors see."""
        if self.l > S.SEEN and self.r > S.SEEN:
            return                                  # a crossing or the finish says nothing about the side
        for n, at in ((self.l, 0.0), (self.r, APART)):
            q = self.p - at                         # this sensor is on the tape between -TAPE and 0
            if n > S.SEEN:
                q = min(2.0, max(-TAPE - 2.0, q))
                if n > 0.85:                        # well on the tape
                    q += 0.8 * (min(-2.5, max(2.5 - TAPE, q)) - q)
                else:                               # on an edge: take the nearer one
                    a = (0.5 - n) * SPOT
                    q += 0.4 * ((a if abs(q - a) < abs(q + TAPE + a) else -TAPE - a) - q)
                self.p = q + at
                return
        for at in (0.0, APART):                     # both on the floor, so not on the tape
            q = self.p - at
            if -TAPE - 2.5 < q < 2.5:
                self.p += 0.8 * ((2.5 if q > -TAPE / 2 else -TAPE - 2.5) - q)

    def ping(self, n=1):
        """mm to whatever is ahead, 9999 = nothing. n > 1: stand still and take the middle one of n readings."""
        d = []
        if n > 1:
            self.lm.set_effort(0)
            self.rm.set_effort(0)
        for _ in range(n):
            if n > 1:                               # XRPLib repeats the last answer when asked again within 3 ms, and the
                for _ in range(5):                  # old echo has to fade away
                    self.tick()
            echo = getattr(self.sonar, "echo", None)    # still high: no echo came to the ping before, so nothing is near
            cm = 65535 if echo is not None and echo.value() else self.sonar.distance()
            d.append(9999.0 if cm > 400 else cm * 10 - S.SONAR_OFFSET)
        return sorted(d)[n // 2]

    # ------------------------------------------------------------------ movement
    def drive(self, v, heading, max_rate=None):
        """One step: forward speed in mm/s while turning to a heading. v = 0 turns on the spot."""
        e = heading - self.th
        want = clamp(6 * e, max_rate or S.TURN_RATE)
        self.ih = clamp(self.ih + 1.5 * e * self.dt, 25) if abs(e) < 12 else self.ih
        turn = math.radians(want + 0.5 * (want - self.rate) + self.ih) * S.WHEEL_TRACK / 2
        self.iv = clamp(self.iv + 2.5 * (v - self.v) * self.dt, 120)
        push = v + 0.6 * (v - self.v) + self.iv
        for motor, w, dead in ((self.lm, push - turn, S.DEADBAND_L), (self.rm, push + turn, S.DEADBAND_R)):
            effort = dead * clamp(w / 15, 1) + w / S.SPEED_AT_FULL
            motor.set_effort(clamp(effort * self.power, 1))

    def stop(self):
        self.lm.set_effort(0)
        self.rm.set_effort(0)
        self.iv = 0.0
        for _ in range(10):
            self.tick()

    def rest(self):
        """Stand still for a moment. Whatever the gyro turns now is its own error: subtract that from here on."""
        self.lm.set_effort(0)
        self.rm.set_effort(0)
        self.iv = 0.0
        end = time.ticks_add(self.last, 1200)
        yaw, begin, before = self.yaw, self.last, 99.0
        while time.ticks_diff(end, self.last) > 0:
            cl, cr = self.cl, self.cr
            self.tick()
            t = time.ticks_diff(self.last, begin)
            if self.cl != cl or self.cr != cr:      # still rolling
                before = 99.0
            elif t < 150:
                continue
            else:
                # the wheels stand, but the robot may still slide: only two equal readings in a row count
                error = (self.yaw - yaw) * self.scale * 1000 / t
                if abs(error - before) < 0.15 and abs(error) < 1.5:
                    change = (error + before) / 2 - self.creep
                    if self.s == 0:                 # before the start nothing slides
                        self.creep += change
                    elif abs(change) < 0.3:         # the gyro changes slowly; more than this is the robot sliding
                        self.creep += change / 2
                    return
                before = error
            yaw, begin = self.yaw, self.last

    def turn(self, heading, watch=False):
        """Turn on the spot. watch: also stop when tape shows up; returns True then."""
        self.iv = self.ih = 0.0
        good, end = 0, time.ticks_add(self.last, 4000)
        while good < 4 and time.ticks_diff(end, self.last) > 0 and self.tick():
            self.drive(clamp(4 * (self.hold - self.s), 60), heading)
            good = good + 1 if abs(heading - self.th) < 2 and abs(self.rate) < 20 else 0
            if watch and self.tape():
                return True
        self.iv = self.ih = 0.0
        return False

    def go(self, mm, heading, until_tape=False, v=None):
        """Straight on for mm (negative = backwards), keeping to the straight line through this point."""
        x0, y0, a = self.x, self.y, math.radians(heading)
        v = v or S.SPEED
        end = time.ticks_add(self.last, int(2000 + 2500 * abs(mm) / v))      # never push against something for long
        while self.tick() and time.ticks_diff(end, self.last) > 0:
            dx, dy = self.x - x0, self.y - y0
            along, side = dx * math.cos(a) + dy * math.sin(a), dy * math.cos(a) - dx * math.sin(a)
            left = abs(mm) - (along if mm > 0 else -along)
            self.hold = self.s + (left if mm > 0 else -left)
            if left < 2:
                break
            speed = min(v, 40 + 3 * left)
            self.drive(speed if mm > 0 else -speed, heading - clamp(0.4 * side, 15) * (1 if mm > 0 else -1))
            if until_tape and self.tape():
                self.hold = self.s
                return True
        return False

    # ------------------------------------------------------------------ start
    def calibrate(self):
        """Look left and right over the line: how bright are floor and tape, and where does the line point?"""
        start = self.th
        size, n, second = 400, 0, 0
        reading = array("f", bytes(8 * size))       # left and right behind each other; fixed size, the robot has little memory
        angle = array("f", bytes(4 * size))
        for goal in (start + 35, start - 35):
            second = n
            end = time.ticks_add(self.last, 5000)
            while abs(goal - self.th) > 3 and time.ticks_diff(end, self.last) > 0 and self.tick():
                self.drive(0, goal, 70)
                if n < size:
                    reading[2 * n], reading[2 * n + 1], angle[n] = self.ir.get_left(), self.ir.get_right(), self.th
                    n += 1
        self.rest()
        middle, found = 0.0, n > second + 10
        for i in (0, 1):
            values = sorted([reading[2 * k + i] for k in range(n)])
            if found:
                self.white[i] = values[n * 3 // 10]
                top = values[n * 19 // 20:]
                self.black[i] = sum(top) / len(top)
            if not found or self.black[i] - self.white[i] < 0.02:
                self.say("no tape found at the start")
                return False
            half = (self.black[i] + self.white[i]) / 2
            total = count = 0
            for k in range(second, n):
                if reading[2 * k + i] > half:
                    total, count = total + angle[k], count + 1
            if not count:
                self.say("no tape found at the start")
                return False
            middle += total / count / 2
            del values
        gc.collect()
        if S.SPIN_CHECK:
            self.spin(middle)
        self.h = self.grid = middle               # every line of the field runs at a multiple of 90 degrees to this one
        self.turn(self.h)
        self.p = APART / 2 - TAPE / 2
        self.say("floor %.3f %.3f, tape %.3f %.3f" % (self.white[0], self.white[1], self.black[0], self.black[1]))
        return True

    def spin(self, middle):
        """One whole turn on the spot, on in the direction of the last look: the line shows up again after exactly 360 degrees.
        What the gyro reads instead tells its scale (the real robot read 91.4 for 90 degrees)."""
        half = [(self.black[i] + self.white[i]) / 2 for i in (0, 1)]
        total, count = [0.0, 0.0], [0, 0]
        far = middle - 360
        end = time.ticks_add(self.last, 9000)
        while self.th > far - 40 and time.ticks_diff(end, self.last) > 0 and self.tick():
            self.drive(0, far - 60, 70)
            if abs(self.th - far) < 40:
                for i, n in ((0, self.ir.get_left()), (1, self.ir.get_right())):
                    if n > half[i]:
                        total[i], count[i] = total[i] + self.th, count[i] + 1
        self.rest()
        if min(count) < 3:
            self.say("spin: the line was not seen again")
            return
        k = 720 / (2 * middle - total[0] / count[0] - total[1] / count[1])
        if abs(k - 1) > 0.06:
            self.say("spin: %.1f degrees for one turn, not used" % (360 / k))
            return
        self.scale = S.GYRO_SCALE + clamp(self.scale * k - S.GYRO_SCALE, 0.06)
        self.th = middle + (self.th - middle) * k + 360
        self.bends = 4                              # learn() changes it only a little from now on
        self.say("spin: %.1f degrees for one turn, scale %.4f" % (360 / k, self.scale))

    # ------------------------------------------------------------------ on the line
    def follow(self):
        """Keeps the left sensor on the left edge of the tape. Returns "end", "finish", "blocked", "branch" (mission.py) or "time"."""
        begin = last_tape = both = left_black = right_white = self.s
        near, ping_at, echo = False, self.last, [9999.0] * 3
        h0, x0, y0 = self.h, self.x, self.y
        a = math.radians(h0)
        n = su = sw = suu = suw = 0.0                   # for the straight line through all places where the edge was seen
        mark = self.s
        while self.tick():
            l, r, s = self.l, self.r, self.s
            if self.tape():
                last_tape = s
            elif s - last_tape > S.END_AFTER:
                self.end_at = last_tape + S.SENSOR_AHEAD    # as s of the axle
                self.learn(h0, n and suu - su * su / n)
                return "end"
            if not (l > S.SEEN and r > S.SEEN):
                both = s
            elif s - both > S.FINISH_AFTER:
                return "finish"
            if self.watch(l, r, s):
                return "branch"
            self.locate()
            error = clamp(self.p, 14)
            if l < 0.85:
                left_black = s
            if not (r > 0.5 and l < 0.2) or s - begin < 100:
                right_white = s
            elif s - right_white > 25:                  # driving along with the wrong sensor on the tape: then the line really goes
                self.h = self.square(self.h + clamp(self.th - self.h, 10) * self.ds / 40)   # the way it goes, not the way it thought
            if s - left_black > 12:                     # still on black, still off the tape: steer more and more
                error = min(error, -2.5 - 0.2 * (s - left_black - 12))
            elif s - last_tape > 3 and self.p > 0:
                error = max(error, min(6, 2.5 + 0.3 * (s - last_tape - 3)))
            if 0.15 < l < 0.85 and r < 0.15 and abs(self.p) < 8 and s - mark > 8 and s - begin > 40:
                # the left sensor is right on the edge: note where that is. The line through these places shows the true
                # direction of the tape, which the gyro alone gets wrong by a few degrees (it drifts, and every turn adds)
                mark = s
                b = math.radians(self.th)
                dx = self.x - x0 + S.SENSOR_AHEAD * math.cos(b) - APART / 2 * math.sin(b)
                dy = self.y - y0 + S.SENSOR_AHEAD * math.sin(b) + APART / 2 * math.cos(b)
                u, w = dx * math.cos(a) + dy * math.sin(a), dy * math.cos(a) - dx * math.sin(a) - (0.5 - l) * SPOT
                n, su, sw, suu, suw = n + 1, su + u, sw + w, suu + u * u, suw + u * w
                spread = suu - su * su / n
                self.h = self.square(h0 + math.degrees((suw - su * sw / n) / (spread + self.trust)))

            if time.ticks_diff(self.last, ping_at) > (60 if near else 150) and s == last_tape:
                echo = [echo[1], echo[2], self.ping()]          # two of three must agree: single echoes get lost
                ping_at = time.ticks_ms()
                d = sorted(echo)[1]
                near = d < 260
                if d < S.STOP_AT and not self.past:
                    self.learn(h0, n and suu - su * su / n)
                    return "blocked"
            self.drive(S.SLOW if near or s - begin < 60 else S.SPEED, self.h - STEER * error)
        return "time"

    def square(self, h):
        """A direction learnt from a short piece of line can be 10 degrees wrong (Gazebo, after a gap): keep it within
        GRID_SLACK of the field's grid. The grid as the gyro sees it drifts a little too, so not closer."""
        g = self.grid + 90 * round((h - self.grid) / 90)
        return g + clamp(h - g, S.GRID_SLACK)

    def learn(self, h0, spread):
        """At the end of a straight piece: h0 = where the gyro said it goes, self.h = where it really goes."""
        self.sure = spread > 50000                  # long enough to know its direction within about half a degree
        if self.sure:                               # the grid as the gyro sees it moves when the scale is a little wrong
            self.grid = self.h
        if self.bend and self.sure:
            self.bends += 1
            self.scale *= 1 - clamp((self.h - h0) * self.bend / 90, 0.05) / self.bends
            self.scale = S.GYRO_SCALE + clamp(self.scale - S.GYRO_SCALE, 0.06)
        self.bend = 0

    # ------------------------------------------------------------------ where the line ends: corner or gap
    def line_ended(self):
        """Returns False when it does not know what to do."""
        gc.collect()                                # tidy up the memory while standing, not while driving
        # 1. a small look left and right right here: did we only lose the line?
        self.hold = self.s
        self.rest()
        for goal in (15, -15):
            if self.turn(self.h + goal, True):
                self.p = (0.0 if self.l > self.r else APART) - (TAPE if goal > 0 else 0)    # which edge it came over
                self.say("the line goes on here")
                return True
        if self.s - self.bent < 150:                # just behind a corner: swung past the line
            for goal in (45, -45):
                if self.turn(self.h + goal, True):
                    self.p = (0.0 if self.l > self.r else APART) - (TAPE if goal > 0 else 0)
                    self.go(50, self.th, v=S.SLOW)  # tick() keeps p right
                    self.turn(self.h)
                    self.trust = 1500
                    self.say("the line goes on beside the robot")
                    return True
        # 2. back until the sensors are over the end of the tape: is there tape to the left or right of the line?
        self.turn(self.h)
        self.go(self.end_at - TAPE / 2 - 62 - self.s, self.h, v=S.SLOW)
        seen = {1: 0, -1: 0}
        for side in (1, -1):
            self.iv = self.ih = 0.0
            end = time.ticks_add(self.last, 1200)
            while (self.th - self.h) * side < 26 and time.ticks_diff(end, self.last) > 0 and self.tick():
                self.drive(clamp(4 * (self.hold - self.s), 60), self.h + 30 * side, 80)
                off = (self.th - self.h) * side
                if off > 10 and (self.l if side > 0 else self.r) > 0.4 and S.SENSOR_AHEAD * math.sin(math.radians(off)) > 14:
                    seen[side] += 1
        self.turn(self.h)
        self.go(self.end_at - BEFORE_END - self.s, self.h)
        side = 1 if seen[1] > seen[-1] else -1
        if self.prefer and seen[1] >= 3 and seen[-1] >= 3:
            side = self.prefer                      # the T behind the maze exit: away from the roadblock
        if seen[side] >= 3:
            if self.turn(self.h + 92 * side, True):
                return self.corner(side)
            self.turn(self.h)
        # 3. a gap. Look for a free side. Beside a wall the front corner of the turning robot would scrape it, so shift
        #    15 mm to the right before looking left. With a wall on the left, the right side is free (rulebook).
        x0, y0 = self.x, self.y
        ahead = self.ping(5)
        self.turn(self.h + 10)
        self.go(-86, self.h + 10, v=S.SLOW)
        self.turn(self.h)
        self.go(85, self.h, v=S.SLOW)
        for side in (1, -1, 1, -1):                 # each side twice: a single wrong echo must not end the run
            if self.turn(self.h + 92 * side, True):
                return self.corner(side)
            if self.ping(5) > 260:
                self.say("gap, obstacle %d mm ahead, going %s" % (ahead, "left" if side > 0 else "right"))
                found = self.cross(side, x0, y0)
                if found is not None:
                    return found
        self.say("no way on")
        return False

    def corner(self, side):
        self.trust = 7000
        self.bend, self.bent = side if self.sure else 0, self.s
        far, a = BEFORE_END - TAPE / 2, math.radians(self.h)
        self.node = self.x + far * math.cos(a), self.y + far * math.sin(a)
        self.h += 90 * side                         # follow() swings onto the line from here
        self.p = -TAPE if side > 0 else APART       # the inner sensor meets the tape first, at its far edge
        self.say("corner " + ("left" if side > 0 else "right"))
        return True

    def cross(self, side, x0, y0):
        """Around the obstacle; x0, y0 = where the gap began. True = on the line again, False = not found, None = this side is blocked."""
        across = self.h + 90 * side
        self.turn(across)
        a = math.radians(self.h)
        self.sure = False
        self.node = x0 + BEFORE_END * math.cos(a), y0 + BEFORE_END * math.sin(a)
        step = S.SIDE_STEP - side * ((self.y - y0) * math.cos(a) - (self.x - x0) * math.sin(a))
        self.go(step, across)
        length = S.PASS_UNTIL + BEFORE_END
        self.turn(self.h + 8 * side)                # a little away from the obstacle, or the wide sonar beam hits it
        self.rest()
        if self.ping(5) < length + 30:
            self.say("something is standing in the way on this side")
            self.turn(across)
            self.go(-step, across)
            return None
        self.go(length - ((self.x - x0) * math.cos(a) + (self.y - y0) * math.sin(a)), self.h + 3 * side)
        # back to the line at 45 degrees. Missed: the robot is further from the line than it thinks (Gazebo: 10 degrees
        # off after a short piece of line), so first on the same way, then from the other side a little further on
        off = abs((self.y - y0) * math.cos(a) - (self.x - x0) * math.sin(a))
        for slope, reach in ((side, off * 1.42 + 130), (side, 180), (-side, 300)):   # 8 degrees gyro error = 100 mm here
            back = self.h - 45 * slope
            self.turn(back)
            self.rest()
            if self.go(reach, back, until_tape=True):
                self.p = APART * 0.7 if slope > 0 else -TAPE        # this sensor touched the near edge of the tape
                self.go(78, back)                   # not onto the line: turning there, a corner could scrape the wall
                self.turn(self.h)
                self.trust = 1500
                self.say("on the line again")
                return True
        return False

    # ------------------------------------------------------------------ the whole route
    def run(self):
        """Returns "finish", "blocked" (roadblock), "lost" or "time"."""
        result = "lost"
        if self.calibrate():
            while True:
                result = self.follow()
                if result != "end":
                    break
                if not self.line_ended():
                    result = "lost"
                    break
        if result == "blocked":             # the front of the robot is 31 mm ahead of the sonar: back to the allowed distance
            self.go(max(-150, min(-5, self.ping(5) - S.STAND_OFF)), self.h, v=S.SLOW)
            self.stop()
            if self.board:                  # rulebook: LED on for at least 1 s while standing 100 to 300 mm away
                self.board.led_on()
                time.sleep_ms(2000)
                self.board.led_off()
        if result == "finish":
            self.go(15, self.th)
        self.stop()
        skid = 100 * self.lost / self.rolled if self.rolled else 0
        each = time.ticks_diff(self.last, self.begin) / max(1, self.rounds)
        self.say("result: %s; left wheel lost %.1f %% by skidding; %.0f ms per round" % (result, skid, each))
        return result
