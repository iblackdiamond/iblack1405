"""Serve only the console start page on the local network."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

PAGE = (Path(__file__).resolve().parent / "docs" / "index.html").read_bytes()


class Home(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ("/", "/index.html"):
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(PAGE)))
        self.end_headers()
        self.wfile.write(PAGE)


if __name__ == "__main__":
    with HTTPServer(("0.0.0.0", 8080), Home) as server:
        print("iBlack WebKit | http://<PC IPv4>:8080/ | Ctrl+C to stop", flush=True)
        server.serve_forever()
