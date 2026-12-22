"""Draws a field on the 9 x 9 grid. Cells are (column, row); the maze entrance side always faces left here.

    path      cells of the main route, start to finish
    gaps      [(i, shift)]: no tape between the centres of path[i] and path[i + 2]; obstacle shift in m
    stations  {"pick" / "drop" / "entrance" / "exit": (index in path, (dx, dy))}
    maze      {"corner": lowest cell, "n": size, "open": set of joined neighbour cells, "steps": shortest way}
    roadblock row (may be a fraction) of its centre, or None
"""
import random

from .levels import LEVELS, PIECES

N = 9
DIRS = ((1, 0), (0, 1), (-1, 0), (0, -1))


def add(a, b, k=1):
    return a[0] + k * b[0], a[1] + k * b[1]


def step(a, b):
    return b[0] - a[0], b[1] - a[1]


def inside(c):
    return 0 <= c[0] < N and 0 <= c[1] < N


def door(a, b):
    return (a, b) if a < b else (b, a)


def shortest(n, opened, start, goal):
    """Number of moves, or None."""
    seen, edge, moves = {start}, [start], 0
    while edge:
        if goal in edge:
            return moves
        edge = [c for e in edge for c in (add(e, d) for d in DIRS)
                if door(e, c) in opened and c not in seen and not seen.add(c)]
        moves += 1
    return None


def draw_maze(rng, n, steps, loops):
    while True:
        opened, seen, stack = set(), {(0, 0)}, [(0, 0)]
        while stack:
            ways = [c for c in (add(stack[-1], d) for d in DIRS) if 0 <= c[0] < n and 0 <= c[1] < n and c not in seen]
            if not ways:
                stack.pop()
                continue
            c = rng.choice(ways)
            opened.add(door(stack[-1], c))
            seen.add(c)
            stack.append(c)
        closed = [door((i, j), add((i, j), d)) for i in range(n) for j in range(n) for d in DIRS[:2]
                  if max(add((i, j), d)) < n and door((i, j), add((i, j), d)) not in opened]
        opened.update(rng.sample(sorted(closed), min(loops, len(closed))))
        got = shortest(n, opened, (0, 0), (0, n - 1))
        if steps[0] <= got <= steps[1]:
            return opened, got


def walk(rng, first, second, allowed, length, bend):
    """Random route that never touches itself, or None."""
    path = [first, second]
    used = set(path)
    while len(path) < length:
        ahead = step(path[-2], path[-1])
        ways = [d for d in DIRS if add(path[-1], d) in allowed and add(path[-1], d) not in used]
        if not ways:
            return None
        d = ahead if ahead in ways and rng.random() > bend else rng.choice(ways)
        path.append(add(path[-1], d))
        used.add(path[-1])
    return path


def corners(path):
    return sum(step(path[i - 1], path[i]) != step(path[i], path[i + 1]) for i in range(1, len(path) - 1))


def gap_places(path, free):
    """[(index, blocked sides)] where a gap may be. free(cell): nothing stands or lies there."""
    out = []
    for i in range(1, len(path) - 3):
        d = step(path[i], path[i + 1])
        if any(step(path[k], path[k + 1]) != d for k in range(i - 1, i + 3)):
            continue
        open_sides = sum(all(free(add(path[k], side)) for k in range(i, i + 3)) for side in ((-d[1], d[0]), (d[1], -d[0])))
        if open_sides:
            out.append((i, 2 - open_sides))
    return out


def station_places(path, first, last, free):
    out = []
    for i in range(max(1, first), min(last, len(path) - 2) + 1):
        d = step(path[i - 1], path[i])
        if step(path[i], path[i + 1]) == d:
            out += [(i, s) for s in ((-d[1], d[0]), (d[1], -d[0])) if free(add(path[i], s))]
    return out


