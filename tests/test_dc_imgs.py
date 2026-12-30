#!/usr/bin/env python3
"""Tests for scripts/executable_dc-imgs against a fake local Discord API."""

from __future__ import annotations

import json
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "executable_dc-imgs"
MSG_ID = "1587942090677952654"
CHANNEL_ID = "1582831690252812300"
GUILD_ID = "1582831201968980202"
PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 32


class FakeDiscord(BaseHTTPRequestHandler):
    def log_message(self, *a):  # silence
        pass

    def _json(self, payload, code=200):
        body = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path
        host = f"http://127.0.0.1:{self.server.server_port}"
        if path == "/users/@me/guilds":
            return self._json([{"id": GUILD_ID, "name": "hevin"}])
        if path == f"/guilds/{GUILD_ID}/channels":
            return self._json([{"id": CHANNEL_ID, "name": "house-ideas", "type": 0}])
        if path == f"/guilds/{GUILD_ID}/threads/active":
            return self._json({"threads": []})
        if path == "/users/@me/channels":
            return self._json([])
        if path == f"/channels/{CHANNEL_ID}/messages/{MSG_ID}":
            return self._json({
                "id": MSG_ID,
                "attachments": [
                    {"filename": "room one.png", "url": f"{host}/file.png", "content_type": "image/png"},
                    {"filename": "notes.txt", "url": f"{host}/file.txt", "content_type": "text/plain"},
                ],
            })
        if path == f"/channels/{CHANNEL_ID}/messages":
            return self._json([{
                "id": MSG_ID,
                "attachments": [{"filename": "room.png", "url": f"{host}/file.png",
                                 "content_type": "image/png"}],
            }])
        if path == "/file.png":
            body = PNG
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        return self._json({"message": "not found"}, 404)


def serve():
    srv = HTTPServer(("127.0.0.1", 0), FakeDiscord)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def run(args, env_api, tmp_path, token="test-token"):
    env = {"PATH": "/usr/bin:/bin", "HOME": str(tmp_path), "DC_IMGS_API": env_api,
           "DISCORD_BOT_TOKEN": token}
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True,
                          text=True, env=env, timeout=60)


def main() -> int:
    srv = serve()
    api = f"http://127.0.0.1:{srv.server_port}"
    ok = True

    def check(label, cond, detail=""):
        nonlocal ok
        print(("PASS " if cond else "FAIL ") + label + (f" :: {detail}" if not cond else ""))
        ok = ok and cond

    tmp = Path(__import__("tempfile").mkdtemp(prefix="dc-imgs-test-"))
    out = tmp / "out"

    r = run(["--help"], api, tmp)
    check("--help exit 0", r.returncode == 0, r.stderr)
    check("--help names dc-imgs", "usage: dc-imgs" in r.stdout, r.stdout)

    r = run(["--bogus"], api, tmp)
    check("unknown flag exit 2", r.returncode == 2, r.stderr)
    check("unknown flag named", "--bogus" in r.stderr, r.stderr)

    r = run([], api, tmp)
    check("no ids exit 2", r.returncode == 2, r.stderr)

    r = run(["--msg", MSG_ID, "--env-file", str(tmp / "nope.env")], api, tmp, token="")
    check("missing token exit 2", r.returncode == 2, r.stderr)
    check("missing token names path", "nope.env" in r.stderr, r.stderr)

    r = run(["--msg", MSG_ID, "-d", str(out)], api, tmp)
    check("msg download exit 0", r.returncode == 0, r.stderr)
    files = sorted(p.name for p in out.glob("*") if p.is_file())
    check("msg image downloaded", len(files) == 1 and files[0].endswith(".png"), str(files))
    check("msg skips non-image", not any(f.endswith(".txt") for f in files), str(files))

    r = run(["--channel", CHANNEL_ID, "--limit", "5", "-d", str(tmp / "c"), "--json"], api, tmp)
    check("--json exit 0", r.returncode == 0, r.stderr)
    parsed = json.loads(r.stdout) if r.stdout.strip() else {}
    check("--json parses with files", parsed.get("count") == 1 and parsed.get("files"), r.stdout)

    r = run(["--channel", CHANNEL_ID, "--limit", "5", "-d", str(tmp / "p"), "--dry-run", "--plain"], api, tmp)
    check("--plain exit 0", r.returncode == 0, r.stderr)
    check("--plain is glyph-free", all(ord(ch) < 0x2500 for ch in r.stdout), r.stdout)
    check("--dry-run writes nothing", not (tmp / "p" / "room.png").exists())

    r = run(["--msg", "999", "--channel", CHANNEL_ID, "-d", str(tmp / "x")], api, tmp)
    check("unknown message exit 3", r.returncode == 3, r.stderr)

    srv.shutdown()
    print("FAILURES" if not ok else "ALL PASS")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
