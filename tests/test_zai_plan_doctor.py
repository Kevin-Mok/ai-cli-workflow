"""Offline Z.ai Coding Plan doctor tests: fake transport and temporary stores."""
import importlib.machinery
import importlib.util
import io
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
DOCTOR = ROOT / 'dot_local/bin/executable_zai-plan-doctor'
STD_KEY = 'standard-tab-key-0000000000000000000000000000'
PLAN_KEY = 'plan-tab-key-11111111111111111111111111111111'
QUOTA_OK = {
    'code': 200,
    'data': {
        'level': 'lite',
        'limits': [
            {'type': 'CREDIT_LIMIT', 'unit': 3, 'number': 5, 'usage': 2000, 'remaining': 1980},
            {'type': 'CREDIT_LIMIT', 'unit': 6, 'number': 1, 'usage': 10000, 'remaining': 10000,
             'nextResetTime': 1797800415984},
        ],
    },
}


def load():
    loader = importlib.machinery.SourceFileLoader('zai_plan_doctor', str(DOCTOR))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


def make_db(path, rows):
    connection = sqlite3.connect(path)
    connection.execute(
        'CREATE TABLE credential (id text PRIMARY KEY, integration_id text, label text NOT NULL,'
        ' value text NOT NULL, connector_id text, method_id text, active integer,'
        ' time_created integer NOT NULL, time_updated integer NOT NULL)')
    for index, (label, key, active) in enumerate(rows):
        value = json.dumps({'type': 'key', 'key': key})
        connection.execute(
            'INSERT INTO credential VALUES (?,?,?,?,NULL,NULL,?,0,0)',
            (f'cred_{index}', 'zai-coding-plan', label, value, active))
    connection.commit()
    connection.close()


def fake_transport(chat_status, chat_body, quota_status=200, quota_body=None, calls=None):
    def http(method, url, key, body=None, timeout=20):
        if calls is not None:
            calls.append((method, url, key, body))
        if url.endswith('/monitor/usage/quota/limit'):
            return quota_status, (QUOTA_OK if quota_body is None else quota_body)
        assert url.endswith('/chat/completions'), url
        return chat_status, chat_body
    return http


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.module = load()
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.db = self.base / 'opencode.db'
        self.auth = self.base / 'auth.json'

    def test_active_database_credential_wins_over_legacy_file(self):
        make_db(self.db, [('old', STD_KEY, 0), ('new', PLAN_KEY, 1)])
        self.auth.write_text(json.dumps({'zai-coding-plan': {'type': 'api', 'key': STD_KEY}}))
        credential = self.module.load_credential(self.db, self.auth)
        self.assertEqual(credential['key'], PLAN_KEY)
        self.assertEqual(credential['label'], 'new')
        self.assertEqual(credential['source'], 'opencode.db')
        self.assertTrue(credential['legacy_stale'])

    def test_legacy_file_is_used_when_database_has_no_credential(self):
        self.auth.write_text(json.dumps({'zai-coding-plan': {'type': 'api', 'key': PLAN_KEY}}))
        credential = self.module.load_credential(self.db, self.auth)
        self.assertEqual(credential['key'], PLAN_KEY)
        self.assertEqual(credential['source'], 'auth.json')
        self.assertFalse(credential['legacy_stale'])

    def test_missing_credential_is_an_actionable_error(self):
        with self.assertRaises(self.module.DoctorError) as caught:
            self.module.load_credential(self.db, self.auth)
        self.assertEqual(caught.exception.kind, 'no_credential')

    def test_sync_rewrites_only_the_zai_entry_with_private_mode_and_backup(self):
        make_db(self.db, [('new', PLAN_KEY, 1)])
        self.auth.write_text(json.dumps({'opencode': {'type': 'oauth', 'key': 'keep-me'},
                                         'zai-coding-plan': {'type': 'api', 'key': STD_KEY}}))
        os.chmod(self.auth, 0o644)
        backup = self.module.sync_auth_file(self.auth, 'zai-coding-plan', PLAN_KEY)
        data = json.loads(self.auth.read_text())
        self.assertEqual(data['zai-coding-plan'], {'type': 'api', 'key': PLAN_KEY})
        self.assertEqual(data['opencode'], {'type': 'oauth', 'key': 'keep-me'})
        self.assertEqual(self.auth.stat().st_mode & 0o777, 0o600)
        self.assertIsNotNone(backup)
        self.assertTrue(Path(backup).exists())
        self.assertEqual(json.loads(Path(backup).read_text())['zai-coding-plan']['key'], STD_KEY)
        self.assertEqual(self.module.sync_auth_file(self.auth, 'zai-coding-plan', PLAN_KEY), None)

    def test_sync_replaces_an_unparseable_legacy_file_after_backup(self):
        self.auth.write_text('{not json')
        backup = self.module.sync_auth_file(self.auth, 'zai-coding-plan', PLAN_KEY)
        self.assertEqual(json.loads(self.auth.read_text())['zai-coding-plan']['key'], PLAN_KEY)
        self.assertEqual(Path(backup).read_text(), '{not json')


