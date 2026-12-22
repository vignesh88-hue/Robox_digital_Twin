# Runs the competition program with the real XRPLib under real MicroPython on a computer. Not for the robot.
# Only the chip itself is replaced: pins, PWM, ADC, timers, I2C with the motion sensor, encoder counters, sonar echo
# and the clock. Behind them a very simple robot (no skidding) drives on a small field:
# line, corner to the left, gap with obstacle, line, roadblock.
#
#   micropython -X heapsize=256k micropython_check.py XRPLIB_FOLDER PROGRAM_FOLDER [MS PER ROUND [check]]
# With a field file from phase10_mission/make_mp_field.py instead of "check" the whole mission is driven, basket arm included:
#   micropython ... micropython_check.py XRPLIB_FOLDER competition_robot_full 5 FIELD.json
import math
import sys
import time as real

XRPLIB, PROGRAM = sys.argv[1:3]
SLOW = int(sys.argv[3]) if len(sys.argv) > 3 else 0             # ms that the slower robot chip needs for one round
TAPES = ((0, 0, 700, 0), (700, 0, 700, 700), (700, 1400, 700, 2100))     # mm, 19 wide
FIELD = None
if len(sys.argv) > 4 and sys.argv[4] != "check":
    import json
    with open(sys.argv[4]) as f:
        FIELD = json.load(f)
BOXES = ((650, 990, 750, 1110), (525, 2100, 875, 2200))                  # obstacle, roadblock

if FIELD:
    TAPES, BOXES = FIELD["tapes"], FIELD["boxes"]


class World:
    us = 0
    x, y, a = 60.0, 0.0, 0.0
    v = [0.0, 0.0]
    turned = [0.0, 0.0]
    duty = {}
    level = {}
    rate = 0.0
    timers = []
    presses = [(4000, 4300), (20000, 20300), (23000, 23300)]    # ms, the user button: start, stop in the middle, start
    lights = []


W = World()


class Module:
    pass



def step(us):
    dt = us / 1e6
    for i, side in enumerate("LR"):
        effort = W.duty.get("MOTOR_%s_IN_2" % side, 0) / 65535 * (-1 if W.level.get("MOTOR_%s_IN_1" % side, 0) else 1)
        if i == 0:
            effort = -effort                                    # XRPLib drives the left motor mirrored
        dead = 0.10
        goal = 0 if abs(effort) < dead else (abs(effort) - dead) * 850 * (1 if effort > 0 else -1)
        W.v[i] += (goal - W.v[i]) * min(1, dt / 0.05)
        W.turned[i] += W.v[i] * dt
    W.rate = (W.v[1] - W.v[0]) / 149.98
    mid = W.a + W.rate * dt / 2
    speed = (W.v[0] + W.v[1]) / 2
    W.x += speed * math.cos(mid) * dt
    W.y += speed * math.sin(mid) * dt
    W.a += W.rate * dt


def advance(us):
    end = W.us + us
    while W.us < end:
        d = min(1000, end - W.us)
        W.us += d
        step(d)
        for t in list(W.timers):
            while t.on and t.at <= W.us:
                t.at += t.period
                t.call(t)


def black(side):
    ahead, left = 70, 11 if side == "L" else -11
    x = W.x + ahead * math.cos(W.a) - left * math.sin(W.a)
    y = W.y + ahead * math.sin(W.a) + left * math.cos(W.a)
    most = 0
    for x0, y0, x1, y1 in TAPES if FIELD else ():
        if x0 - 3 < x < x1 + 3 and y0 - 3 < y < y1 + 3:
            most = max(most, min(1, max(0, 0.5 - max(x0 - x, x - x1, y0 - y, y - y1) / 5)))
    for x0, y0, x1, y1 in () if FIELD else TAPES:
        out = max(min(x0, x1) - 9.5 - x, x - max(x0, x1) - 9.5, min(y0, y1) - 9.5 - y, y - max(y0, y1) - 9.5)
        most = max(most, min(1, max(0, 0.5 - out / 5)))
    return 0.865 + 0.07 * most


