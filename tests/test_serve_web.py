"""serve-web starts any local web project on a free port with one command.

The wrapper lives in dot_local/bin/executable_serve-web and is installed as
`serve-web`. These tests drive the real command in temporary projects: no
mocked inputs, no network beyond loopback.
"""

import json
import shutil
import socket
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'dot_local/bin/executable_serve-web'

NODE = shutil.which('node')


def occupied_port():
    """Return a bound port and the socket that keeps it busy."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(('127.0.0.1', 0))
    sock.listen(1)
    return sock.getsockname()[1], sock


@unittest.skipUnless(NODE, 'node is required for serve-web tests')
class ServeWebTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='serve-web-'))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def run_cli(self, *args, cwd=None):
        return subprocess.run(
            [NODE, str(SCRIPT), *args],
            cwd=str(cwd or self.tmp),
            capture_output=True,
            text=True,
            timeout=60,
        )

    def write_project(self, scripts=None, dependencies=None, indent='  '):
        package = {'name': 'scratch'}
        if scripts is not None:
            package['scripts'] = scripts
        if dependencies is not None:
            package['devDependencies'] = dependencies
        (self.tmp / 'package.json').write_text(json.dumps(package, indent=indent) + '\n')
        return json.loads((self.tmp / 'package.json').read_text())

    def test_help_exits_zero_and_documents_modes(self):
        result = self.run_cli('--help')

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('serve-web', result.stdout)
        self.assertIn('auto', result.stdout)
        self.assertIn('--init', result.stdout)

    def test_unknown_argument_exits_two(self):
        result = self.run_cli('--nope')

        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn('Unknown argument', result.stderr)

    def test_help_documents_tailscale_flags(self):
        result = self.run_cli('--help')

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('--tailscale', result.stdout)
        self.assertIn('--no-tailscale', result.stdout)
        self.assertIn('--tailscale-serve', result.stdout)

    def test_unknown_mode_exits_two(self):
        result = self.run_cli('serve')

        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn('Unknown mode', result.stderr)

    def test_static_mode_without_build_exits_three(self):
        result = self.run_cli('static', '--dry-run')

        self.assertEqual(result.returncode, 3, result.stderr)
        self.assertIn('No static build', result.stderr)

    def test_strict_port_fails_on_occupied_port(self):
        (self.tmp / 'out').mkdir()
        (self.tmp / 'out' / 'index.html').write_text('<h1>ok</h1>')
        port, sock = occupied_port()
        self.addCleanup(sock.close)

        result = self.run_cli('static', '--strict-port', '--port', str(port), '--dry-run')

        self.assertEqual(result.returncode, 3, result.stderr)
        self.assertIn(f'Port {port}', result.stderr)

    def test_scan_reports_the_next_free_port(self):
        port, sock = occupied_port()
        self.addCleanup(sock.close)
        (self.tmp / 'out').mkdir()
        (self.tmp / 'out' / 'index.html').write_text('<h1>ok</h1>')

        result = self.run_cli('static', '--port', str(port), '--dry-run', '--json')

        self.assertEqual(result.returncode, 0, result.stderr)
        plan = json.loads(result.stdout)
        self.assertEqual(plan['mode'], 'static')
        self.assertEqual(plan['staticDir'], 'out')
        self.assertNotEqual(plan['port'], port)
        self.assertEqual(plan['host'], '0.0.0.0')
        self.assertEqual(plan['url'], f"http://127.0.0.1:{plan['port']}")
        self.assertIn('tailnetUrl', plan)

    def test_tailscale_is_on_by_default(self):
        (self.tmp / 'out').mkdir()
        (self.tmp / 'out' / 'index.html').write_text('<h1>ok</h1>')

        result = self.run_cli('static', '--dry-run', '--json')

        self.assertEqual(result.returncode, 0, result.stderr)
        plan = json.loads(result.stdout)
        self.assertEqual(plan['host'], '0.0.0.0')
        if plan['tailnetUrl']:
            self.assertRegex(plan['tailnetUrl'], rf'http://\S+:{plan["port"]}')

    def test_no_tailscale_skips_the_phone_line(self):
        (self.tmp / 'out').mkdir()
        (self.tmp / 'out' / 'index.html').write_text('<h1>ok</h1>')

        result = self.run_cli('static', '--no-tailscale', '--dry-run', '--json')

        self.assertEqual(result.returncode, 0, result.stderr)
        plan = json.loads(result.stdout)
        self.assertEqual(plan['host'], '0.0.0.0')
        self.assertIsNone(plan['tailnetUrl'])

    def test_loopback_host_turns_tailscale_off(self):
        (self.tmp / 'out').mkdir()
        (self.tmp / 'out' / 'index.html').write_text('<h1>ok</h1>')

        result = self.run_cli('static', '--host', '127.0.0.1', '--dry-run', '--json')

        self.assertEqual(result.returncode, 0, result.stderr)
        plan = json.loads(result.stdout)
        self.assertEqual(plan['host'], '127.0.0.1')
        self.assertEqual(plan['url'], f"http://127.0.0.1:{plan['port']}")
        self.assertIsNone(plan['tailnetUrl'])

    def test_tailscale_serve_with_init_exits_two(self):
        self.write_project()

        result = self.run_cli('--init', '--tailscale-serve')

        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn('does not serve', result.stderr)

    def test_dev_plan_uses_the_chosen_port(self):
        port, sock = occupied_port()
        self.addCleanup(sock.close)
        self.write_project({'dev': 'next dev'}, {'next': '15.0.0'})
        (self.tmp / 'pnpm-lock.yaml').touch()

        result = self.run_cli('dev', '--port', str(port), '--dry-run', '--json')

        self.assertEqual(result.returncode, 0, result.stderr)
        plan = json.loads(result.stdout)
        self.assertEqual(plan['mode'], 'dev')
        self.assertNotEqual(plan['port'], port)
        self.assertIn(f'-- -p {plan["port"]}', plan['command'])

    def test_init_dry_run_writes_nothing(self):
        self.write_project({'dev': 'vite'}, {'vite': '^5.0.0'})

        result = self.run_cli('--init', '--dry-run')

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('Dry run', result.stdout)
        self.assertFalse((self.tmp / 'scripts').exists())
        self.assertNotIn('scripts/serve.mjs', (self.tmp / 'package.json').read_text())

    def test_init_installs_wrapper_and_wires_scripts(self):
        self.write_project(indent='    ')

        result = self.run_cli('--init', '--json')

        self.assertEqual(result.returncode, 0, result.stderr)
        changes = json.loads(result.stdout)['changes']
        self.assertIn('install scripts/serve.mjs', changes)
        wrapper = self.tmp / 'scripts' / 'serve.mjs'
        self.assertTrue(wrapper.is_file())
        self.assertTrue(wrapper.stat().st_mode & 0o111)
        package = json.loads((self.tmp / 'package.json').read_text())
        self.assertEqual(package['scripts']['dev'], 'node scripts/serve.mjs dev')
        self.assertEqual(package['scripts']['start'], 'node scripts/serve.mjs static')
        self.assertIn('\n    "name"', (self.tmp / 'package.json').read_text())

    def test_second_init_reports_no_changes(self):
        self.write_project()
        self.assertEqual(self.run_cli('--init').returncode, 0)
        before = (self.tmp / 'package.json').read_bytes()

        result = self.run_cli('--init', '--json')

        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report['changes'], ['scripts/serve.mjs already installed'])
        self.assertEqual((self.tmp / 'package.json').read_bytes(), before)

    def test_init_without_package_json_installs_wrapper_only(self):
        (self.tmp / 'index.html').write_text('<h1>plain</h1>')

        result = self.run_cli('--init', '--json')

        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report['changes'], ['install scripts/serve.mjs'])
        self.assertTrue(any('no package.json' in note for note in report['notes']))

    def test_init_refuses_to_overwrite_a_different_wrapper(self):
        (self.tmp / 'scripts').mkdir()
        (self.tmp / 'scripts' / 'serve.mjs').write_text('// custom\n')
        self.write_project()

        result = self.run_cli('--init')

        self.assertEqual(result.returncode, 3, result.stderr)
        self.assertIn('differs', result.stderr)
        self.assertEqual((self.tmp / 'scripts' / 'serve.mjs').read_text(), '// custom\n')

    def test_free_port_helpers_import_without_running_the_cli(self):
        probe = (
            "const mod = await import(process.argv[1]);"
            "const free = await mod.isPortFree({port: Number(process.argv[2])});"
            "console.log(JSON.stringify({free, exported: typeof mod.findFreePort}));"
        )
        port, sock = occupied_port()
        self.addCleanup(sock.close)

        result = subprocess.run(
            [NODE, '--input-type=module', '-e', probe, SCRIPT.as_uri(), str(port)],
            capture_output=True,
            text=True,
            timeout=60,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertFalse(payload['free'])
        self.assertEqual(payload['exported'], 'function')

    def test_live_static_serve_walks_past_a_busy_port_and_releases_it(self):
        import time
        import urllib.request

        (self.tmp / 'out').mkdir()
        (self.tmp / 'out' / 'index.html').write_text('<h1>walked</h1>')
        port, sock = occupied_port()
        self.addCleanup(sock.close)
        proc = subprocess.Popen(
            [NODE, str(SCRIPT), 'static', '--port', str(port), '--plain'],
            cwd=str(self.tmp),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        self.addCleanup(lambda: proc.poll() is None and proc.kill())
        served_port = None
        try:
            for offset in range(1, 6):
                if served_port:
                    break
                for _ in range(25):
                    if proc.poll() is not None:
                        break
                    try:
                        with urllib.request.urlopen(
                            f'http://127.0.0.1:{port + offset}/', timeout=1
                        ) as response:
                            self.assertEqual(response.status, 200)
                            self.assertIn(b'walked', response.read())
                            served_port = port + offset
                            break
                    except OSError:
                        time.sleep(0.2)
        finally:
            proc.terminate()
            proc.communicate(timeout=10)

        self.assertIsNotNone(served_port, 'serve-web never answered on a nearby port')
        probe = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            probe.bind(('127.0.0.1', served_port))
            self.assertTrue(True)
        except OSError as error:  # pragma: no cover - release failure message
            self.fail(f'port {served_port} was not released: {error}')
        finally:
            probe.close()


if __name__ == '__main__':
    unittest.main()
