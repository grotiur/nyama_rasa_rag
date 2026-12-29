"""Expose Rasa on the public webchat port, with or without the /api/webchat prefix."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import os
import urllib.error
import urllib.request

UPSTREAM = os.getenv("RASA_UPSTREAM", "http://127.0.0.1:5007").rstrip("/")
PORT = int(os.getenv("WEBCHAT_PORT", "5006"))
PREFIX = os.getenv("WEBCHAT_PREFIX", "/api/webchat").rstrip("/") or "/api/webchat"
HOP_BY_HOP = {
    "connection",
    "keep-alive",
    "proxy-authenticate",
    "proxy-authorization",
    "te",
    "trailers",
    "transfer-encoding",
    "upgrade",
    "host",
    "content-length",
}


def upstream_path(raw_path):
    path = raw_path or "/"
    if path == PREFIX or path.startswith(PREFIX + "/"):
        stripped = path[len(PREFIX):] or "/"
        return stripped if stripped.startswith("/") else "/" + stripped
    return path


class WebchatProxy(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        return

    def do_GET(self):
        self.proxy()

    def do_POST(self):
        self.proxy()

    def do_PUT(self):
        self.proxy()

    def do_OPTIONS(self):
        self.proxy()

    def do_HEAD(self):
        self.proxy()

    def proxy(self):
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length > 0 else None
        target = UPSTREAM + upstream_path(self.path)
        headers = {
            key: value
            for key, value in self.headers.items()
            if key.lower() not in HOP_BY_HOP
        }
        request = urllib.request.Request(target, data=body, method=self.command, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                payload = response.read()
                self.send_response(response.status)
                self.copy_headers(response.headers, len(payload))
                if self.command != "HEAD":
                    self.wfile.write(payload)
        except urllib.error.HTTPError as error:
            payload = error.read()
            self.send_response(error.code)
            self.copy_headers(error.headers, len(payload))
            if self.command != "HEAD":
                self.wfile.write(payload)
        except Exception:
            payload = b'{"status":"unavailable"}'
            self.send_response(503)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(payload)

    def copy_headers(self, headers, length):
        for key, value in headers.items():
            if key.lower() in HOP_BY_HOP:
                continue
            self.send_header(key, value)
        self.send_header("Content-Length", str(length))
        self.end_headers()


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", PORT), WebchatProxy).serve_forever()
