"""Loopback only. Serve one page and the fixed synthetic voice fixture."""

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VOICE = ROOT / "runtime/bowl.ogg"
HOST = "127.0.0.1:8765"


def serve(questions, search):
    class Demo(BaseHTTPRequestHandler):
        timeout = 15

        def log_message(self, *args):
            pass

        def reply(self, body, mime="application/json"):
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'",
            )
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.headers.get("Host") != HOST:
                return self.send_error(403)
            if self.path == "/":
                self.reply(
                    (ROOT / "demo.html").read_bytes(), "text/html; charset=utf-8"
                )
            elif self.path == "/cases":
                self.reply(
                    json.dumps(
                        dict(questions=questions, voice=VOICE.is_file())
                    ).encode()
                )
            elif self.path == "/clip" and VOICE.is_file():
                self.reply(VOICE.read_bytes(), "audio/ogg")
            else:
                self.send_error(404)

        def do_POST(self):
            if (
                self.headers.get("Host") != HOST
                or self.headers.get("Origin") != "http://" + HOST
                or self.headers.get("Content-Type") != "application/json"
            ):
                return self.send_error(403)
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 4096:
                    return self.send_error(413)
                if self.path == "/voice":
                    self.rfile.read(size)
                    from bot.runtime import transcribe

                    if not (Path.home() / ".cache/whisper/medium.pt").is_file():
                        return self.send_error(503)
                    query = transcribe(VOICE.read_bytes())
                elif self.path == "/search":
                    query = json.loads(self.rfile.read(size))
                else:
                    return self.send_error(404)
                if not isinstance(query, str) or not 0 < len(query.strip()) <= 500:
                    return self.send_error(400)
                self.reply(json.dumps(search(query.strip())).encode())
            except (ValueError, UnicodeError):
                self.send_error(400)
            except Exception:
                self.send_error(500)

    with HTTPServer(("127.0.0.1", 8765), Demo) as server:
        print("http://" + HOST, flush=True)
        server.serve_forever()
