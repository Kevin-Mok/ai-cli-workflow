"""Exercise fix-hex-terminal-paste against a stub `hex` binary.

The stub keeps the Terminal paste value in a file and records every call, so
the tests never touch a real Hex install.
"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts/executable_fix-hex-terminal-paste'
PROG = 'fix-hex-terminal-paste'

STUB = '''#!/usr/bin/env python3
import os, pathlib, sys
with open(os.environ['CALLS'], 'a') as log:
    log.write(repr(sys.argv[1:]) + "\\n")
state = pathlib.Path(os.environ['STATE_FILE'])
started = pathlib.Path(os.environ['STATE_FILE'] + '.started')
def down():
    return os.environ.get('HEX_DOWN') == '1' and not started.exists()
args = sys.argv[1:]
if args[:2] == ['settings', 'get']:
    if down():
        sys.exit(3)
    value = state.read_text().strip() if state.exists() else \
        os.environ.get('SETTING', 'false')
    print(value)
elif args[:2] == ['settings', 'set']:
    if down():
        sys.exit(3)
    if os.environ.get('SET_FAIL') == '1':
        print('hex: refused', file=sys.stderr)
        sys.exit(1)
    state.write_text(args[3])
    print(f'Set {args[2]}')
elif args[:1] == ['start']:
    if os.environ.get('START_FAIL') == '1':
        print('hex: could not start', file=sys.stderr)
        sys.exit(1)
    started.write_text('yes')
else:
    print(f'hex: unknown {args}', file=sys.stderr)
    sys.exit(2)
'''


class FixHexTerminalPasteTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name)
        self.bin = self.root / 'bin'
        self.bin.mkdir()
        self.calls = self.root / 'calls.txt'
        self.calls.touch()
        stub = self.bin / 'hex'
        stub.write_text(STUB)
        stub.chmod(0o755)
        self.state = self.root / 'setting'
        self.env = {
            'PATH': f'{self.bin}:/usr/bin:/bin',
            'CALLS': str(self.calls),
            'STATE_FILE': str(self.state),
        }

    def tearDown(self):
        self.directory.cleanup()

    def invoke(self, *arguments, **overrides):
        env = dict(self.env)
        env.update(overrides)
        return subprocess.run([sys.executable, str(SCRIPT), *arguments],
                              capture_output=True, text=True, timeout=60,
                              env=env)

    def recorded(self):
        return [line for line in self.calls.read_text().splitlines() if line]

    def set_calls(self):
        return [call for call in self.recorded()
                if "'settings', 'set'" in call]

    def test_help_uses_the_typed_name(self):
        result = self.invoke('--help')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f'usage: {PROG}', result.stdout)
        self.assertIn('exit codes: 0 done', result.stdout)
        self.assertIn('--dry-run', result.stdout)

    def test_unknown_flag_is_a_usage_error(self):
        result = self.invoke('--sideways')
        self.assertEqual(result.returncode, 2)
        self.assertIn('--sideways', result.stderr)

    def test_missing_hex_is_a_runtime_failure(self):
        result = subprocess.run([sys.executable, str(SCRIPT)],
                                capture_output=True, text=True, timeout=60,
                                env={'PATH': '/usr/bin:/bin'})
        self.assertEqual(result.returncode, 3)
        self.assertIn('not on PATH', result.stderr)

    def test_already_on_changes_nothing(self):
        result = self.invoke(SETTING='true')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.set_calls(), [])
        self.assertIn('already on', result.stdout)

    def test_turns_the_setting_on(self):
        result = self.invoke(SETTING='false')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(self.set_calls()), 1)
        self.assertIn("'settings', 'set', 'paste_with_shift', 'true'",
                      self.set_calls()[0])
        self.assertEqual(self.state.read_text(), 'true')
        self.assertIn('Ctrl+Shift+V', result.stdout)

    def test_dry_run_writes_nothing(self):
        result = self.invoke('--dry-run', SETTING='false')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.set_calls(), [])
        self.assertFalse(self.state.exists())
        self.assertIn('Plan', result.stdout)

    def test_refused_change_is_a_runtime_failure(self):
        result = self.invoke(SETTING='false', SET_FAIL='1')
        self.assertEqual(result.returncode, 3)
        self.assertIn('refused', result.stderr)

    def test_starts_hex_when_it_is_down(self):
        result = self.invoke(HEX_DOWN='1', SETTING='false')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("'start'", ' '.join(self.recorded()))
        self.assertEqual(self.state.read_text(), 'true')

    def test_hex_that_will_not_start_is_a_runtime_failure(self):
        result = self.invoke(HEX_DOWN='1', START_FAIL='1')
        self.assertEqual(result.returncode, 3)
        self.assertIn('could not start', result.stderr)

    def test_json_reports_the_change(self):
        result = self.invoke('--json', SETTING='false')
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report['setting'], 'paste_with_shift')
        self.assertTrue(report['value'])
        self.assertTrue(report['changed'])

    def test_plain_output_has_no_glyphs(self):
        result = self.invoke('--plain', SETTING='false')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(result.stdout.isascii(), result.stdout)
        self.assertNotIn('✅', result.stdout)

    def test_quiet_prints_nothing(self):
        result = self.invoke('--quiet', SETTING='true')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, '')


if __name__ == '__main__':
    unittest.main()
