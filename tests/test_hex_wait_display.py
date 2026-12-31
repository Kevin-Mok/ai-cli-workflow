#!/usr/bin/env python3
"""Tests for the Hex X-display pre-start wait."""

import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'executable_hex-wait-display'


class FakeXset:
    """Put a stub `xset` first on PATH that answers after N calls."""

    def __init__(self, directory, succeed_after=0, always_fail=False):
        self.path = Path(directory)
        self.calls = self.path / 'calls'
        xset = self.path / 'xset'
        if always_fail:
            succeed_after = 10_000
        xset.write_text(
            '#!/usr/bin/env bash\n'
            f'calls="{self.calls}"\n'
            'count=0\n'
            f'[ -f "$calls" ] && count=$(cat "$calls")\n'
            'count=$((count + 1))\n'
            'printf %s "$count" > "$calls"\n'
            f'if [ "$count" -gt {succeed_after} ]; then exit 0; fi\n'
            'exit 1\n'
        )
        xset.chmod(xset.stat().st_mode | stat.S_IEXEC)


class WaitDisplayTest(unittest.TestCase):
    def run_script(self, env=None, args=()):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), '--plain', *args],
            capture_output=True,
            text=True,
            timeout=30,
            env={**os.environ, **(env or {})},
        )
        return result

    def test_skips_without_display(self):
        result = self.run_script(env={'DISPLAY': ''})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('no DISPLAY set', result.stdout)

    def test_reachable_display_returns_immediately(self):
        with tempfile.TemporaryDirectory() as tmp:
            FakeXset(tmp, succeed_after=0)
            result = self.run_script(
                env={'DISPLAY': ':1', 'PATH': f'{tmp}:{os.environ["PATH"]}'},
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('already answers', result.stdout)

    def test_waits_for_late_display(self):
        with tempfile.TemporaryDirectory() as tmp:
            FakeXset(tmp, succeed_after=2)
            result = self.run_script(
                env={'DISPLAY': ':1', 'PATH': f'{tmp}:{os.environ["PATH"]}'},
                args=['--timeout', '10', '--interval', '0.1'],
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('is ready', result.stdout)

    def test_timeout_still_starts_hex(self):
        with tempfile.TemporaryDirectory() as tmp:
            FakeXset(tmp, always_fail=True)
            result = self.run_script(
                env={'DISPLAY': ':1', 'PATH': f'{tmp}:{os.environ["PATH"]}'},
                args=['--timeout', '0.3', '--interval', '0.05'],
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('did not answer', result.stderr)


if __name__ == '__main__':
    unittest.main()
