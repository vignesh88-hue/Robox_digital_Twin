"""The dashboard: starts simulated missions and shows them in the browser.

    bash scripts/robot.sh dashboard          then open http://localhost:8026
Only this computer can open the page. Ctrl+C ends the dashboard and a running simulation.
"""
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE)]
PORT = int(os.environ.get("ROBOX_PORT", 8026))
lock = threading.Lock()
run = {"id": 0, "notes": [], "running": False, "end": None, "note": "Choose a level and a field, then press Reset and start."}
process = None


def stop():
    global process
    p, process = process, None
    if p and p.poll() is None:
        os.killpg(p.pid, signal.SIGTERM)
        try:
            p.wait(15)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)
            p.wait()
    run["running"] = False


def start(job):
    global run, process
    from field import describe
    level, seed, basket, mode = int(job["level"]), int(job["field"]), int(bool(job.get("basket"))), job["mode"]
    if level not in (2, 3, 4) or not 1 <= seed <= 99999 or mode not in ("fast", "gazebo"):
        raise ValueError("Level 2 to 4, field 1 to 99999")
    stop()
    run = r = {"id": time.time_ns() // 1000000, "notes": [], "running": True, "end": None, "mode": mode, "field": describe(level, seed),
               "note": "The fast simulation computes the whole run first, about 6 s." if mode == "fast" else "Gazebo is starting, about 20 s."}
    if mode == "fast":
        command, file = [sys.executable, str(HERE / "fast_run.py"), str(level), str(seed), "--basket", str(basket)], None
    else:
        file = tempfile.mkstemp(prefix="robox_notes_", suffix=".jsonl")[1]
        command = [sys.executable, str(HERE / "gazebo_run.py"), str(level), str(seed), str(basket), file]
        if not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")) or os.environ.get("ROBOX_GUI") == "false":
            command.append("--no-window")
    p = process = subprocess.Popen(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
    threading.Thread(target=follow, args=(r, p, file), daemon=True).start()


def follow(r, p, file):
    """Collects the notes of a run."""
    if file is None:
        out, err = p.communicate()
        if p.returncode == 0:
            data = json.loads(out)
            r.update(notes=data["notes"], end=data["end"], note="")
        elif p is process:
            r["note"] = "The simulation failed: " + (err.strip().splitlines() or ["no message"])[-1]
        r["running"] = False
        return
    errors = []
    for pipe in (p.stdout, p.stderr):
        threading.Thread(target=lambda q=pipe: errors.extend(q), daemon=True).start()
    with open(file) as f:
        part = ""
        while True:
            done = p.poll() is not None
            part += f.read()
            *lines, part = part.split("\n")
            for line in lines:
                d = json.loads(line)
                if "end" in d:
                    r.update(end=d["end"], running=False)
                else:
                    r["notes"].append(d)
                    r["note"] = "Gazebo drives in real time."
            if done and not lines:
                break
            time.sleep(0.1)
    os.unlink(file)
    r["note"] = "" if r["end"] else "Stopped." if p is not process else "The simulation ended early: " + (errors[-1].strip() if errors else "no message")
    r["running"] = False


def results():
    """The last results of every test set, newest first."""
    found = []
    for file in [*ROOT.glob("robot_programs/phase*/results/*/results.json"), *ROOT.glob("robox_testing/reports/*/report.json")]:
        try:
            d = json.loads(file.read_text(encoding="utf8"))
            rows = d["tests"] if isinstance(d, dict) else d
            name = d["name"] if isinstance(d, dict) else file.parent.name
            if re.fullmatch(r"[a-z]+\d+", name):               # small runs while the program was being written
                continue
            found.append({"name": name, "ok": sum(bool(r["ok"]) for r in rows), "all": len(rows), "time": file.stat().st_mtime})
        except (ValueError, KeyError, TypeError):
            continue
    return sorted(found, key=lambda r: -r["time"])[:12]


class Page(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def answer(self, body, kind="application/json", code=200):
        body = body.encode() if isinstance(body, str) else json.dumps(body, separators=(",", ":")).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def allowed(self):
        if self.headers.get("Host", "").rsplit(":", 1)[0] in ("localhost", "127.0.0.1"):
            return True
        self.answer("only from this computer", "text/plain", 403)

    def do_GET(self):
        if not self.allowed():
            return
        path, _, query = self.path.partition("?")
        if path == "/":
            self.answer((HERE / "index.html").read_text(encoding="utf8"), "text/html")
        elif path == "/api/run":
            r, begin = run, int(query.partition("from=")[2] or 0)
            n = len(r["notes"])
            self.answer({**r, "notes": r["notes"][begin:n], "count": n})
        elif path == "/api/results":
            self.answer(results())
        else:
            self.answer("not found", "text/plain", 404)

    def do_POST(self):
        if not self.allowed():
            return
        if self.headers.get("Content-Type") != "application/json":
            return self.answer("JSON please", "text/plain", 400)
        job = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
        try:
            with lock:
                if self.path == "/api/start":
                    start(job)
                elif self.path == "/api/stop":
                    stop()
                    run["note"] = "Stopped."
            self.answer({"id": run["id"]})
        except (ValueError, KeyError, TypeError) as e:
            self.answer(str(e), "text/plain", 400)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Page)
    server.daemon_threads = True
    print(f"Open http://localhost:{PORT} in your browser. Ctrl+C ends the dashboard.", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        stop()
