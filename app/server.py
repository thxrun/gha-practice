"""Tiny API used to practise building, testing and deploying a container."""
import json
import os
import signal
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

VERSION = os.environ.get("APP_VERSION", "dev")
# Only remember whether the secret is set. Never return or log its value.
SECRET_SET = bool(os.environ.get("APP_SECRET"))


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            self.reply(200, {"status": "ok", "version": VERSION, "secret_set": SECRET_SET})
        elif self.path == "/":
            self.reply(200, {"message": "Hello from gha-practice"})
        else:
            self.reply(404, {"error": "not found"})

    def reply(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    # Exit straight away on "docker stop" instead of waiting to be killed
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    print(f"Listening on port 8000 (version {VERSION})", flush=True)
    ThreadingHTTPServer(("", 8000), Handler).serve_forever()
