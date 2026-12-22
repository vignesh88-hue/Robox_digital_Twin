"""Makes a field, checks it against the rulebook and saves it.

    python3 competition_arena/make_arena.py LEVEL [SEED or PIECE]      prints the folder on the last line

The same level and seed always give the same field.
"""
import os
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
sys.path.insert(0, ROOT)
from competition_arena import build, layout, levels, rules  # noqa: E402

GENERATED = os.path.join(ROOT, "competition_arena", "generated")


def make(level, seed=1, piece=None, folder=None):
    """Returns (folder, info, results of the rule check)."""
    if level not in levels.LEVELS:
        raise ValueError("the level is 1, 2, 3 or 4")
    field = layout.practice(piece or levels.PIECES[(seed - 1) % 5], seed) if level == 1 else layout.draw(level, seed)
    info, boxes = build.make(field)
    name = f"level{level}_{field['name'].split()[-1] + '_' if level == 1 else ''}{seed}"
    folder = folder or os.path.join(GENERATED, name)
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(ROOT, "gazebo_simulation", "worlds", "sensor_test.sdf"), encoding="utf8") as f:
        header = f.read().partition('    <model name="floor">')[0]
    header = header.replace("Plain white floor for looking at the robot and testing its movement. Not the arena.",
                            "Made by competition_arena/make_arena.py. Do not edit.").replace('name="sensor_test"', f'name="{name}"')
    world = os.path.join(folder, "world.sdf")
    with open(world, "w", encoding="utf8") as f:
        f.write(build.world(boxes, header))
    with open(os.path.join(folder, "arena.yaml"), "w", encoding="utf8") as f:
        f.write("# For the simulator and the checks only. A robot program must not read this file.\n")
        yaml.safe_dump(yaml.safe_load(yaml.safe_dump(_plain(info))), f, sort_keys=False, default_flow_style=None, width=140)
    with open(os.path.join(folder, "map.svg"), "w", encoding="utf8") as f:
        f.write(build.picture(info, boxes))
    return folder, info, rules.check(world, info, complete=level > 1)


def _plain(x):
    if isinstance(x, dict):
        return {k: _plain(v) for k, v in x.items()}
    return [_plain(v) for v in x] if isinstance(x, (list, tuple)) else x


def main(args):
    if not 1 <= len(args) <= 2 or not args[0].isdigit():
        sys.exit(__doc__)
    level, second = int(args[0]), args[1] if len(args) == 2 else "1"
    try:
        if second.isdigit():
            folder, info, results = make(level, int(second))
        elif level == 1:
            folder, info, results = make(level, 1, piece=second)
        else:
            raise ValueError(f"the field number must be a whole number, not {second}")
    except ValueError as e:
        sys.exit(str(e))
    bad = [r for r in results if not r[2]]
    for rule, text, _ in bad:
        print(f"NOT ALLOWED  {rule}: {text}")
    print(f"Level {level} ({info['name']}), field {info['seed']}: {len(results) - len(bad)} of {len(results)} rule checks passed")
    print("Settings:", info["settings"])
    print(folder)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
