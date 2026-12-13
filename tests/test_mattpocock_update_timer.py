"""Exercise the installer through its CLI without touching the user manager."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts/executable_setup-mattpocock-update-timer'


class Installer(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        binary = self.home / 'bin'
        binary.mkdir()
        self.log = self.home / 'calls'
        for name in ('codex', 'systemctl'):
            path = binary / name
            path.write_text('#!/bin/sh\nprintf "%s\\n" "' + name + ' $*" >> "$CALL_LOG"\n'
                            'if [ "$FAIL_REFRESH" = 1 ] && [ "$2" = marketplace ]; then exit 9; fi\n')
            path.chmod(0o755)
        self.env = dict(os.environ, HOME=str(self.home), PATH=str(binary)+':/usr/bin:/bin',
                        CALL_LOG=str(self.log), FAIL_REFRESH='0')
        self.env.pop('XDG_CONFIG_HOME', None)

    def run_cli(self, *args):
        self.assertTrue(SCRIPT.is_file(), 'Installer is missing')
        return subprocess.run([sys.executable, str(SCRIPT), *args, '--plain'], env=self.env,
                              capture_output=True, text=True, timeout=15)

    def test_enable_idempotent_and_disable(self):
        for _ in range(2):
            result = self.run_cli('--enable')
            self.assertEqual(result.returncode, 0, result.stderr+result.stdout)
        units = self.home / '.config/systemd/user'
        timer = (units / 'mattpocock-update.timer').read_text()
        self.assertIn('OnCalendar=*-*-* 09:00:00', timer)
        self.assertIn('Persistent=true', timer)
        self.assertIn(str(SCRIPT), (units / 'mattpocock-update.service').read_text())
        self.assertIn('enable --now mattpocock-update.timer', self.log.read_text())
        self.assertEqual(self.run_cli('--disable').returncode, 0)
        self.assertIn('disable --now mattpocock-update.timer', self.log.read_text())

    def test_check_no_install_and_plain_output(self):
        result = self.run_cli('--check')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(result.stdout.isascii())
        self.assertFalse((self.home / '.config').exists())
        self.assertFalse(self.log.exists())

    def test_foreign_unit_preserved(self):
        units = self.home / '.config/systemd/user'
        units.mkdir(parents=True)
        target = units / 'mattpocock-update.timer'
        target.write_text('foreign\n')
        self.assertNotEqual(self.run_cli('--enable').returncode, 0)
        self.assertEqual(target.read_text(), 'foreign\n')
        self.assertFalse((units / 'mattpocock-update.service').exists())

    def test_update_refresh_then_install_and_fail_closed(self):
        result = self.run_cli('--update')
        self.assertEqual(result.returncode, 0, result.stderr+result.stdout)
        self.assertEqual(self.log.read_text().splitlines(), [
            'codex plugin marketplace upgrade mattpocock',
            'codex plugin add mattpocock-skills@mattpocock'])
        self.log.unlink()
        self.env['FAIL_REFRESH'] = '1'
        self.assertNotEqual(self.run_cli('--update').returncode, 0)
        self.assertEqual(self.log.read_text().splitlines(), ['codex plugin marketplace upgrade mattpocock'])
