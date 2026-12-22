"""The two infrared line sensors and the black tape they look at.

The tape map is read from the world file: every box-shaped visual whose name starts with "tape_".
The robot program never sees this map, only the two brightness readings.
"""
import math
import random
import xml.etree.ElementTree as ET

CELL = 0.1              # m, search grid


def _pose(element):
    p = element.find("pose")
    if p is None or not (p.text or "").strip():
        return 0.0, 0.0, 0.0
    v = [float(x) for x in p.text.split()]
    return v[0], v[1], v[5]


def _add(a, b):
    c, s = math.cos(a[2]), math.sin(a[2])
    return a[0] + c * b[0] - s * b[1], a[1] + s * b[0] + c * b[1], a[2] + b[2]


class TapeMap:
    def __init__(self, boxes=()):
        """boxes: (x, y, yaw, length, width) in m."""
        self.cells = {}
        self.count = 0
        for x, y, yaw, length, width in boxes:
            self.count += 1
            c, s = math.cos(yaw), math.sin(yaw)
            hx = (abs(c) * length + abs(s) * width) / 2
            hy = (abs(s) * length + abs(c) * width) / 2
            box = (x, y, c, s, length / 2, width / 2)
            for i in range(math.floor((x - hx) / CELL), math.floor((x + hx) / CELL) + 1):
                for j in range(math.floor((y - hy) / CELL), math.floor((y + hy) / CELL) + 1):
                    self.cells.setdefault((i, j), []).append(box)

    @classmethod
    def from_world(cls, path):
        boxes = []
        for model in ET.parse(path).getroot().iter("model"):
            for link in model.findall("link"):
                base = _add(_pose(model), _pose(link))
                for visual in link.findall("visual"):
                    size = visual.find("geometry/box/size")
                    if visual.get("name", "").startswith("tape_") and size is not None:
                        lx, ly = [float(v) for v in size.text.split()][:2]
                        boxes.append((*_add(base, _pose(visual)), lx, ly))
        return cls(boxes)

    def is_black(self, x, y):
        for bx, by, c, s, hl, hw in self.cells.get((math.floor(x / CELL), math.floor(y / CELL)), ()):
            dx, dy = x - bx, y - by
            if abs(c * dx + s * dy) <= hl and abs(c * dy - s * dx) <= hw:
                return True
        return False


class Surface:
    """Flaws of the floor and the tape. They stay at the same place and both sensors see the same ones."""
    PATCH = 0.04                                        # m, size of a shiny or wrinkled piece of tape

    def __init__(self, settings, seed=0):
        self.s, self.seed, self.patches = settings, seed, {}
        rng = random.Random(f"{seed} floor")
        self.waves = []
        for _ in range(4):
            k, a = 2 * math.pi / rng.uniform(0.4, 1.6), rng.uniform(0, 2 * math.pi)
            self.waves.append((k * math.cos(a), k * math.sin(a), rng.uniform(0, 2 * math.pi)))

    def floor(self, x, y):
        """Added to the reading, between -floor_uneven and +floor_uneven."""
        size = self.s["floor_uneven"]
        return size * sum(math.sin(a * x + b * y + c) for a, b, c in self.waves) / 4 if size else 0.0

    def blackness(self, x, y):
        """1 on good tape, less on a shiny or wrinkled patch."""
        if not self.s["glare_share"]:
            return 1.0
        key = math.floor(x / self.PATCH), math.floor(y / self.PATCH)
        if key not in self.patches:
            shiny = random.Random(f"{self.seed} tape {key}").random() < self.s["glare_share"]
            self.patches[key] = 1 - self.s["glare_loss"] if shiny else 1.0
        return self.patches[key]


def _spot(diameter_mm):
    r = diameter_mm / 2000
    ring = [(math.cos(a * math.pi / 3), math.sin(a * math.pi / 3)) for a in range(6)]
    return ([(0, 0, 0.16)] + [(0.45 * r * x, 0.45 * r * y, 0.09) for x, y in ring]
            + [(0.9 * r * x, 0.9 * r * y, 0.05) for x, y in ring])


class LineSensor:
    def __init__(self, settings, offset, tape, rng, surface=None):
        self.surface = surface or Surface(settings)
        self.s, self.offset, self.tape, self.rng = settings, offset, tape, rng
        self.spot = _spot(settings["spot_mm"])
        self.level = None

    def update(self, x, y, height_m, dt):
        """Reading 0 (white) to 1 (black) for the floor point x, y seen from height_m."""
        s = self.s
        black = sum(w for dx, dy, w in self.spot if self.tape.is_black(x + dx, y + dy)) * self.surface.blackness(x, y)
        value = s["white"] + (s["black"] - s["white"]) * black + self.surface.floor(x, y)
        light = min(1.0, (s["height"] / 1000 / max(height_m, 1e-4)) ** 2)
        value = s["open_air"] - (s["open_air"] - value) * light + self.offset
        if self.level is None:
            self.level = value
        self.level += (value - self.level) * (1 - math.exp(-dt * 1000 / max(s["response_ms"], 1e-3)))
        n = int(max(0, min(4095, round((self.level + self.rng.gauss(0, s["noise"])) * 4096))))
        return ((n << 4) | (n >> 8)) / 65536            # 12-bit converter read as 16 bits
