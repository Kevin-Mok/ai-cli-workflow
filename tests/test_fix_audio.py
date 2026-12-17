"""Offline CLI contract tests for fix-audio; no audio server needed."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'executable_fix-audio'


class FixAudioTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.bin = self.root / 'bin'
        self.bin.mkdir()
        self.log = self.root / 'calls.log'
        self.env = dict(os.environ, PATH=str(self.bin), HOME=str(self.root),
                        XDG_RUNTIME_DIR=str(self.root), FAKE_LOG=str(self.log))
        fake = self.bin / 'pactl'
        fake.write_text(f'#!{sys.executable}\n' + '''
import os, sys
a = sys.argv[1:]
log = os.environ.get('FAKE_LOG')
def record(line):
    if log:
        with open(log, 'a') as handle:
            handle.write(line + chr(10))
if a[:1] == ['get-default-sink']:
    if os.environ.get('PACTL_FAIL') == 'default':
        sys.exit(1)
    print(os.environ.get('DEFAULT_SINK', 'alc897_dual_output'))
    sys.exit(0)
if a[:1] == ['subscribe']:
    if os.environ.get('PACTL_FAIL') == 'subscribe':
        sys.exit(1)
    print(os.environ.get('SUBSCRIBE_OUTPUT', "Event 'change' on sink #14932"))
    sys.exit(0)
if a[:1] == ['set-sink-input-mute'] and len(a) >= 3:
    record('input ' + a[1] + ' ' + a[2])
    sys.exit(0)
if a[:1] == ['set-sink-mute'] and len(a) >= 3:
    record('sink ' + a[1] + ' ' + a[2])
    sys.exit(0)
if a[:2] == ['list', 'sinks']:
    if os.environ.get('PACTL_FAIL') == 'sinks':
        sys.exit(1)
    if os.environ.get('RECORD_LIST'):
        record('list-sinks')
    mute = 'yes' if os.environ.get('DEFAULT_SINK_MUTE') else 'no'
    print('Sink #14932' + chr(10) +
          chr(9) + 'State: RUNNING' + chr(10) +
          chr(9) + 'Name: alc897_dual_output' + chr(10) +
          chr(9) + 'Description: Fixture Dual Output' + chr(10) +
          chr(9) + 'Mute: ' + mute + chr(10) +
          chr(9) + 'Volume: front-left: 30853 /  47% / -16.54 dB,' +
          '   front-right: 30853 /  47% / -16.54 dB')
    sys.exit(0)
if a[:2] == ['list', 'sink-inputs']:
    if os.environ.get('PACTL_FAIL') == 'inputs':
        sys.exit(1)
    for chunk in os.environ.get('MUTE_INPUTS', 'mpv:100010:no:no').split(','):
        name, entry_id, mute, cork = chunk.strip().split(':')
        print('Sink Input #' + entry_id + chr(10) +
              chr(9) + 'Driver: PipeWire' + chr(10) +
              chr(9) + 'Sink: 14932' + chr(10) +
              chr(9) + 'Mute: ' + mute + chr(10) +
              chr(9) + 'Corked: ' + cork + chr(10) +
              chr(9) + 'Volume: mono: 65536 / 100% / 0.00 dB' + chr(10) +
              chr(9) + 'application.name = "' + name + '"')
    sys.exit(0)
sys.exit(64)
''')
        fake.chmod(0o755)

    def calls(self):
        return self.log.read_text().splitlines() if self.log.exists() else []

    def marker(self):
        return self.root / 'audio-mute' / 'intentional-default-sink-mute'

    def invoke(self, *args):
        self.assertTrue(SCRIPT.exists(), 'scripts/executable_fix-audio is not implemented')
        return subprocess.run([sys.executable, str(SCRIPT), *args],
                              env=self.env, capture_output=True, text=True)

    def test_healthy_chain_reports_ok_without_changes(self):
        result = self.invoke()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('Default sink: alc897_dual_output', result.stdout)
        self.assertIn('47%', result.stdout)
        self.assertIn('audible', result.stdout)
        self.assertEqual(self.calls(), [])

    def test_muted_stream_is_unmuted_by_default(self):
        self.env['MUTE_INPUTS'] = 'mpv:100010:yes:no'
        result = self.invoke()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('input 100010 0', self.calls())
        self.assertIn('unmuted', result.stdout.lower())

    def test_check_mode_reports_without_fixing(self):
        self.env['MUTE_INPUTS'] = 'mpv:100010:yes:no'
        result = self.invoke('--check')
        self.assertEqual(result.returncode, 1)
        self.assertEqual(self.calls(), [])
        self.assertIn('still muted', result.stdout)
        self.assertIn('without --check', result.stdout)

    def test_corked_stream_is_reported_not_uncorked(self):
        self.env['MUTE_INPUTS'] = 'mpv:100010:no:yes'
        result = self.invoke()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('paused in its client', result.stdout)
        self.assertEqual(self.calls(), [])

    def test_pattern_filters_streams(self):
        self.env['MUTE_INPUTS'] = 'mpv:100010:yes:no,Firefox:100011:yes:no'
        result = self.invoke('mpv', '--check')
        self.assertEqual(result.returncode, 1)
        self.assertIn('mpv', result.stdout)
        self.assertNotIn('Firefox', result.stdout)
        result = self.invoke('MPV')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('input 100010 0', self.calls())

    def test_no_pattern_match_is_failure(self):
        result = self.invoke('doesnotexist')
        self.assertEqual(result.returncode, 1)
        self.assertIn('No streams match', result.stdout)

    def test_muted_default_sink_is_fixed_in_fix_mode(self):
        self.env['DEFAULT_SINK_MUTE'] = '1'
        result = self.invoke()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('sink alc897_dual_output 0', self.calls())
        self.assertIn('unmuted', result.stdout.lower())
        result = self.invoke('--check')
        self.assertEqual(result.returncode, 1)
        self.assertIn('still muted', result.stdout)

    def test_missing_pactl_fails_cleanly(self):
        self.env['PATH'] = ''
        result = self.invoke()
        self.assertEqual(result.returncode, 1)
        self.assertIn('pactl', result.stdout + result.stderr)

    def test_pactl_failure_is_actionable_error(self):
        self.env['PACTL_FAIL'] = 'inputs'
        result = self.invoke()
        self.assertEqual(result.returncode, 1)
        self.assertIn('failed', (result.stdout + result.stderr).lower())

    def test_plain_mode_strips_emoji(self):
        result = self.invoke()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('✅', result.stdout)
        self.env['CLI_PLAIN'] = '1'
        result = self.invoke()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn('✅', result.stdout)

    def test_help_lists_flags_without_pactl(self):
        self.env['PATH'] = ''
        result = self.invoke('--help')
        self.assertEqual(result.returncode, 0)
        self.assertIn('--check', result.stdout)
        self.assertIn('--plain', result.stdout)
        self.assertIn('--watch', result.stdout)

    def test_watch_unmutes_unmarked_default_sink_mute(self):
        self.env['DEFAULT_SINK_MUTE'] = '1'
        result = self.invoke('--watch')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('sink alc897_dual_output 0', self.calls())
        self.assertIn('cleared accidental mute', result.stdout)
        self.assertFalse(self.marker().exists())

    def test_watch_respects_intentional_mute_marker(self):
        self.marker().parent.mkdir(parents=True, exist_ok=True)
        self.marker().write_text('')
        self.env['DEFAULT_SINK_MUTE'] = '1'
        result = self.invoke('--watch')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.calls(), [])
        self.assertTrue(self.marker().exists())

    def test_watch_clears_stale_marker_when_sink_unmuted(self):
        self.marker().parent.mkdir(parents=True, exist_ok=True)
        self.marker().write_text('')
        result = self.invoke('--watch')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.calls(), [])
        self.assertFalse(self.marker().exists())

    def test_watch_does_not_unmute_stream_mutes(self):
        self.env['MUTE_INPUTS'] = 'mpv:100010:yes:no'
        result = self.invoke('--watch')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.calls(), [])

    def test_watch_rejects_check_and_pattern(self):
        for args in (('--watch', '--check'), ('--watch', 'mpv')):
            with self.subTest(args=args):
                result = self.invoke(*args)
                self.assertEqual(result.returncode, 2)
                self.assertIn('--watch', result.stderr)

    def test_watch_ignores_client_connection_events(self):
        self.env['RECORD_LIST'] = '1'
        self.env['SUBSCRIBE_OUTPUT'] = "Event 'new' on client #1"
        result = self.invoke('--watch')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.calls().count('list-sinks'), 1)

    def test_watch_checks_after_sink_and_server_events(self):
        for line in ("Event 'change' on sink #14932", "Event 'change' on server"):
            with self.subTest(line=line):
                if self.log.exists():
                    self.log.unlink()
                self.env['RECORD_LIST'] = '1'
                self.env['SUBSCRIBE_OUTPUT'] = line
                result = self.invoke('--watch')
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(self.calls().count('list-sinks'), 2)

    def test_manual_fix_clears_intentional_marker(self):
        self.marker().parent.mkdir(parents=True, exist_ok=True)
        self.marker().write_text('')
        self.env['DEFAULT_SINK_MUTE'] = '1'
        result = self.invoke()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('sink alc897_dual_output 0', self.calls())
        self.assertFalse(self.marker().exists())


if __name__ == '__main__':
    unittest.main()
