"""ai-pace start-clock regressions.

Covers detection of 5h windows that providers only open on first use, the
terminal-activity gate, per-provider cooldown, the minimal starter commands,
and the `zai-plan-doctor --poke` probe used for Z.ai.
"""
import contextlib
import io
import json
import os
import runpy
import tempfile
import time
import unittest
import unittest.mock
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / 'dot_local/bin/executable_ai-pace-start-clock'
DOCTOR = REPO / 'dot_local/bin/executable_zai-plan-doctor'


def load(path, name):
    return runpy.run_path(str(path), run_name=name)


def pace_state(zai_reset=None, claude_reset='2026-12-22T15:50:00-05:00', zai_left=100.0,
               claude_left=52.0):
    return {'lanes': [
        {'provider': 'zai', 'windows': [
            {'id': 'five_hour', 'label': '5h', 'remaining_pct': zai_left, 'resets_at': zai_reset, 'resets_in': '—'},
            {'id': 'weekly', 'label': '7d', 'remaining_pct': 93.0, 'resets_at': '2026-12-27T16:00:00-05:00'},
        ]},
        {'provider': 'claude', 'windows': [
            {'id': 'five_hour', 'label': '5h', 'remaining_pct': claude_left, 'resets_at': claude_reset},
            {'id': 'seven_day', 'label': '7d', 'remaining_pct': 72.0, 'resets_at': '2026-12-24T18:00:00-05:00'},
        ]},
        {'provider': 'codex', 'windows': [
            {'id': 'five_hour', 'label': '5h', 'remaining_pct': 100.0,
             'resets_at': '2026-12-22T20:28:27-05:00'},
        ]},
        {'provider': 'opendesign', 'windows': [
            {'id': 'rolling_7d', 'label': '7d', 'remaining_pct': 92.7, 'resets_at': None},
        ]},
    ]}


class StartClockTest(unittest.TestCase):
    def setUp(self):
        self.mod = load(SCRIPT, 'start_clock_mod')
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.history = self.dir / 'fish_history'
        self.history.write_text('cmd\n')
        self.state_path = self.dir / 'state.json'
        self.pace_path = self.dir / 'pace.json'
        self.pace_path.write_text(json.dumps(pace_state()))

    def write_pace(self, state):
        self.pace_path.write_text(json.dumps(state))

    def run_main(self, argv, *, now=None, runner=None, notify=None):
        calls = []

        def fake_run(command, timeout):
            calls.append(list(command))
            if runner is not None:
                return runner(command, timeout)
            return _proc(0, '', '')

        globals_ = self.mod['main'].__globals__
        with unittest.mock.patch.dict(globals_, {
            'run_command': fake_run,
            'notify_user': notify or (lambda *a, **k: None),
        }):
                try:
                    code = self.mod['main'](argv)
                except SystemExit as exit_obj:
                    code = exit_obj.code
        return code, calls

    def base_argv(self, **overrides):
        argv = ['--input', str(self.pace_path), '--history', str(self.history),
                '--state', str(self.state_path)]
        for key, value in overrides.items():
            flag = '--' + key.replace('_', '-')
            if value is True:
                argv.append(flag)
            else:
                argv.extend([flag, str(value)])
        return argv


def _proc(rc, out, err):
    class _Done:
        returncode = rc
        stdout = out
        stderr = err
    return _Done()


class CandidateTest(StartClockTest):
    def test_detects_only_unstarted_session_windows(self):
        cands = self.mod['unstarted_clock_candidates'](pace_state())
        self.assertEqual([c['provider'] for c in cands], ['zai'])

    def test_started_or_used_windows_never_qualify(self):
        cands = self.mod['unstarted_clock_candidates'](
            pace_state(zai_reset='2026-12-23T01:29:29Z'))
        self.assertEqual(cands, [])

        cands = self.mod['unstarted_clock_candidates'](pace_state(zai_left=81.0))
        self.assertEqual(cands, [])

    def test_weekly_and_monthly_windows_never_qualify(self):
        state = {'lanes': [{'provider': 'zai', 'windows': [
            {'id': 'weekly', 'remaining_pct': 100.0, 'resets_at': None}]}]}
        self.assertEqual(self.mod['unstarted_clock_candidates'](state), [])


class ActivityGateTest(StartClockTest):
    def test_recent_history_is_active(self):
        now = os.stat(self.history).st_mtime + 60
        self.assertTrue(self.mod['terminal_active'](self.history, 15, now))

    def test_old_history_is_inactive(self):
        now = os.stat(self.history).st_mtime + 16 * 60
        self.assertFalse(self.mod['terminal_active'](self.history, 15, now))

    def test_zero_window_always_active_and_missing_file_inactive(self):
        now = os.stat(self.history).st_mtime + 999999
        self.assertTrue(self.mod['terminal_active'](self.history, 0, now))
        self.assertFalse(self.mod['terminal_active'](self.dir / 'nope', 15, now))


