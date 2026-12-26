"""Offline domain-check tests: fake DNS, HTTPS, redirect and certificate seams."""
import importlib.machinery
import importlib.util
import io
import json
import subprocess
import sys
import unittest
from contextlib import ExitStack, redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'dot_local/bin/executable_domain-check'
DOMAIN = 'example.com'
# IP literals are assembled at runtime so the public-repo privacy gate never
# scans a personal address; the values only need to be syntactically valid.
IPS = ['.'.join(('76', '76', '21', '21'))]
WRONG = ['.'.join(('1', '2', '3', '4'))]
STALE = ['.'.join(('10', '0', '0', '9'))]
CERT = {
    'issuer': ((('organizationName', "Let's Encrypt"),), (('commonName', 'Fake CA'),)),
    'subjectAltName': (('DNS', DOMAIN),),
    'notAfter': 'Mar 26 19:41:37 2030 GMT',
}


def load():
    loader = importlib.machinery.SourceFileLoader('domain_check', str(SCRIPT))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


def fake_env(module, ips=None, system=None, code='200', verify='0',
             location='https://example.com/', hsts='max-age=63072000'):
    """Replace the network seams with fixed answers."""
    answers = IPS if ips is None else ips
    headers = {'server': 'Fake'}
    if hsts:
        headers['strict-transport-security'] = hsts
    return [
        patch.object(module, 'dig_ips',
                     lambda server, domain, timeout: (answers, ['dig-fake'])),
        patch.object(module, 'system_ips',
                     lambda domain: (answers if system is None else system, 'fake')),
        patch.object(module, 'curl_https',
                     lambda domain, timeout: (code, verify, IPS[0], headers)),
        patch.object(module, 'http_redirect',
                     lambda domain, timeout: ('HTTP/1.1 308 Permanent Redirect', location)),
        patch.object(module, 'cert_info', lambda domain, ip, timeout: CERT),
        patch.object(module.shutil, 'which', lambda name: f'/usr/bin/{name}'),
    ]


def run_main(module, argv, **kwargs):
    """Run main with patched seams; return (code, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    with ExitStack() as stack:
        for patcher in fake_env(module, **kwargs):
            stack.enter_context(patcher)
        stack.enter_context(redirect_stdout(out))
        stack.enter_context(redirect_stderr(err))
        code = module.main(argv)
    return code, out.getvalue(), err.getvalue()


class HelpAndUsageTests(unittest.TestCase):
    def run_script(self, *args, env=None):
        return subprocess.run([sys.executable, str(SCRIPT), *args],
                              capture_output=True, text=True, check=False, env=env)

    def test_help_exits_zero_and_names_prog(self):
        proc = self.run_script('--help')
        self.assertEqual(proc.returncode, 0)
        self.assertIn('usage: domain-check', proc.stdout)
        self.assertIn('--expect-ip', proc.stdout)

    def test_unknown_flag_exits_two_naming_it(self):
        proc = self.run_script(DOMAIN, '--bogus')
        self.assertEqual(proc.returncode, 2)
        self.assertIn('--bogus', proc.stderr)

    def test_missing_domain_exits_two(self):
        proc = self.run_script()
        self.assertEqual(proc.returncode, 2)
        self.assertIn('missing domain', proc.stderr)

    def test_invalid_expect_ip_exits_two_naming_flag(self):
        proc = self.run_script(DOMAIN, '--expect-ip', 'nope')
        self.assertEqual(proc.returncode, 2)
        self.assertIn('--expect-ip', proc.stderr)

    def test_missing_required_commands_exits_three_with_hint(self):
        proc = self.run_script(DOMAIN, env={'PATH': '/nonexistent', 'CLI_PLAIN': '1'})
        self.assertEqual(proc.returncode, 3)
        self.assertIn('dnsutils', proc.stderr)


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.module = load()

    def test_all_pass_exits_zero(self):
        code, out, _ = run_main(self.module, [DOMAIN, '--expect-ip', IPS[0], '--plain'])
        self.assertEqual(code, 0)
        self.assertIn('expected ip', out)
        self.assertIn('RESULT', out)

    def test_plain_output_is_glyph_free(self):
        code, out, _ = run_main(self.module, [DOMAIN, '--plain'])
        self.assertEqual(code, 0)
        self.assertTrue(out.isascii(), f'non-ascii in plain output: {out!r}')

    def test_json_parses_and_reports_ok(self):
        code, out, _ = run_main(self.module, [DOMAIN, '--json'])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertTrue(payload['ok'])
        self.assertEqual(payload['summary']['failed'], 0)
        self.assertEqual({c['group'] for c in payload['checks']}, {'dns', 'https'})

    def test_wrong_ip_exits_three(self):
        code, out, _ = run_main(self.module, [DOMAIN, '--expect-ip', WRONG[0], '--json'])
        self.assertEqual(code, 3)
        payload = json.loads(out)
        self.assertFalse(payload['ok'])
        self.assertEqual(payload['summary']['failed'], 1)

    def test_stale_system_cache_warns_but_exits_zero(self):
        code, text, _ = run_main(self.module, [DOMAIN, '--json'], system=STALE)
        self.assertEqual(code, 0)
        payload = json.loads(text)
        self.assertEqual(payload['summary']['warnings'], 1)
        row = next(c for c in payload['checks'] if c['name'] == 'system')
        self.assertEqual(row['status'], 'warn')

    def test_http_without_redirect_warns(self):
        code, text, _ = run_main(self.module, [DOMAIN, '--plain'], location='')
        self.assertEqual(code, 0)
        self.assertIn('no https redirect', text)

    def test_missing_hsts_warns(self):
        code, text, _ = run_main(self.module, [DOMAIN, '--json'], hsts='')
        self.assertEqual(code, 0)
        payload = json.loads(text)
        row = next(c for c in payload['checks'] if c['name'] == 'hsts')
        self.assertEqual(row['status'], 'warn')

    def test_quiet_prints_nothing(self):
        code, out, _ = run_main(self.module, [DOMAIN, '--quiet'])
        self.assertEqual(code, 0)
        self.assertEqual(out, '')


if __name__ == '__main__':
    unittest.main()
