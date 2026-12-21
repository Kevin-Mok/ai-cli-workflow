"""Contract tests for the Tailscale mobile-data e2e mock server."""
import json
import socket
import subprocess
import sys
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SERVER = ROOT / "scripts/tailscale_e2e_mock/server.py"


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


class TailscaleE2EMockTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.port = free_port()
        cls.proc = subprocess.Popen(
            [sys.executable, str(SERVER), "--port", str(cls.port), "--plain"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        cls.base = f"http://127.0.0.1:{cls.port}"
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            try:
                urllib.request.urlopen(f"{cls.base}/api/health", timeout=1).close()
                return
            except OSError:
                if cls.proc.poll() is not None:
                    raise RuntimeError(cls.proc.stderr.read())
                time.sleep(0.05)
        raise RuntimeError("mock server did not start")

    @classmethod
    def tearDownClass(cls):
        cls.proc.terminate()
        try:
            cls.proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            cls.proc.kill()
            cls.proc.wait()
        cls.proc.stdout.close()
        cls.proc.stderr.close()

    def get(self, path):
        with urllib.request.urlopen(self.base + path, timeout=3) as res:
            return res.status, res.read().decode()

    def test_health_items_profile_and_page(self):
        status, body = self.get("/api/health")
        self.assertEqual(status, 200)
        health = json.loads(body)
        self.assertEqual(health["status"], "ok")
        self.assertEqual(health["checks"]["database"], "mock-ok")
        self.assertIn("/assets/app.js", self.get("/")[1])
        self.assertEqual(json.loads(self.get("/api/items")[1])["count"], 4)
        self.assertEqual(json.loads(self.get("/api/profile")[1])["role"], "e2e")
        self.assertIn("body", self.get("/assets/style.css")[1])
        self.assertEqual(json.loads(self.get("/data/items.json")[1])["items"][0]["name"], "alpha")

    def test_echo_post(self):
        req = urllib.request.Request(
            self.base + "/api/echo",
            data=json.dumps({"message": "hi"}).encode(),
            headers={"content-type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=3) as res:
            body = json.loads(res.read())
        self.assertEqual(res.status, 200)
        self.assertEqual(body["received"], {"message": "hi"})
        self.assertEqual(body["method"], "POST")

    def test_edge_routes(self):
        self.assertEqual(json.loads(self.get("/api/slow?ms=10")[1])["sleptMs"], 10)
        self.assertEqual(json.loads(self.get("/api/large?kb=2")[1])["kb"], 2)
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self.get("/api/status-code?code=418")
        self.assertEqual(ctx.exception.code, 418)
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self.get("/nope")
        self.assertEqual(ctx.exception.code, 404)


if __name__ == "__main__":
    unittest.main()
