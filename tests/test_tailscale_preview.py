"""Regression checks for the tailscale-preview helper script."""

from __future__ import annotations

import json
import selectors
import shutil
import socket
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'dot_agents/skills/tailscale-preview/scripts/preview.py'


class PreviewScriptTest(unittest.TestCase):
    def test_dry_run_reports_wildcard_bind_and_phone_url(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'index.html').write_text('<h1>hi</h1>\n')
            run = subprocess.run(
                [sys.executable, str(SCRIPT), '--dry-run', '--plain', '--dir', str(root),
                 '--start-port', '8090'],
                capture_output=True, text=True, timeout=60, check=False)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn('bind     0.0.0.0:', run.stdout)
        self.assertIn('phone    http://', run.stdout)

    def test_rejects_out_of_range_port(self):
        run = subprocess.run(
            [sys.executable, str(SCRIPT), '--dry-run', '--port', '99999'],
            capture_output=True, text=True, timeout=60, check=False)
        self.assertEqual(run.returncode, 2)

    def test_ready_banner_reaches_a_pipe_before_the_server_stops(self):
        # A preview started with stdout piped must announce its URLs immediately;
        # buffered output hides the phone URL for the whole server lifetime.
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'index.html').write_text('<h1>hi</h1>\n')
            process = subprocess.Popen(
                [sys.executable, str(SCRIPT), '--plain', '--quiet', '--dir', str(root),
                 '--start-port', '8091'],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            try:
                with selectors.DefaultSelector() as selector:
                    selector.register(process.stdout, selectors.EVENT_READ)
                    line = process.stdout.readline() if selector.select(timeout=20) else ''
            finally:
                process.terminate()
                process.communicate(timeout=30)
        self.assertTrue(line.startswith('Preview ready'), f'no early banner, got {line!r}')


    def test_runner_mode_uses_host_port_env_and_replaces_a_fixed_runner(self):
        run = subprocess.run(
            [sys.executable, str(SCRIPT), '--dry-run', '--plain',
             '--runner', 'node scripts/serve-static.mjs', '--start-port', '8093'],
            capture_output=True, text=True, timeout=60, check=False)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn('mode     runner', run.stdout)
        self.assertIn('bind     0.0.0.0:8093', run.stdout)

    def test_auto_detects_a_dockerfile_and_infers_the_expose_port(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'Dockerfile').write_text(
                'FROM node:22\nEXPOSE 3000\nCMD ["node", "server.js"]\n')
            run = subprocess.run(
                [sys.executable, str(SCRIPT), '--dry-run', '--plain', '--dir', str(root),
                 '--start-port', '8095'],
                capture_output=True, text=True, timeout=60, check=False)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn('mode     docker', run.stdout)
        self.assertIn('-p 0.0.0.0:8095:3000', run.stdout)
        self.assertIn('phone    http://', run.stdout)

    def test_compose_ports_give_the_container_port(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'compose.yaml').write_text(
                'services:\n  web:\n    build: .\n    ports:\n      - "8080:3000"\n')
            run = subprocess.run(
                [sys.executable, str(SCRIPT), '--dry-run', '--plain', '--dir', str(root),
                 '--start-port', '8095'],
                capture_output=True, text=True, timeout=60, check=False)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn('mode     docker', run.stdout)
        self.assertIn(':3000', run.stdout)

    @unittest.skipUnless(shutil.which('node'), 'node is not installed')
    def test_json_mode_keeps_the_runner_chatter_out_of_stdout(self):
        # `--json` must be machine readable even when the supervised app prints.
        site = 'console.log("child chatter");\n' \
               'const http = require("node:http");\n' \
               'http.createServer((req, res) => res.end("ok"))\n' \
               '  .listen(Number(process.env.PORT), process.env.HOST);\n'
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'serve.js').write_text(site)
            with socket.socket() as spare:
                spare.bind(('127.0.0.1', 0))
                port = spare.getsockname()[1]
            process = subprocess.Popen(
                [sys.executable, str(SCRIPT), '--runner', 'node serve.js',
                 '--dir', str(root), '--port', str(port), '--json', '--quiet'],
                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
            try:
                with selectors.DefaultSelector() as selector:
                    selector.register(process.stdout, selectors.EVENT_READ)
                    raw = b''
                    while b'"ready"' not in raw:
                        if not selector.select(timeout=30):
                            break
                        chunk = process.stdout.read1(65536)
                        if not chunk:
                            break
                        raw += chunk
            finally:
                process.terminate()
                output, _ = process.communicate(timeout=30)
            raw += output
        payload = json.loads(raw.decode())
        self.assertTrue(payload['ready'])
        self.assertIn('phone_url', payload)

    @unittest.skipUnless(shutil.which('node'), 'node is not installed')
    def test_sigterm_stops_the_runner_child(self):
        site = 'import { createServer } from "node:http";\n' \
               'import { readFile } from "node:fs/promises";\n' \
               'const host = process.env.HOST || "127.0.0.1";\n' \
               'const port = Number(process.env.PORT || 3000);\n' \
               'createServer(async (req, res) => { res.writeHead(200); ' \
               'res.end(await readFile(new URL("./index.html", import.meta.url))); })' \
               '.listen(port, host);\n'
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'index.html').write_text('<h1>hi</h1>\n')
            (root / 'serve.mjs').write_text(site)
            with socket.socket() as spare:
                spare.bind(('127.0.0.1', 0))
                port = spare.getsockname()[1]
            process = subprocess.Popen(
                [sys.executable, str(SCRIPT), '--runner', 'node serve.mjs',
                 '--dir', str(root), '--port', str(port), '--quiet'],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            banner = b''
            try:
                with selectors.DefaultSelector() as selector:
                    selector.register(process.stdout, selectors.EVENT_READ)
                    while str(port).encode() not in banner:
                        if not selector.select(timeout=30):
                            break
                        chunk = process.stdout.read1(65536)
                        if not chunk:
                            break
                        banner += chunk
                self.assertIn(str(port).encode(), banner,
                              f'runner never announced its port: {banner!r}')
            finally:
                process.terminate()
                process.communicate(timeout=30)
            self.assertEqual(process.returncode, 0)
        with socket.socket() as probe:
            probe.settimeout(1)
            self.assertNotEqual(probe.connect_ex(('127.0.0.1', port)), 0,
                                'child server still listening after SIGTERM')

if __name__ == '__main__':
    unittest.main()
