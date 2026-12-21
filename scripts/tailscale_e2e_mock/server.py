#!/usr/bin/env python3
"""Mock HTTP server for Tailscale mobile-data e2e testing.

Binds localhost:8787 by default. Tailscale Serve proxies the tailnet HTTPS
endpoint to this server. Uses only the Python standard library.
"""

import argparse
import json
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
PLAIN = False


def cli_emoji(glyph):
    return "" if PLAIN else f"{glyph} "


class Handler(BaseHTTPRequestHandler):
    server_version = "MockE2E/1.0"

    def log_message(self, fmt, *args):
        print(
            f"{cli_emoji('📥')}{datetime.now(timezone.utc).isoformat()} "
            f"{self.client_address[0]} {fmt % args}",
            flush=True,
        )

    def send_json(self, status, body):
        raw = json.dumps(body, indent=2).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(raw)

    def send_file(self, path):
        if not path.is_file():
            return self.send_json(404, {"error": "not_found", "path": str(path)})
        content_type = {
            ".html": "text/html; charset=utf-8",
            ".css": "text/css; charset=utf-8",
            ".js": "application/javascript; charset=utf-8",
            ".json": "application/json; charset=utf-8",
            ".svg": "image/svg+xml",
        }.get(path.suffix, "application/octet-stream")
        raw = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "content-type")
        self.end_headers()

    def do_GET(self):
        url = urlparse(self.path)
        route = url.path
        query = parse_qs(url.query)

        if route == "/api/health":
            health = json.loads((DATA / "health.json").read_text())
            health["timestamp"] = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
            health["client"] = self.client_address[0]
            health["host"] = self.headers.get("Host", "")
            return self.send_json(200, health)
        if route == "/api/items":
            return self.send_json(200, json.loads((DATA / "items.json").read_text()))
        if route == "/api/profile":
            return self.send_json(200, json.loads((DATA / "profile.json").read_text()))
        if route == "/api/slow":
            ms = max(0, min(10000, int(query.get("ms", ["500"])[0])))
            time.sleep(ms / 1000)
            return self.send_json(200, {"sleptMs": ms})
        if route == "/api/large":
            kb = max(1, min(4096, int(query.get("kb", ["256"])[0])))
            return self.send_json(200, {"kb": kb, "data": "x" * (kb * 1024)})
        if route == "/api/status-code":
            code = max(400, min(599, int(query.get("code", ["500"])[0])))
            return self.send_json(code, {"error": "mock_error", "status": code})
        if route in ("/", "/index.html"):
            return self.send_file(ROOT / "index.html")
        if route.startswith("/assets/"):
            asset = (ROOT / "assets" / route.removeprefix("/assets/")).resolve()
            if ROOT in asset.parents:
                return self.send_file(asset)
        if route.startswith("/data/"):
            item = (ROOT / "data" / route.removeprefix("/data/")).resolve()
            if DATA in item.parents:
                return self.send_file(item)
        return self.send_json(404, {"error": "not_found", "path": route})

    def do_POST(self):
        route = urlparse(self.path).path
        length = int(self.headers.get("Content-Length", "0") or 0)
        raw = self.rfile.read(min(length, 1_000_000))
        if route != "/api/echo":
            return self.send_json(404, {"error": "not_found", "path": route})
        try:
            body = json.loads(raw or b"{}")
        except json.JSONDecodeError:
            return self.send_json(400, {"error": "invalid_json"})
        return self.send_json(200, {
            "received": body,
            "method": "POST",
            "client": self.client_address[0],
            "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        })


def main():
    global PLAIN
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8787)
    parser.add_argument("--plain", action="store_true", help="ASCII-only output")
    args = parser.parse_args()
    PLAIN = args.plain
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(
        f"{cli_emoji('🌐')}mock e2e server on http://{args.host}:{args.port}",
        flush=True,
    )
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