def draw(level, seed):
    """A complete field for level 2, 3 or 4."""
    rule, rng = LEVELS[level], random.Random(f"robox arena {level} {seed}")
    bend = {2: 0.12, 3: 0.3, 4: 0.45}[level]
    for _ in range(200000):
        x0, y0 = rng.choice((3, 4)), rng.randint(1, 3)
        lane, wall_row = x0 - 1, y0 + rng.randint(1, 3)
        maze = {(x0 + i, y0 + j) for i in range(5) for j in range(5)}
        cells = {(c, r) for c in range(N) for r in range(N)} - maze
        before = {c for c in cells if c[1] < (wall_row if c[0] < x0 else y0)} - {(lane, r) for r in range(y0, N)}
        after = {c for c in cells if c[1] > (wall_row if c[0] < x0 else y0 + 4)} - {(lane, r) for r in range(0, y0 + 5)}
        size = rng.randint(*rule["cells"])
        first = rng.randint(6, size - 11)
        if (lane, y0 + 5) not in after:
            continue
        a = walk(rng, (lane, y0), (lane, y0 - 1), before, first, bend)
        b = a and walk(rng, (lane, y0 + 4), (lane, y0 + 5), after, size - first - 3, bend)
        if not b or not (a[-1][0] in (0, N - 1) or a[-1][1] in (0, N - 1)):
            continue
        path = a[::-1] + [(lane, y0 + k) for k in (1, 2, 3)] + b
        if not rule["corners"][0] <= corners(path) <= rule["corners"][1]:
            continue
        i_in, i_out, used = len(a) - 1, len(a) + 3, set(path)

        def free(c, more=()):
            return c in cells and c not in used and c not in more and not (c[0] < x0 and c[1] == wall_row)

        gaps = [g for g in gap_places(path, free) if g[0] + 2 < i_in or g[0] > i_out]
        pairs = [(g, h) for g in gaps for h in gaps if h[0] >= g[0] + 3
                 and (g[1] > 0) + (h[1] > 0) >= rule["blocked_gaps"]]
        if not pairs:
            continue
        pair = rng.choice(pairs)
        inside_gap = {k for g, _ in pair for k in range(g, g + 3)}
        around = {add(path[k], d) for k in inside_gap for d in DIRS}
        picks = [s for s in station_places(path, 1, i_in - 1, lambda c: free(c, around)) if s[0] not in inside_gap]
        drops = [s for s in station_places(path, i_out + 1, len(path) - 3, lambda c: free(c, around)) if s[0] not in inside_gap]
        if not picks or not drops:
            continue
        opened, moves = draw_maze(rng, 5, rule["maze_steps"], rule["loops"])
        return {"level": level, "seed": seed, "name": rule["name"], "path": path,
                "gaps": [(g, rng.uniform(-0.1, 0.1)) for g, _ in pair],
                "stations": {"pick": rng.choice(picks), "drop": rng.choice(drops),
                             "entrance": (i_in, (1, 0)), "exit": (i_out, (1, 0))},
                "maze": {"corner": (x0, y0), "n": 5, "open": opened, "steps": moves}, "roadblock": wall_row + rng.uniform(-0.15, 0.15),
                "turn": rng.randrange(4) if rule["turned"] else 0, "mirror": rule["turned"] and rng.random() < 0.5}
    raise RuntimeError(f"no field found for level {level}, seed {seed}")


def practice(piece, seed):
    """One element of the field on its own."""
    rng = random.Random(f"robox practice {piece} {seed}")
    path, gaps, stations, maze, roadblock = [(c, 4) for c in range(9)], [], {}, None, None
    if piece == "corner":
        path = [(1, 0), (1, 1), (1, 2), (1, 3), (2, 3), (3, 3), (3, 2), (3, 1), (4, 1), (5, 1), (5, 2), (5, 3), (5, 4), (4, 4),
                (3, 4), (3, 5), (3, 6), (4, 6), (5, 6), (6, 6)]
    elif piece == "junction":
        stations["pick"] = (4, rng.choice(((0, 1), (0, -1))))
    elif piece == "basket":
        stations = {"pick": (3, (0, rng.choice((1, -1)))), "drop": (6, (0, rng.choice((1, -1))))}
    elif piece == "gap":
        gaps = [(3, rng.uniform(-0.1, 0.1))]
    elif piece == "maze":
        path = [(2, r) for r in range(9)]
        opened, moves = draw_maze(rng, 3, (2, 8), 0)
        maze, roadblock = {"corner": (3, 3), "n": 3, "open": opened, "steps": moves}, 4
        stations = {"entrance": (3, (1, 0)), "exit": (5, (1, 0))}
    elif piece != "line":
        raise ValueError(f"no practice piece {piece}; use one of {', '.join(PIECES)}")
    return {"level": 1, "seed": seed, "name": "practice " + piece, "path": path, "gaps": gaps, "stations": stations,
            "maze": maze, "roadblock": roadblock, "turn": 0, "mirror": bool(seed % 2 == 0)}