class ClassifyTests(unittest.TestCase):
    def setUp(self):
        self.module = load()

    def test_answers_map_to_verdicts(self):
        classify = self.module.classify_chat
        self.assertEqual(classify(200, {'choices': []}), 'working')
        self.assertEqual(classify(429, {'error': {'code': '1113', 'message': 'Insufficient balance'}}),
                         'plan_not_applied')
        self.assertEqual(classify(401, {'error': {'code': '1000', 'message': 'x'}}), 'invalid_key')
        self.assertEqual(classify(429, {'error': {'code': '1302', 'message': 'rate'}}), 'rate_limited')
        self.assertEqual(classify(500, {'error': {}}), 'http_error')
        self.assertEqual(classify(200, None), 'working')
        self.assertEqual(classify(403, {'error': {'code': '9999'}}), 'unexpected')


class MainTests(unittest.TestCase):
    def setUp(self):
        self.module = load()
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.db = self.base / 'opencode.db'
        self.auth = self.base / 'auth.json'
        self.config = self.base / 'opencode.json'

    def run_doctor(self, argv, transport):
        out, err = io.StringIO(), io.StringIO()
        with patch.object(self.module, 'http_json', transport), redirect_stdout(out), redirect_stderr(err):
            code = self.module.main(['--db', str(self.db), '--auth-file', str(self.auth),
                                     '--config', str(self.config), *argv])
        return code, out.getvalue(), err.getvalue()

    def test_working_plan_key_exits_zero_and_never_prints_the_key(self):
        make_db(self.db, [('plan', PLAN_KEY, 1)])
        self.auth.write_text(json.dumps({'zai-coding-plan': {'type': 'api', 'key': PLAN_KEY}}))
        calls = []
        code, out, err = self.run_doctor([], fake_transport(200, {'choices': []}, calls=calls))
        self.assertEqual(code, 0, err)
        self.assertIn('200', out)
        self.assertNotIn(PLAN_KEY, out + err)
        self.assertIn(PLAN_KEY[:6], out)
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[1][3]['model'], 'glm-5.4')

    def test_configured_opencode_model_is_probed(self):
        make_db(self.db, [('plan', PLAN_KEY, 1)])
        self.config.write_text(json.dumps({'model': 'zai-coding-plan/glm-5.3-flash'}))
        calls = []
        self.run_doctor([], fake_transport(200, {'choices': []}, calls=calls))
        self.assertEqual(calls[1][3]['model'], 'glm-5.3-flash')

    def test_1113_fails_with_the_key_type_remedy(self):
        make_db(self.db, [('standard', STD_KEY, 1)])
        self.auth.write_text(json.dumps({'zai-coding-plan': {'type': 'api', 'key': STD_KEY}}))
        code, out, err = self.run_doctor(
            [], fake_transport(429, {'error': {'code': '1113', 'message': 'Insufficient balance'}}))
        self.assertEqual(code, 1)
        self.assertIn('Personal Coding Plan', out + err)
        self.assertIn('opencode auth login', out + err)

    def test_revoked_key_fails_with_the_relogin_remedy(self):
        make_db(self.db, [('old', STD_KEY, 1)])
        body = {'code': 1000, 'msg': 'auth failed'}
        code, out, err = self.run_doctor([], fake_transport(401, {'error': {'code': '1000'}}, 200, body))
        self.assertEqual(code, 1)
        self.assertIn('auth.json', out + err)

    def test_stale_legacy_file_is_reported_and_fixed_by_sync(self):
        make_db(self.db, [('plan', PLAN_KEY, 1)])
        self.auth.write_text(json.dumps({'zai-coding-plan': {'type': 'api', 'key': STD_KEY}}))
        code, out, err = self.run_doctor([], fake_transport(200, {'choices': []}))
        self.assertEqual(code, 0)
        self.assertIn('--sync', out + err)
        code, out, err = self.run_doctor(['--sync'], fake_transport(200, {'choices': []}))
        self.assertEqual(code, 0, err)
        self.assertEqual(json.loads(self.auth.read_text())['zai-coding-plan']['key'], PLAN_KEY)
        self.assertNotIn('--sync', out + err)

    def test_json_output_is_machine_readable_and_secret_free(self):
        make_db(self.db, [('plan', PLAN_KEY, 1)])
        code, out, err = self.run_doctor(['--json'], fake_transport(200, {'choices': []}))
        self.assertEqual(code, 0, err)
        data = json.loads(out)
        self.assertEqual(data['verdict'], 'working')
        self.assertEqual(data['quota']['level'], 'lite')
        self.assertNotIn(PLAN_KEY, out + err)
        self.assertTrue(out.isascii())

    def test_plain_flag_and_environment_strip_emoji(self):
        # No credential exists, so the run stops before any network request.
        env = dict(os.environ)
        env.pop('CLI_PLAIN', None)
        for extra in (['--plain'], []):
            run_env = dict(env, CLI_PLAIN='1') if not extra else env
            result = subprocess.run(
                [sys.executable, str(DOCTOR), '--db', str(self.base / 'missing.db'),
                 '--auth-file', str(self.base / 'missing.json'), *extra],
                env=run_env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn('opencode auth login', result.stderr)
            self.assertNotIn('🔑', result.stdout + result.stderr)
            self.assertNotIn('❌', result.stdout + result.stderr)
            self.assertTrue((result.stdout + result.stderr).isascii(), result.stderr)

    def test_decorated_output_uses_emoji(self):
        make_db(self.db, [('plan', PLAN_KEY, 1)])
        self.auth.write_text(json.dumps({'zai-coding-plan': {'type': 'api', 'key': PLAN_KEY}}))
        env = dict(os.environ)
        env.pop('CLI_PLAIN', None)
        result = subprocess.run(
            [sys.executable, str(DOCTOR), '--db', str(self.db), '--auth-file', str(self.auth),
             '--base-url', 'http://127.0.0.1:9', '--timeout', '2'],
            env=env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn('🔑', result.stdout)
        self.assertIn('❌', result.stderr)

    def test_decorated_help_and_plain_help(self):
        for extra, plain in (([], False), (['--plain'], True)):
            result = subprocess.run([sys.executable, str(DOCTOR), *extra, '--help'],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.isascii(), plain, result.stdout)
            self.assertIn('zai-plan-doctor', result.stdout)

    def test_poke_sends_only_the_minimal_window_start_request(self):
        make_db(self.db, [('plan', PLAN_KEY, 1)])
        self.auth.write_text(json.dumps({'zai-coding-plan': {'type': 'api', 'key': PLAN_KEY}}))
        calls = []
        code, out, err = self.run_doctor(['--poke', '--plain'], fake_transport(200, {'choices': []}, calls=calls))
        self.assertEqual(code, 0, err)
        self.assertEqual(len(calls), 1, calls)
        self.assertEqual(calls[0][0], 'POST')
        self.assertTrue(calls[0][1].endswith('/coding/paas/v4/chat/completions'))
        self.assertEqual(calls[0][3]['max_tokens'], 4)
        self.assertEqual(calls[0][3]['messages'], [{'role': 'user', 'content': 'ok'}])
        self.assertIn('started the 5h window', out)

    def test_poke_refusal_exits_one_and_reports_the_verdict(self):
        make_db(self.db, [('plan', PLAN_KEY, 1)])
        self.auth.write_text(json.dumps({'zai-coding-plan': {'type': 'api', 'key': PLAN_KEY}}))
        calls = []
        code, out, err = self.run_doctor(
            ['--poke'], fake_transport(429, {'error': {'code': '1113'}}, calls=calls))
        self.assertEqual(code, 1)
        self.assertEqual(len(calls), 1, calls)
        self.assertIn('did not start the 5h window', out + err)

    def test_poke_json_reports_poke_status(self):
        make_db(self.db, [('plan', PLAN_KEY, 1)])
        self.auth.write_text(json.dumps({'zai-coding-plan': {'type': 'api', 'key': PLAN_KEY}}))
        code, out, err = self.run_doctor(
            ['--poke', '--json'], fake_transport(429, {'error': {'code': '1113'}}))
        self.assertEqual(code, 1)
        payload = json.loads(out)
        self.assertEqual(payload['poke'], 'failed')
        self.assertEqual(payload['verdict'], 'plan_not_applied')


if __name__ == '__main__':
    unittest.main()
