"""Busywallet local companion health service (scaffold only).

This service does NOT perform face swapping and never accepts image frames.
It only exposes a local health endpoint so the web app can detect the companion.
"""
from http.server import BaseHTTPRequestHandler, HTTPServer
import json

ALLOWED_ORIGIN = "https://busywallet2-glitch.github.io"
HOST = "127.0.0.1"
PORT = 8765


class Handler(BaseHTTPRequestHandler):
    def end_headers(self):
        origin = self.headers.get("Origin")
        if origin == ALLOWED_ORIGIN:
            self.send_header("Access-Control-Allow-Origin", ALLOWED_ORIGIN)
            self.send_header("Vary", "Origin")
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_GET(self):
        if self.path != "/health":
            self.send_error(404)
            return
        payload = {
            "service": "busywallet-local-engine",
            "version": "0.1.0-scaffold",
            "ready": True,
            "inferenceReady": False,
            "modelLicenseVerified": False,
        }
        body = json.dumps(payload).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, _format, *_args):
        # Do not log request details.
        return


if __name__ == "__main__":
    print(f"Busywallet companion scaffold listening on http://{HOST}:{PORT}")
    print("Health endpoint only; no inference or frame upload is implemented.")
    HTTPServer((HOST, PORT), Handler).serve_forever()
