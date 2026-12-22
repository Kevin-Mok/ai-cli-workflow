"""ai-pace daily warm-up canary regressions.

Covers the synthetic unstarted 5h state, the forced terminal activity, the
command handed to the real starter script, the Discord post, and every exit
path of `ai-pace-clock-daily`.
"""
import contextlib
import http.server
import io
import json
import os
import runpy
import tempfile
import threading
import time
import unittest
import unittest.mock
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / 'dot_local/bin/executable_ai-pace-clock-daily'
CHANNEL = '1583188691088838729'


def load(path, name):
    return runpy.run_path(str(path), run_name=name)


class _Done:
    def __init__(self, rc, out='', err=''):
        self.returncode = rc
        self.stdout = out
        self.stderr = err


class FakeStarter:
    """Records the starter command, then answers with a canned report."""

    def __init__(self, report, returncode=0, stderr=''):
        self.report = report
        self.returncode = returncode
        self.stderr = stderr
        self.calls = []
        self.fixture = None
        self.history_age = None

    def __call__(self, command, timeout):
        self.calls.append(list(command))
        fixture = Path(command[command.index('--input') + 1])
        self.fixture = json.loads(fixture.read_text())
        history = Path(command[command.index('--history') + 1])
        self.history_age = time.time() - os.stat(history).st_mtime
        return _Done(self.returncode, json.dumps(self.report), self.stderr)


class DailyCanaryTest(unittest.TestCase):
    def setUp(self):
        self.mod = load(SCRIPT, 'clock_daily_mod')
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.result_path = self.dir / 'result.json'
        self.posts = []
        env = unittest.mock.patch.dict(os.environ, {'DISCORD_BOT_TOKEN': 'test-token'})
        env.start()
        self.addCleanup(env.stop)

    def run_main(self, argv, *, starter=None, token='test-token', post=None):
        self.posts = []
        globals_ = self.mod['main'].__globals__
        patched = {
            'run_command': starter or FakeStarter({'fired': ['zai', 'claude']}),
            'post_discord': post or (lambda channel, tok, text, api_base=None:
                                     self.posts.append((channel, tok, text))),
            'read_token': lambda: token,
        }
        out = io.StringIO()
        with unittest.mock.patch.dict(globals_, patched), contextlib.redirect_stdout(out), \
                contextlib.redirect_stderr(io.StringIO()):
            try:
                code = self.mod['main'](argv)
            except SystemExit as exit_obj:
                code = exit_obj.code
        self.output = out.getvalue()
        return code

    def base_argv(self, **flags):
        argv = ['--result', str(self.result_path), '--start-clock', '/fake/ai-pace-start-clock',
                '--channel', CHANNEL]
        for key, value in flags.items():
            if value is True:
                argv.append('--' + key.replace('_', '-'))
            else:
                argv.extend(['--' + key.replace('_', '-'), str(value)])
        return argv

    def report(self):
        return json.loads(self.result_path.read_text())


class StateTest(DailyCanaryTest):
    def test_fixture_is_two_unstarted_100_percent_5h_windows(self):
        state = self.mod['unstarted_pace_state']()
        providers = [lane['provider'] for lane in state['lanes']]
        self.assertEqual(providers, ['zai', 'claude'])
        for lane in state['lanes']:
            window = lane['windows'][0]
            self.assertEqual(window['id'], 'five_hour')
            self.assertIsNone(window['resets_at'])
            self.assertEqual(window['remaining_pct'], 100.0)

    def test_starter_command_forces_activity_and_a_real_refresh(self):
        starter = FakeStarter({'fired': ['zai', 'claude'], 'clocks': {'zai': '8:29pm', 'claude': '9:05pm'}})
        code = self.run_main(self.base_argv(), starter=starter)
        self.assertEqual(code, 0)
        command = starter.calls[0]
        self.assertIn('--input', command)
        self.assertIn('--history', command)
        self.assertIn('--state', command)
        self.assertIn('--refresh-from-quota', command)
        self.assertIn('--no-notify', command)
        self.assertIn('--json', command)
        self.assertLess(starter.history_age, 60, 'the canary must look like fresh terminal activity')
        self.assertEqual([lane['provider'] for lane in starter.fixture['lanes']], ['zai', 'claude'])
        for lane in starter.fixture['lanes']:
            self.assertIsNone(lane['windows'][0]['resets_at'])


class MessageTest(DailyCanaryTest):
    def test_success_names_both_providers_and_their_new_clocks(self):
        starter = FakeStarter({'fired': ['zai', 'claude'],
                               'clocks': {'zai': '8:29pm', 'claude': '9:05pm'}})
        code = self.run_main(self.base_argv(), starter=starter)
        self.assertEqual(code, 0)
        self.assertEqual(len(self.posts), 1)
        text = self.posts[0][2]
        self.assertIn('5h warm-up check', text)
        self.assertIn('z.ai warmed up · 5h resets 8:29pm', text)
        self.assertIn('claude warmed up · 5h resets 9:05pm', text)
        self.assertEqual(self.posts[0][0], CHANNEL)
        self.assertEqual(self.report()['status'], 'ok')
        self.assertTrue(self.report()['posted'])

    def test_unknown_clock_still_reports_the_start(self):
        starter = FakeStarter({'fired': ['zai', 'claude'], 'clocks': {'zai': None, 'claude': None}})
        code = self.run_main(self.base_argv(), starter=starter)
        self.assertEqual(code, 0)
        self.assertIn('warmed up · reset time not visible yet', self.posts[0][2])

    def test_failed_starter_is_posted_and_exits_nonzero(self):
        starter = FakeStarter({'fired': ['zai'], 'failed': ['claude: timed out after 240s']}, returncode=1)
        code = self.run_main(self.base_argv(), starter=starter)
        self.assertEqual(code, 1)
        self.assertIn('❌ claude: timed out after 240s', self.posts[0][2])
        self.assertEqual(self.report()['status'], 'failed')

    def test_missing_provider_outcome_fails_the_check(self):
        starter = FakeStarter({'fired': ['zai'], 'clocks': {'zai': '8:29pm'}})
        code = self.run_main(self.base_argv(), starter=starter)
        self.assertEqual(code, 1)
        self.assertIn('❌ claude: starter reported no clock', self.posts[0][2])

    def test_unparseable_output_is_a_failure_with_a_detail(self):
        def boom(command, timeout):
            return _Done(3, 'not json', 'boom: no such command')

        code = self.run_main(self.base_argv(), starter=boom)
        self.assertEqual(code, 1)
        self.assertIn('boom: no such command', self.posts[0][2])


