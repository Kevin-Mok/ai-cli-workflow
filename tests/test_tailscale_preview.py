"""Regression checks for the tailscale-preview helper script."""

from __future__ import annotations

import selectors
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


if __name__ == '__main__':
    unittest.main()
