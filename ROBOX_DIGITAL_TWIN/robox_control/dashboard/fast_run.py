"""One whole mission in the fast simulation, with everything the dashboard shows. Prints one JSON object.

    python3 robox_control/dashboard/fast_run.py LEVEL FIELD [--basket 0|1] [--robot "slip=.4 yaw=1.03"] [--html FILE]
--html writes a page that plays the run in any browser, without Linux and without this project.
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1]), str(HERE.parents[1] / "robot_programs" / "phase7_maze"), str(HERE)]
sys.dont_write_bytecode = True


def run(level, seed, basket=1, robot=None):
    import fast_check
    from field import describe
    notes = []
    r = fast_check.field((level, seed, "W", {"BASKET": basket}, robot or {}, notes))
    said = "finish" if r["ok"] else r["said"]
    return {"field": describe(level, seed), "notes": notes, "running": False,
            "end": {"ok": r["ok"], "said": said, "seconds": round(r["seconds"], 1), "entries": r["entries"], "shortest": r["shortest"],
                    "hits": sorted({k.split("@")[0] for k in r["hits"]}), "basket": r["basket"] if basket else "not used"}, "mode": "fast"}


def page(data):
    html = (HERE / "index.html").read_text(encoding="utf8")
    return html.replace("/*REPLAY*/", "window.REPLAY = " + json.dumps(data, separators=(",", ":")).replace("</", "<\\/") + ";")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("level", type=int)
    p.add_argument("field", type=int)
    p.add_argument("--basket", type=int, default=1)
    p.add_argument("--robot", default="")
    p.add_argument("--html")
    a = p.parse_args()
    data = run(a.level, a.field, a.basket, {k: float(v) for k, v in (i.split("=") for i in a.robot.split())})
    if a.html:
        Path(a.html).write_text(page(data), encoding="utf8")
        print(a.html, data["end"])
    else:
        print(json.dumps(data))