def echo():
    """mm from the sonar to the nearest box within a beam of 20 degrees."""
    x, y = W.x + 114.5 * math.cos(W.a), W.y + 114.5 * math.sin(W.a)
    if FIELD:
        best = 2500
        for off in (-10, -5, 0, 5, 10):
            b = W.a + math.radians(off)
            c, s = math.cos(b) or 1e-9, math.sin(b) or 1e-9
            for x0, y0, x1, y1 in BOXES:
                a0, a1, b0, b1 = (x0 - x) / c, (x1 - x) / c, (y0 - y) / s, (y1 - y) / s
                near, far = max(min(a0, a1), min(b0, b1)), min(max(a0, a1), max(b0, b1))
                if 0 <= near <= far and near < best:
                    best = near
        return best if best < 2500 else None
    for d in range(0, 2500, 5):
        for off in (-10, -5, 0, 5, 10):
            b = W.a + math.radians(off)
            px, py = x + d * math.cos(b), y + d * math.sin(b)
            for x0, y0, x1, y1 in BOXES:
                if x0 <= px <= x1 and y0 <= py <= y1:
                    return d
    return None


class Pin:
    IN, OUT, PULL_UP, PULL_DOWN = 0, 1, 1, 2

    class board:
        pass

    def __init__(self, name, mode=0, pull=None, value=None):
        self.name = name.name if isinstance(name, Pin) else name

    def __repr__(self):
        return "Pin(GPIO%d)" % (abs(hash(self.name)) % 28)

    def value(self, v=None):
        if v is None:
            if self.name == "BOARD_USER_BUTTON":
                return 0 if any(a <= W.us // 1000 < b for a, b in W.presses) else 1
            return W.level.get(self.name, 0)
        if self.name == "LED" and v != W.level.get("LED", 0):
            W.lights.append((W.us // 1000, v))
        W.level[self.name] = v

    def on(self): self.value(1)
    def off(self): self.value(0)


class PWM:
    def __init__(self, pin): self.name = pin.name
    def freq(self, f): pass
    def duty_ns(self, d):                                       # servo: 0 = no force, 500000 to 2500000 = 0 to 200 degrees
        if not (d == 0 or 500000 <= d <= 2500000):
            raise ValueError("servo pulse %r" % d)
    def duty_u16(self, d):
        if not (isinstance(d, int) and 0 <= d <= 65535):
            raise ValueError("duty %r" % d)
        W.duty[self.name] = d


class ADC:
    def __init__(self, pin): self.name = pin.name
    def read_u16(self):
        if self.name == "LINE_L":
            advance(SLOW * 1000)
        if self.name == "BOARD_VIN_MEASURE":
            return int(6.0 * 65536 / 14)
        return int(65536 * black(self.name[-1]))


class Timer:
    PERIODIC, ONE_SHOT = 1, 0

    def __init__(self, _id=-1):
        self.on = False
        W.timers.append(self)

    def init(self, freq=None, period=None, mode=1, callback=None):
        self.period = int(1e6 / freq) if freq else period * 1000
        self.at, self.call, self.on = W.us + self.period, callback, True

    def deinit(self): self.on = False


class I2C:
    def __init__(self, id=0, scl=None, sda=None, freq=0): self.reg = {0x0F: 0x6C}
    def writeto_mem(self, addr, reg, data): self.reg[reg] = 0x04 if reg == 0x12 and data[0] & 0x81 else data[0]
    def readfrom_mem_into(self, addr, reg, buf):
        for i in range(len(buf)):
            buf[i] = self.reg.get(reg + i, 0)
        if reg == 0x22:                                         # gyro z with an offset of 0.4 deg/s; reads 1.5 % too much
            z = int(round((math.degrees(W.rate) * 1.01513 + 0.4) * 1000 / 70))
            buf[4], buf[5] = z & 255, (z >> 8) & 255


class StateMachine:
    def __init__(self, index, _program, in_base=None): self.i = index
    def active(self, _on): pass
    def exec(self, _text): pass
    def get(self):
        n = int(W.turned[self.i] / 184.7 * 585) * (-1 if self.i == 0 else 1)
        return n % 2 ** 32


def pulse(_pin, _level, timeout):
    d = echo()
    us = None if d is None else int((d + 6.9) / 10 * 2 * 29.1)
    advance(500 + min(us or timeout, timeout))
    return -2 if us is None or us > timeout else us


def module(name, **what):
    m = Module()
    for k, v in what.items():
        setattr(m, k, v)
    sys.modules[name] = m


def ms(n): advance(int(n * 1000))


TICKS = 1 << 30
module("time", ticks_ms=lambda: W.us // 1000 % TICKS, ticks_us=lambda: tick_us(), sleep_ms=ms, sleep=lambda s: ms(s * 1000), sleep_us=advance,
       ticks_diff=real.ticks_diff, ticks_add=real.ticks_add, time=lambda: W.us // 1000000)


def tick_us():
    advance(2)                                                  # XRPLib waits for this clock in a loop
    return W.us % TICKS


class PIO:
    SHIFT_LEFT, SHIFT_RIGHT = 0, 1


for pin in ("BOARD_VIN_MEASURE", "LED"):
    setattr(Pin.board, pin, pin)
module("machine", Pin=Pin, PWM=PWM, ADC=ADC, Timer=Timer, I2C=I2C, time_pulse_us=pulse, disable_irq=lambda: 0, enable_irq=lambda s: None)
module("rp2", StateMachine=StateMachine, PIO=PIO, asm_pio=lambda **k: lambda f: f)
module("neopixel", NeoPixel=None)


class Implementation:
    _machine = "SparkFun XRP Controller (Beta) with RP2040"


class Sys:                                                      # XRPLib asks sys which board this is
    implementation = Implementation
    print_exception = sys.print_exception


sys.modules["sys"] = Sys
sys.path[:0] = [PROGRAM, XRPLIB]

import gc

if FIELD:                                                       # the whole mission; no judge here, only: does it run and end?
    W.x, W.y, W.a = FIELD["start"]
    W.presses = [(4000, 4300)]
    sys.path.insert(0, PROGRAM)
    import settings
    settings.BASKET = 1
    import mission
    first = mission.Mission.run
    lowest = [0]

    def run_once(self, resume=False):
        gc.collect()
        print("memory in use before the run: %d bytes" % gc.mem_alloc())
        old = self.say

        def say(text):
            old(text)
            lowest[0] = max(lowest[0], gc.mem_alloc())
        self.say = say
        result = first(self, resume)
        gc.collect()
        print("memory in use after the run: %d bytes, most seen %d" % (gc.mem_alloc(), lowest[0]))
        m = self.memory
        good = result == "finish" and m.get("picked") and m.get("delivered") and W.duty.get("MOTOR_L_IN_2") == 0 == W.duty.get("MOTOR_R_IN_2")
        print("result %s, memory %s" % (result, m))
        print("MICROPYTHON MISSION CHECK " + ("PASSED" if good else "FAILED"))
        raise KeyboardInterrupt
    mission.Mission.run = run_once
    import main
    sys.exit(0)
if len(sys.argv) > 4:                                           # the self-test instead: a button press every 6 s
    W.presses = [(t, t + 200) for t in range(3000, 90000, 6000)]
    import check_robot
    sys.exit(0)
import route_follower

results, run = [], route_follower.RouteFollower.run


def run_and_note(self):
    gc.collect()
    print("memory in use before the run: %d bytes" % gc.mem_alloc())
    try:
        results.append(run(self))
    except route_follower.Stopped:                              # the judge calls a restart: robot back on the line
        results.append("stopped")
        W.x, W.y, W.a = 60.0, 0.0, 0.0
        raise
    raise KeyboardInterrupt


route_follower.RouteFollower.run = run_and_note
import main
gc.collect()
front = 2100 - (W.y + 145.7)
on = [b[0] - a[0] for a, b in zip(W.lights, W.lights[1:]) if a[1] == 1 and b[1] == 0]
wireless = [m for m in sys.modules if "webserver" in m or "phew" in m or m.endswith("defaults")]
good = results == ["stopped", "blocked"] and 100 <= front <= 300 and max(on[-1:] or [0]) >= 1000 and not wireless and W.duty.get("MOTOR_L_IN_2") == 0 == W.duty.get("MOTOR_R_IN_2")
print("results %s, robot front %.0f mm from the roadblock, LED on for %d ms, wireless parts loaded: %s, motors off: %s"
      % (results, front, max(on[-1:] or [0]), wireless or "none", W.duty.get("MOTOR_L_IN_2") == 0 == W.duty.get("MOTOR_R_IN_2")))
print("MICROPYTHON CHECK " + ("PASSED" if good else "FAILED"))
