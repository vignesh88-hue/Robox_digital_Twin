"""Checks a finished field against the arena rules (C1 to C21 in documentation/requirements.md).

It does not trust the drawing program: tape, walls and obstacles are measured from the world file.
arena.yaml only tells which way the route runs and what each junction is for.
"""
import math
import xml.etree.ElementTree as ET

from robox_simulation.sensors.line_sensor import TapeMap

CELL, HALF = 0.35, 1.575


def solids(path):
    """{name: (x, y, length in x, length in y, height)} of all upright boxes."""
    out = {}
    for model in ET.parse(path).getroot().iter("model"):
        base = [float(v) for v in (model.findtext("pose") or "0 0 0 0 0 0").split()]
        for c in model.iter("collision"):
            size = c.findtext("geometry/box/size")
            if size:
                pose = [float(v) for v in (c.findtext("pose") or "0 0 0 0 0 0").split()]
                lx, ly, lz = (float(v) for v in size.split())
                if abs(math.sin(base[5] + pose[5])) > 0.5:
                    lx, ly = ly, lx
                out[c.get("name")] = base[0] + pose[0], base[1] + pose[1], lx, ly, lz
    return out


def check(world, info, complete=True):
    """List of (rule, sentence, passed). complete=False: a practice piece, which has only part of a field."""
    tape, things, out = TapeMap.from_world(world), solids(world), []
    route = [tuple(p) for p in info["route"]]
    say = lambda rule, text, ok: out.append((rule, text, bool(ok)))
    unit = lambda a, b: tuple(round((q - p) / CELL) for p, q in zip(a, b))
    move = lambda p, d, m: (p[0] + d[0] * m, p[1] + d[1] * m)
    hit = lambda p, name, extra=0.0: (abs(p[0] - things[name][0]) <= things[name][2] / 2 + extra
                                      and abs(p[1] - things[name][1]) <= things[name][3] / 2 + extra)
    kind = lambda k: [n for n in things if n.startswith(k + "_")]
    on_grid = lambda v: abs((v + HALF) / CELL - 0.5 - round((v + HALF) / CELL - 0.5)) < 1e-3
    yaw_dir = lambda a: (round(math.cos(a)), round(math.sin(a)))
    where = lambda p: min(range(len(route)), key=lambda i: math.dist(route[i], p))
    junctions = info["junctions"]

    # tape on the grid
    faces = sorted((round(things[n][0], 3), round(things[n][1], 3)) for n in kind("wall"))
    say("C1", "arena 3150 x 3150 mm inside, walls 100 mm high", len(faces) == 4 and all(
        abs(max(abs(things[n][0]), abs(things[n][1])) - min(things[n][2:4]) / 2 - HALF) < 1e-3 and abs(things[n][4] - 0.1) < 1e-6 for n in kind("wall")))
    say("C1", "route goes from cell centre to neighbouring cell centre, inside the arena", all(
        on_grid(x) and on_grid(y) and abs(x) < HALF and abs(y) < HALF for x, y in route)
        and all(sorted(map(abs, unit(a, b))) == [0, 1] for a, b in zip(route, route[1:])) and len(set(route)) == len(route))
    arms = {}
    for c in range(9):
        for r in range(9):
            p = (c - 4) * CELL, (r - 4) * CELL
            arms[(c, r)] = [d for d in ((1, 0), (0, 1), (-1, 0), (0, -1)) if tape.is_black(*move(p, d, 0.07))]
    branched = [((c - 4) * CELL, (r - 4) * CELL) for (c, r), a in arms.items() if len(a) == 3]
    say("C2", "no crossroads", max(map(len, arms.values())) < 4)
    say("C2", "T-junctions only at the side branches", len(branched) == len(junctions)
        and all(any(math.dist(b, j["at"]) < 1e-3 for b in branched) for j in junctions.values()))
    lost = [p for p in ((x * 0.01, y * 0.01) for x in range(-157, 158) for y in range(-157, 158)) if tape.is_black(*p)
            and not on_line(p, route, junctions)]
    say("C1", "no other tape anywhere", not lost)

    # gaps, measured every millimetre along the route
    holes, begin = [], None
    for i, (a, b) in enumerate(zip(route, route[1:])):
        d = unit(a, b)
        for mm in range(350):
            black = tape.is_black(*move(a, d, (mm + 0.5) / 1000))
            if not black and begin is None:
                begin = i + mm / 350
            elif black and begin is not None:
                holes.append((begin, i + mm / 350))
                begin = None
    if complete:
        say("C5", "exactly two gaps", len(holes) == 2 and begin is None)
    else:
        say("C5", "gaps as announced", len(holes) == len(info["gaps"]) and begin is None)
    solid_all = [n for n in things if not n.startswith("obstacle")]
    zones = [move(j["at"], yaw_dir(j["yaw"]), CELL) for n, j in junctions.items() if n in ("pick", "drop")]
    used = set()
    for a, b in holes:
        n, first = round((b - a) * 350), round(a)
        say("C5", f"gap of 700 mm (measured {n})", abs(n - 700) <= 3)
        run = {unit(route[k], route[k + 1]) for k in range(max(0, first - 1), min(first + 3, len(route) - 1))}
        say("C6", "same straight line, 350 mm of line before and after", len(run) == 1 and first >= 1 and first + 3 < len(route))
        d, middle = unit(route[first], route[first + 1]), route[min(first + 1, len(route) - 1)]
        obs = [o for o in kind("obstacle") if math.dist(things[o][:2], middle) < 0.12]
        used.update(obs)
        o = things[obs[0]] if len(obs) == 1 else None
        say("C7", "one obstacle 120 x 120 x 200 mm on the centre line, within 100 mm of the middle", o and
            all(abs(p - q) < 1e-6 for p, q in zip(o[2:], (0.12, 0.12, 0.2))) and math.dist(o[:2], middle) <= 0.1001
            and abs((o[0] - middle[0]) * d[1]) + abs((o[1] - middle[1]) * d[0]) < 1e-4)
        clear = 0
        for s in ((-d[1], d[0]), (d[1], -d[0])):
            points = [move(move(route[first], d, a / 100), s, b / 100) for a in range(0, 71, 2) for b in range(7, 42, 2)]
            clear += all(max(map(abs, p)) < HALF and not tape.is_black(*p) and not any(hit(p, n) for n in solid_all)
                         and all(max(abs(p[0] - z[0]), abs(p[1] - z[1])) > 0.1 for z in zones) for p in points)
        say("C8", f"free way of 350 mm beside the obstacle on {clear} side(s)", clear >= 1)
        say("C9", "no junction in the gap", not any(first <= where(j["at"]) <= first + 2 and math.dist(route[where(j["at"])], j["at"]) < 0.01
                                                  for j in junctions.values()))
    say("C7", "no obstacle anywhere else", used == set(kind("obstacle")))

    # side branches: count the black bands between 20 and 230 mm along the edge line of a bar (30 mm beside the branch)
    for name, j in junctions.items():
        d, bands, was = yaw_dir(j["yaw"]), [], False
        for mm in range(20, 230):
            now = all(tape.is_black(*move(move(j["at"], d, mm / 1000), (-d[1] * s, d[0] * s), 0.045)) for s in (1, -1))
            if now and not was:
                bands.append(mm)
            was = now
        if name in ("pick", "drop"):
            say("C12", f"{name}: one bar, 175 mm from the junction", len(bands) == 1 and abs(bands[0] + 9 - 175) <= 2)
        else:
            say("C16", f"maze {name}: double bar with 30 mm between, the outer one in the opening",
                len(bands) == 2 and abs(bands[1] - bands[0] - 49) <= 1 and abs(bands[1] + 9 - 175) <= 2)
        if name in ("pick", "drop"):
            z = move(j["at"], d, CELL)
            say("C12", f"{name}: its cell is inside the arena and empty", max(map(abs, z)) < HALF and not any(hit(z, n, 0.15) for n in things)
                and not any(math.dist(z, p) < 0.3 for p in route))
    if info["basket"]:
        z = move(junctions["pick"]["at"], yaw_dir(junctions["pick"]["yaw"]), CELL)
        say("C12", "basket stands 175 mm behind the bar, handle across the way in",
            math.dist(z, info["basket"][:2]) < 1e-3 and abs(info["basket"][2] - junctions["pick"]["yaw"]) < 1e-3)

    if info["maze"]:
        cells = info["maze"]["cells"]
        n = len(cells)
        walls = kind("maze")
        joined = lambda a, b: not any(hit(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), w) for w in walls)
        spot = {tuple(cells[i][j]): (i, j) for i in range(n) for j in range(n)}
        find = lambda p: next((v for k, v in spot.items() if math.dist(k, p) < 0.01), None)
        say("C14", "maze walls 150 mm high and 5 to 12 mm thick, corridors at least 338 mm",
            all(abs(things[w][4] - 0.15) < 1e-6 and 0.005 <= min(things[w][2:4]) <= 0.012 and CELL - min(things[w][2:4]) >= 0.338 for w in walls))
        say("C14", "no tape inside the maze", not any(tape.is_black(p[0] + a / 50, p[1] + b / 50) for p in spot for a in range(-7, 8) for b in range(-7, 8)))
        if complete:
            say("C14", "maze has 5 x 5 cells", n == 5)
        doors = {}
        for k, name in (((0, 0), "entrance"), ((0, n - 1), "exit")):
            j = junctions[name]
            goal = move(j["at"], yaw_dir(j["yaw"]), CELL)
            doors[name] = find(goal)
            say("C15", f"maze {name} is a corner cell next to its branch", doors[name] == k and joined(j["at"], goal))
        openings = sum(joined(p, move(p, d, CELL)) for p in spot for d in ((1, 0), (0, 1), (-1, 0), (0, -1)) if find(move(p, d, CELL)) is None)
        say("C15", "maze has two openings and no more", openings == 2)
        seen, edge, moves, found = {(0, 0)}, [tuple(cells[0][0])], 0, None
        while edge and found is None:
            if any(spot[e] == (0, n - 1) for e in edge):
                found = moves
            new = []
            for e in edge:
                for d in ((1, 0), (0, 1), (-1, 0), (0, -1)):
                    to = move(e, d, CELL)
                    k = find(to)
                    if k and k not in seen and joined(e, to):
                        seen.add(k)
                        new.append(tuple(cells[k[0]][k[1]]))
            edge, moves = new, moves + 1
        say("C18", f"maze can be solved, shortest way {found} moves", found and found == info["maze"]["shortest_moves"])
        i_in, i_out = where(junctions["entrance"]["at"]), where(junctions["exit"]["at"])
        say("C15", "entrance comes before exit on the route", i_in < i_out)
        run = {unit(route[k], route[k + 1]) for k in range(i_in - 1, i_out + 1)}
        say("C17", "route goes on in the same direction after the maze", len(run) == 1)
        block = things[kind("roadblock")[0]] if len(kind("roadblock")) == 1 else None
        d = unit(route[i_in], route[i_in + 1])
        ok = False
        if block:
            along = (block[0] - route[i_in][0]) * d[0] + (block[1] - route[i_in][1]) * d[1]
            deep, wide = (block[2], block[3]) if d[0] else (block[3], block[2])
            across = block[1] if d[0] else block[0]
            side = yaw_dir(junctions["entrance"]["yaw"])[1 if d[0] else 0]
            maze_face = (route[i_in][1] if d[0] else route[i_in][0]) + side * CELL / 2
            ends = sorted((across - wide / 2, across + wide / 2))
            ok = (0.175 < along < (i_out - i_in) * CELL - 0.175 and abs(deep - 0.12) < 1e-6 and abs(block[4] - 0.2) < 1e-6
                  and any(abs(e - maze_face) < 0.01 for e in ends) and any(abs(abs(e) - HALF) < 1e-3 for e in ends))
        say("C13", "roadblock 120 mm deep, 200 mm high, from maze to arena wall, between entrance and exit", ok)
        say("C13", "tape goes on under the roadblock", not any(i_in < (a + b) / 2 < i_out for a, b in holes))
        if complete:
            say("C11", "order: pick, maze, drop, finish", where(junctions["pick"]["at"]) < i_in and i_out < where(junctions["drop"]["at"]) < len(route) - 1)
    crossed = [n for n in things for p in _along(route) if n.startswith(("wall", "maze")) and hit(p, n)]
    say("C3", "no wall on the route", not crossed)
    x, y, yaw = info["start"]
    front = move((x, y), yaw_dir(yaw), 0.0705)
    cell = [round((v + HALF) / CELL - 0.5) for v in route[0]]
    say("C19", "start in a cell at the arena edge, line sensor on the start of the line, robot along the line",
        yaw_dir(yaw) == unit(route[0], route[1]) and math.dist(front, route[0]) < 0.02 and tape.is_black(*front) and (0 in cell or 8 in cell))
    size = [sum(tape.is_black(*move(route[-1], d, m / 1000)) for m in range(-80, 81)) for d in (((1, 0), (0, 1)))]
    diagonal = all(tape.is_black(route[-1][0] + a, route[-1][1] + b) for a in (-0.049, 0.049) for b in (-0.049, 0.049))
    say("C20", "finish is a black square of 100 x 100 mm at the end of the route", diagonal and min(size) in range(99, 103))
    return out


def on_line(p, route, junctions):
    """Is p within the tape width of the route, a branch, a bar or the finish?"""
    e = 0.0105
    for a, b in zip(route, route[1:]):
        if min(a[0], b[0]) - e <= p[0] <= max(a[0], b[0]) + e and min(a[1], b[1]) - e <= p[1] <= max(a[1], b[1]) + e:
            return True
    for j in junctions.values():
        c, s = round(math.cos(j["yaw"])), round(math.sin(j["yaw"]))
        dx, dy = p[0] - j["at"][0], p[1] - j["at"][1]
        along, across = c * dx + s * dy, abs(c * dy - s * dx)
        if 0 <= along <= 0.186 and (across <= e or (along >= 0.115 and across <= 0.051)):
            return True
    return max(abs(p[0] - route[-1][0]), abs(p[1] - route[-1][1])) <= 0.051


def _along(route):
    for a, b in zip(route, route[1:]):
        for k in range(10):
            yield a[0] + (b[0] - a[0]) * k / 10, a[1] + (b[1] - a[1]) * k / 10
