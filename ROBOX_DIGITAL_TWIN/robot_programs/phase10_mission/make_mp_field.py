"""Writes one competition field as plain rectangles for micropython_check.py.   python3 make_mp_field.py LEVEL SEED OUT.json"""
import json
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[2])]
from competition_arena import build, layout  # noqa: E402

level, seed, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
info, boxes = build.make(layout.draw(level, seed))
(x0, y0), (x1, y1) = info["route"][0], info["route"][1]
a = math.atan2(y1 - y0, x1 - x0)


def rect(b):
    c, s, l, w = abs(math.cos(b["yaw"])), abs(math.sin(b["yaw"])), 500 * b["size"][0], 500 * b["size"][1]
    dx, dy = l * c + w * s, l * s + w * c
    return [round(1000 * b["x"] - dx, 1), round(1000 * b["y"] - dy, 1), round(1000 * b["x"] + dx, 1), round(1000 * b["y"] + dy, 1)]


json.dump({"tapes": [rect(b) for b in boxes if b["kind"] == "tape"], "boxes": [rect(b) for b in boxes if b["kind"] not in ("tape", "mark")],
           "start": [1000 * x0 - 60.5 * math.cos(a), 1000 * y0 - 60.5 * math.sin(a), a]}, open(out, "w"))