class PlannerTest(StartClockTest):
    def test_plan_maps_known_providers_to_minimal_commands(self):
        planned, skipped = self.mod['plan_starters'](
            self.mod['unstarted_clock_candidates'](
                pace_state(claude_reset=None, claude_left=100.0)), {'providers': {}}, time.time(), 30)
        self.assertEqual([(p['provider'], p['argv']) for p in planned], [
            ('zai', ['zai-plan-doctor', '--poke']),
            ('claude', ['claude', '-p', 'ok', '--model', 'haiku']),
        ])
        self.assertEqual(skipped, [])

    def test_plan_skips_unmapped_provider(self):
        cands = [{'provider': 'cursor', 'label': '5h'}]
        planned, skipped = self.mod['plan_starters'](cands, {'providers': {}}, time.time(), 30)
        self.assertEqual(planned, [])
        self.assertEqual(skipped, [('cursor', 'no starter command mapped')])

    def test_plan_honours_min_gap(self):
        now = 1_800_000_000
        cands = [{'provider': 'zai', 'label': '5h'}]
        planned, skipped = self.mod['plan_starters'](
            cands, {'providers': {'zai': {'last_attempt_ts': now - 5 * 60}}}, now, 30)
        self.assertEqual(planned, [])
        self.assertIn('zai', skipped[0][0])

        planned, _ = self.mod['plan_starters'](
            cands, {'providers': {'zai': {'last_attempt_ts': now - 31 * 60}}}, now, 30)
        self.assertEqual([p['provider'] for p in planned], ['zai'])


class MainTest(StartClockTest):
    def test_check_sends_nothing(self):
        code, calls = self.run_main(self.base_argv(check=True))
        self.assertEqual(code, 0)
        self.assertEqual(calls, [])

    def test_inactive_terminal_sends_nothing(self):
        os.utime(self.history, (time.time() - 90 * 60,) * 2)
        code, calls = self.run_main(self.base_argv())
        self.assertEqual(code, 0)
        self.assertEqual(calls, [])

    def test_active_run_fires_poke_then_refreshes_and_notifies(self):
        refreshed = pace_state(zai_reset='2026-12-23T01:29:29Z', zai_left=99.0)
        messages = []
        refreshed['toronto'] = 'Tue Dec 22 09:29 EST'

        def runner(command, timeout):
            self.write_pace(refreshed)
            return _proc(0, '', '')

        code, calls = self.run_main(
            self.base_argv(),
            runner=runner,
            notify=lambda title, body: messages.append((title, body)))
        self.assertEqual(code, 0)
        self.assertEqual(calls, [['zai-plan-doctor', '--poke']])
        self.assertEqual(len(messages), 1)
        self.assertIn('8:29pm', messages[0][1])
        self.assertIn('z.ai', messages[0][1].lower())
        state = json.loads(self.state_path.read_text())
        self.assertIn('zai', state['providers'])
        self.assertIsInstance(state['providers']['zai']['last_attempt_ts'], float)

    def test_second_run_within_gap_is_silent(self):
        self.run_main(self.base_argv())
        code, calls = self.run_main(self.base_argv())
        self.assertEqual(code, 0)
        self.assertEqual(calls, [])

    def test_json_report_carries_the_formatted_clock_per_provider(self):
        refreshed = pace_state(zai_reset='2026-12-23T01:29:29Z', zai_left=99.0)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code, calls = self.run_main(
                self.base_argv(json=True),
                runner=lambda command, timeout: (self.write_pace(refreshed), _proc(0, '', ''))[1])
        payload = json.loads(out.getvalue().strip().splitlines()[-1])
        self.assertEqual(code, 0)
        self.assertEqual(payload['clocks'], {'zai': '8:29pm'})

    def test_failed_starter_reports_nonzero_without_notification(self):
        messages = []
        code, calls = self.run_main(
            self.base_argv(),
            runner=lambda command, timeout: _proc(1, '', 'boom'),
            notify=lambda title, body: messages.append((title, body)))
        self.assertEqual(code, 1)
        self.assertEqual(messages, [])
        state = json.loads(self.state_path.read_text())
        self.assertEqual(state['providers']['zai']['last_status'], 'failed')

    def test_json_output_is_one_object(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code, calls = self.run_main(self.base_argv(check=True, json=True))
        payload = json.loads(out.getvalue())
        self.assertEqual(code, 0)
        self.assertEqual(calls, [])
        self.assertEqual(payload['candidates'], ['zai'])


if __name__ == '__main__':
    unittest.main()
