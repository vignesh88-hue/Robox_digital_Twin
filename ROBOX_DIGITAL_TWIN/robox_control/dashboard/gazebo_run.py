"""One whole mission in Gazebo with its 3D window. Writes notes for the dashboard into a file while it drives.

    python3 robox_control/dashboard/gazebo_run.py LEVEL FIELD BASKET FILE [--no-window]
The robot has the values that were measured on the real one (wheel size, wheel distance, gyro error).
"""
import json
import math
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "robox_testing"), str(ROOT / "robot_programs" / "phase6_line_and_gaps")]


def main():
    level, seed, basket, file = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(1))           # Rig then closes Gazebo
    import try_fields
    from simulation_rig import Rig
    same, extra = try_fields.REAL["full"]
    with tempfile.TemporaryDirectory(prefix="robox_dashboard_") as d:
        folder, _, _ = try_fields.make(level, seed, folder=None)
        window = "true" if "--no-window" not in sys.argv else "false"
        with Rig(50, os.path.basename(folder), settings=same, extra=("arena:=" + folder, "gui:=" + window)) as rig:
            start, args = try_fields.PROGRAMS["full"]
            said = Path(d, "out.txt")
            with open(said, "w") as f:
                p = subprocess.Popen([sys.executable, "-m", "robox_simulation.run_code", str(start), *args], cwd=ROOT, stdout=f, stderr=subprocess.STDOUT,
                                     env={**os.environ, "TRY_ROBOT": f"{extra} BASKET={basket}", "ROBOX_RECORD": file, "PYTHONUNBUFFERED": "1"})
            try:
                t0 = rig.pose_time
                while p.poll() is None and rig.process.poll() is None and rig.pose_time - t0 < 560:
                    m = re.search(r"result: (\w+)", said.read_text())
                    if m:
                        time.sleep(1)
                        break
                    time.sleep(0.3)
                else:
                    m = None
                x, y = rig.pose[:2]
            finally:
                p.kill()
                p.wait()
            from field import describe
            goal = describe(level, seed)["route"][-1]
            near = math.dist((x, y), goal) < 0.25
            end = {"ok": bool(m and m.group(1) == "finish" and near), "said": m.group(1) if m else "stopped", "seconds": round(rig.pose_time - t0, 1)}
            if not m:
                print(said.read_text()[-1500:], file=sys.stderr)
            with open(file, "a") as f:
                f.write(json.dumps({"end": end}) + "\n")


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    os._exit(0)                                                     # the Gazebo library sometimes hangs while closing
