"""Start RoboX Garage:  python garage_game/start.py   (Ctrl+C stops it)"""

import argparse
import sys
import webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


class Handler(SimpleHTTPRequestHandler):
    # Set here because some Windows computers have the wrong type for .js in the registry.
    extensions_map = {
        ".html": "text/html; charset=utf-8",
        ".css": "text/css; charset=utf-8",
        ".js": "text/javascript; charset=utf-8",
        "": "text/plain; charset=utf-8",
    }

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")  # edits show after a page reload
        super().end_headers()

    def log_message(self, *args):
        pass


class Server(ThreadingHTTPServer):
    # On Windows, reuse would let two servers share one port.
    allow_reuse_address = sys.platform != "win32"


def main():
    parser = argparse.ArgumentParser(description="Start RoboX Garage in your browser.")
    parser.add_argument("--port", type=int, default=8060)
    parser.add_argument("--no-browser", action="store_true", help="do not open the page")
    args = parser.parse_args()

    handler = partial(Handler, directory=str(Path(__file__).resolve().parent))
    for port in range(args.port, args.port + 10):
        try:
            server = Server(("127.0.0.1", port), handler)
            break
        except OSError:
            continue
    else:
        sys.exit(f"Ports {args.port} to {args.port + 9} are all in use. Try --port with another number.")

    url = f"http://127.0.0.1:{port}/"
    print(f"RoboX Garage is at {url}  (Ctrl+C to stop)", flush=True)
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
