import html
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import subprocess


class Cow(BaseHTTPRequestHandler):
    def do_GET(self):
        path = self.path.partition("?")[0]
        if path == "/healthz":
            body = b"ok\n"
        elif path == "/":
            try:
                art = subprocess.check_output(
                    ["bash", str(Path(__file__).with_name("wisecow.sh"))], timeout=4
                ).decode(errors="replace")
            except (OSError, subprocess.SubprocessError):
                self.send_error(503)
                return
            body = f"<pre>{html.escape(art)}</pre>".encode()
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 4499), Cow).serve_forever()
