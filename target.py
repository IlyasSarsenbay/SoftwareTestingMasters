"""A small local-only HTTP target for SIS 4 performance testing.

Run from this directory with: python target.py
The server binds only to 127.0.0.1:8000.
"""

import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


# SIS 4 change from the handout's baseline (5 workers, 0.05 s):
# use 6 workers that each spend 0.08 s processing a request.
# The theoretical service capacity is therefore 6 / 0.08 = 75 requests/s.
WORKERS = 6
WORK_SECONDS = 0.08

gate = threading.Semaphore(WORKERS)


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def handle(self):
        try:
            super().handle()
        except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError):
            # Locust closes keep-alive sockets when a timed load level ends.
            pass

    def do_GET(self):
        if self.path != "/items" and not self.path.startswith("/items/"):
            body = json.dumps({"ok": False, "error": "not found"}).encode()
            self.send_response(404)
        else:
            with gate:
                time.sleep(WORK_SECONDS)
                body = json.dumps({"ok": True, "path": self.path}).encode()
            self.send_response(200)

        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError):
            # A client can disconnect while the local server is draining the
            # final queued requests when a load level ends.
            pass

    def log_message(self, *_args):
        pass


if __name__ == "__main__":
    print("Listening on http://127.0.0.1:8000")
    print(f"Capacity: {WORKERS} / {WORK_SECONDS} s = {WORKERS / WORK_SECONDS:.1f} requests/s")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
