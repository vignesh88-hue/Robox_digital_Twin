"""What the player's code sees, and how the game calls it. Runs inside Pyodide.

New sensors arrive by name from the simulation, so a sensor added in robot.js appears here
as robot.<name> without a change to this file.
"""

import json
import math
import sys

FILE = "my_robot.py"
MAX_PRINT = 4000  # characters kept per call, so printing in an endless loop stays small


class Robot:
    def __init__(self):
        self.time = 0.0
        self._power = (0.0, 0.0)

    def drive(self, left, right):
        """Set the motor power, from -1 (full back) to 1 (full forward)."""
        self._power = (_power("left", left), _power("right", right))


def _power(name, value):
    if not isinstance(value, (int, float)):
        raise TypeError(f"drive() needs a number for {name}, but got {value!r}")
    if not math.isfinite(value):
        raise ValueError(f"drive() needs a normal number for {name}, but got {value}")
    return max(-1.0, min(1.0, float(value)))


class _Output:
    def __init__(self):
        self.parts = []
        self.size = 0

    def write(self, text):
        room = MAX_PRINT - self.size
        if room > 0:
            self.parts.append(text[:room])
            self.size += len(text[:room])
        return len(text)

    def flush(self):
        pass

    def take(self):
        text = "".join(self.parts)
        self.parts, self.size = [], 0
        return text


_out = sys.stdout = sys.stderr = _Output()
_robot = None
_step = None


def _describe(error):
    line = None
    if isinstance(error, SyntaxError) and error.filename == FILE:
        line = error.lineno
        text = error.msg
    else:
        trace = error.__traceback__
        while trace:  # the last frame in the player's own file
            if trace.tb_frame.f_code.co_filename == FILE:
                line = trace.tb_lineno
            trace = trace.tb_next
        text = (str(error).strip().splitlines() or [""])[0]
        if line is None and hasattr(_step, "__code__"):  # e.g. step() without "robot"
            line = _step.__code__.co_firstlineno
    kind = type(error).__name__
    return {"line": line, "message": f"{kind}: {text}" if text else kind}


def _reply(action):
    result = {}
    try:
        action()
        if _robot:
            result["power"] = _robot._power
    except BaseException as error:  # also exit() and KeyboardInterrupt
        result["error"] = _describe(error)
    result["printed"] = _out.take()
    return json.dumps(result)


def load(code):
    def action():
        global _robot, _step
        _robot = _step = None
        player = {"__name__": "__main__"}
        exec(compile(code, FILE, "exec", dont_inherit=True), player)
        if not callable(player.get("step")):
            raise NameError("your code needs a function called step(robot)")
        _step = player["step"]
        _robot = Robot()

    return _reply(action)


def step(world):
    def action():
        for name, value in json.loads(world).items():
            setattr(_robot, name, value)
        _step(_robot)

    return _reply(action)