class ModeTest(DailyCanaryTest):
    def test_check_mode_passes_check_and_posts_nothing(self):
        starter = FakeStarter({'candidates': ['zai', 'claude']})
        code = self.run_main(self.base_argv(check=True), starter=starter)
        self.assertEqual(code, 0)
        self.assertIn('--check', starter.calls[0])
        self.assertEqual(self.posts, [])
        self.assertIn('would start', self.output)
        self.assertEqual(self.report()['status'], 'ok')
        self.assertFalse(self.report()['posted'])

    def test_check_mode_with_no_candidate_fails(self):
        starter = FakeStarter({'candidates': []})
        code = self.run_main(self.base_argv(check=True), starter=starter)
        self.assertEqual(code, 1)
        self.assertEqual(self.posts, [])

    def test_dry_run_starts_but_skips_the_post(self):
        starter = FakeStarter({'fired': ['zai', 'claude']})
        code = self.run_main(self.base_argv(dry_run=True), starter=starter)
        self.assertEqual(code, 0)
        self.assertEqual(self.posts, [])
        self.assertIn('dry run', self.output.lower())
        self.assertFalse(self.report()['posted'])

    def test_missing_token_is_a_usage_error_without_a_post(self):
        code = self.run_main(self.base_argv(), starter=FakeStarter({'fired': ['zai', 'claude']}), token='')
        self.assertEqual(code, 2)
        self.assertEqual(self.posts, [])

    def test_sample_posts_an_example_and_runs_no_starter(self):
        def forbidden(command, timeout):
            raise AssertionError('sample mode must not run a starter')

        code = self.run_main(self.base_argv(sample=True), starter=forbidden)
        self.assertEqual(code, 0)
        self.assertEqual(len(self.posts), 1)
        text = self.posts[0][2]
        self.assertIn('5h warm-up check (example)', text)
        self.assertIn('✅ z.ai warmed up · 5h resets 8:29pm', text)
        self.assertIn('✅ claude warmed up · 5h resets 9:05pm', text)
        self.assertEqual(self.report()['status'], 'sample')
        self.assertTrue(self.report()['posted'])

    def test_sample_with_dry_run_posts_nothing(self):
        code = self.run_main(self.base_argv(sample=True, dry_run=True))
        self.assertEqual(code, 0)
        self.assertEqual(self.posts, [])

    def test_json_flag_prints_one_object(self):
        code = self.run_main(self.base_argv(json=True), starter=FakeStarter({'fired': ['zai', 'claude']}))
        self.assertEqual(code, 0)
        payload = json.loads(self.output.strip().splitlines()[-1])
        self.assertEqual(payload['fired'], ['zai', 'claude'])
        self.assertEqual(payload['channel'], CHANNEL)
        self.assertTrue(payload['posted'])


class DiscordTest(DailyCanaryTest):
    def setUp(self):
        super().setUp()
        self.requests = []
        requests = self.requests

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_POST(self):
                body = self.rfile.read(int(self.headers.get('Content-Length') or 0))
                requests.append({
                    'path': self.path,
                    'auth': self.headers.get('Authorization'),
                    'body': json.loads(body or b'{}'),
                })
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(b'{"id": "123"}')

            def log_message(self, *args):
                pass

        self.server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f'http://127.0.0.1:{self.server.server_address[1]}'
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def test_post_reaches_the_channel_with_safe_mentions(self):
        self.mod['post_discord'](CHANNEL, 'tok-123', '⏱️ hello', api_base=self.base)
        self.assertEqual(len(self.requests), 1)
        request = self.requests[0]
        self.assertEqual(request['path'], f'/channels/{CHANNEL}/messages')
        self.assertEqual(request['auth'], 'Bot tok-123')
        self.assertEqual(request['body']['content'], '⏱️ hello')
        self.assertEqual(request['body']['allowed_mentions'], {'parse': []})

    def test_http_error_becomes_runtime_error(self):
        requests = self.requests

        class Failing(http.server.BaseHTTPRequestHandler):
            def do_POST(self):
                requests.append(self.path)
                self.send_response(403)
                self.end_headers()

            def log_message(self, *args):
                pass

        server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Failing)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        with self.assertRaises(RuntimeError) as caught:
            self.mod['post_discord'](CHANNEL, 'tok', 'x',
                                     api_base=f'http://127.0.0.1:{server.server_address[1]}')
        self.assertIn('HTTP 403', str(caught.exception))


if __name__ == '__main__':
    unittest.main()
