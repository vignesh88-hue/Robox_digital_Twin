"""What the dashboard draws of a field: tape, walls, obstacles, stations, cells and the planned route. Metres."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[2])]
from competition_arena import build, layout  # noqa: E402


def describe(level, seed, piece=None):
    info, boxes = build.make(layout.practice(piece, seed) if piece else layout.draw(level, seed))
    (x0, y0), (x1, y1) = info["route"][:2]
    a = math.atan2(y1 - y0, x1 - x0)
    j = info["junctions"]
    zone = None
    if "drop" in j:
        d = j["drop"]
        zone = [d["at"][0] + 0.35 * math.cos(d["yaw"]), d["at"][1] + 0.35 * math.sin(d["yaw"]), d["yaw"]]
    maze = info.get("maze")
    return {"level": level, "field": seed, "boxes": [[b["kind"], round(b["x"], 4), round(b["y"], 4), round(b["yaw"], 4), *(round(v, 4) for v in b["size"][:2])] for b in boxes],
            "route": info["route"], "cells": maze["cells"] if maze else [], "shortest": maze["shortest_moves"] + 1 if maze else 0,
            "start": [x0 - 0.0605 * math.cos(a), y0 - 0.0605 * math.sin(a), a], "basket": info.get("basket"), "zone": zone,
            "stations": {k: v["at"] for k, v in j.items()}}
