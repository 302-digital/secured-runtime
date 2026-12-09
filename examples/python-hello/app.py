"""Минимальный HTTP-сервис для проверки образа secured-runtime/python:
только стандартная библиотека, без шелла в образе, проверка здоровья самим интерпретатором."""
import os
import sys
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ADDR = os.environ.get("ADDR", ":8080")
HOST, _, PORT = ADDR.rpartition(":")
HOST = HOST or "0.0.0.0"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/healthz":
            body = b"ok\n"
        elif self.path == "/":
            body = f"hello from secured-runtime/python (uid={os.getuid()})\n".encode()
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):  # логи в stderr, без адреса клиента
        sys.stderr.write("%s\n" % (fmt % args))


def probe() -> int:
    # В образе нет ни шелла, ни curl: HEALTHCHECK вызывает сам интерпретатор.
    host = "127.0.0.1" if HOST in ("0.0.0.0", "") else HOST
    try:
        with urllib.request.urlopen(f"http://{host}:{PORT}/healthz", timeout=2) as r:
            return 0 if r.status == 200 else 1
    except Exception:
        return 1


if __name__ == "__main__":
    if "-healthcheck" in sys.argv:
        sys.exit(probe())
    srv = ThreadingHTTPServer((HOST, int(PORT)), Handler)
    print(f"listening on {ADDR}", file=sys.stderr, flush=True)
    srv.serve_forever()
