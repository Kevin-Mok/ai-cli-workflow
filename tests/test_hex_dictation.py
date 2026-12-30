"""Exercise the Hex dictation toggle against a stub `hex` binary.

The stub answers `status --json` and records `dictation` calls, so the tests
never touch a real Hex install or the audio stack.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts/executable_hex-dictation'
PROG = 'hex-dictation'

STATUS = {
    'version': 6,
    'status': 'status',
    'capture': {'state': 'idle', 'recording': None, 'pending_jobs': 0},
    'model': {'id': 'parakeet_unified_en', 'name': 'Parakeet Unified English', 'installed': True},
}

STUB = '''#!/usr/bin/env python3
import json, os, pathlib, sys
with open(os.environ['CALLS'], 'a') as log:
    log.write(json.dumps(sys.argv[1:]) + "\\n")
state_file = pathlib.Path(os.environ['STATE_FILE'])
def read_state():
    return state_file.read_text().strip() if state_file.exists() else os.environ.get('STATE', 'idle')
args = sys.argv[1:]
if args[:1] == ['status']:
    if os.environ.get('HEX_DOWN') == '1':
        sys.exit(3)
    report = json.loads(os.environ['STATUS'])
    report['capture']['state'] = read_state()
    print(json.dumps(report))
elif args[:1] == ['dictation'] and len(args) > 1:
    if os.environ.get('HEX_DOWN') == '1':
        sys.exit(3)
    if os.environ.get('REFUSE') == '1':
        print('hex: refused', file=sys.stderr)
        sys.exit(1)
    if read_state() == 'recording':
        # A real Hex keeps reporting the finished recording for a tick,
        # so a stop's follow-up status can still read "recording".
        state_file.write_text(os.environ.get('STOP_STATE', 'recording'))
    elif args[1] in ('toggle', 'start'):
        state_file.write_text('recording')
    else:
        state_file.write_text('idle')
'''

NOTIFY_STUB = '''#!/usr/bin/env python3
import json, os, sys
with open(os.environ['NOTIFY_LOG'], 'a') as log:
    log.write(json.dumps(sys.argv[1:]) + "\\n")
'''


class HexDictationTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name)
        self.bin = self.root / 'bin'
        self.bin.mkdir()
        self.calls = self.root / 'calls.jsonl'
        self.calls.touch()
        stub = self.bin / 'hex'
        stub.write_text(STUB)
        stub.chmod(0o755)
        notify = self.bin / 'notify-send'
        notify.write_text(NOTIFY_STUB)
        notify.chmod(0o755)
        self.state_file = self.root / 'state'
        self.notify_log = self.root / 'notify.jsonl'
        self.notify_log.touch()
        self.env = {
            'PATH': f'{self.bin}:/usr/bin:/bin',
            'CALLS': str(self.calls),
            'STATE_FILE': str(self.state_file),
            'NOTIFY_LOG': str(self.notify_log),
            'STATUS': json.dumps(STATUS),
        }

    def tearDown(self):
        self.directory.cleanup()

    def invoke(self, *arguments, **overrides):
        env = dict(self.env)
        env.update(overrides)
        return subprocess.run([sys.executable, str(SCRIPT), *arguments],
                              capture_output=True, text=True, timeout=60, env=env)

    def recorded(self):
        return [json.loads(line) for line in self.calls.read_text().splitlines() if line.strip()]

    def dictation_calls(self):
        return [call for call in self.recorded() if call[:1] == ['dictation']]

    def notifications(self):
        return [json.loads(line) for line in self.notify_log.read_text().splitlines() if line.strip()]

    def notification_bodies(self):
        return [arguments[-1] for arguments in self.notifications()]

    def test_help_uses_the_typed_name(self):
        result = self.invoke('--help')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f'usage: {PROG}', result.stdout)
        self.assertIn('exit codes: 0 done', result.stdout)

    def test_unknown_action_is_a_usage_error(self):
        result = self.invoke('sideways')
        self.assertEqual(result.returncode, 2)
        self.assertIn('sideways', result.stderr)

    def test_missing_hex_is_a_runtime_failure(self):
        env = dict(self.env)
        env.pop('CALLS')
        result = subprocess.run([sys.executable, str(SCRIPT), 'status'],
                                capture_output=True, text=True, timeout=60,
                                env={'PATH': '/usr/bin:/bin'})
        self.assertEqual(result.returncode, 3)
        self.assertIn('not on PATH', result.stderr)

    def test_status_reports_the_state(self):
        result = self.invoke('status', STATE='recording')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('dictating', result.stdout)
        self.assertIn('Parakeet Unified English', result.stdout)

    def test_status_json_parses(self):
        result = self.invoke('status', '--json', STATE='transcribing')
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report['state'], 'transcribing')
        self.assertTrue(report['running'])

    def test_toggle_passes_through_to_hex(self):
        result = self.invoke('toggle')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.dictation_calls(), [['dictation', 'toggle']])

    def test_start_notification_says_dictating(self):
        result = self.invoke('toggle')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.notification_bodies(), ['dictating'])

    def test_stop_notification_says_dictated(self):
        result = self.invoke('toggle', STATE='recording')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.notification_bodies(), ['dictated'])

    def test_stop_notification_says_dictated_while_transcribing(self):
        result = self.invoke('stop', STATE='recording', STOP_STATE='transcribing')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.notification_bodies(), ['dictated'])

    def test_cancel_notification_says_cancelled(self):
        result = self.invoke('cancel', STATE='recording')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.notification_bodies(), ['cancelled'])

    def test_block_stop_click_notification_says_dictated(self):
        result = self.invoke('block', BLOCK_BUTTON='1', STATE='recording')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.notification_bodies(), ['dictated'])

    def test_start_stop_and_cancel_pass_through(self):
        for action in ('start', 'stop', 'cancel'):
            result = self.invoke(action)
            self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.dictation_calls(), [['dictation', 'start'],
                                                  ['dictation', 'stop'],
                                                  ['dictation', 'cancel']])

    def test_hex_down_is_a_runtime_failure(self):
        result = self.invoke('toggle', HEX_DOWN='1')
        self.assertEqual(result.returncode, 3)
        self.assertIn('not running', result.stderr)

    def test_refused_dictation_is_a_runtime_failure(self):
        result = self.invoke('toggle', REFUSE='1')
        self.assertEqual(result.returncode, 3)
        self.assertIn('refused', result.stderr)

    def test_block_draws_markup_and_toggles_on_left_click(self):
        result = self.invoke('block', BLOCK_BUTTON='1')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('<span color=', result.stdout)
        self.assertEqual(self.dictation_calls(), [['dictation', 'toggle']])

    def test_block_without_a_click_does_not_toggle(self):
        result = self.invoke('block', STATE='idle')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.dictation_calls(), [])
        self.assertIn('idle', result.stdout)

    def test_block_plain_output_has_no_glyphs(self):
        result = self.invoke('block', '--plain', STATE='recording')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(result.stdout.isascii(), result.stdout)

    def test_missing_model_shows_unavailable(self):
        status = dict(STATUS)
        status['model'] = {'id': 'parakeet_unified_en', 'name': 'Parakeet', 'installed': False}
        result = self.invoke('block', STATUS=json.dumps(status))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('no model', result.stdout)

    def test_quiet_suppresses_status_output(self):
        result = self.invoke('status', '--quiet')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), '')


if __name__ == '__main__':
    unittest.main()
