"""Safe tests: fake CLI/process state and fake user-manager installation."""
import importlib.machinery
import importlib.util
import os
import io
from contextlib import redirect_stdout
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch, Mock

ROOT = Path(__file__).resolve().parents[1]
UPDATE = ROOT / 'scripts/executable_update-lavish'
SETUP = ROOT / 'scripts/executable_setup-lavish-update-timer'


def load(path):
    loader = importlib.machinery.SourceFileLoader('lavish_weekly', str(path))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


class WeeklyUpdate(unittest.TestCase):
    def test_busy_process_detection_handles_fnm_symlinks_and_server(self):
        self.assertTrue(UPDATE.exists(), 'Weekly updater is missing')
        m = load(UPDATE)
        with tempfile.TemporaryDirectory() as directory:
            proc = Path(directory)
            p = proc / '123456'; p.mkdir()
            (p / 'cmdline').write_bytes(b'node\0/home/test/node_modules/lavish-axi/dist/cli.mjs\0server\0--port\09999\0')
            self.assertTrue(m.lavish_running(proc))
            (p / 'cmdline').write_bytes(b'node\0/home/test/bin/lavish-axi\0poll\0page.html\0')
            self.assertTrue(m.lavish_running(proc))
            (p / 'cmdline').write_bytes(b'node\0other-app.js\0')
            self.assertFalse(m.lavish_running(proc))

    def test_busy_check_never_launches_update(self):
        self.assertTrue(UPDATE.exists(), 'Weekly updater is missing')
        m = load(UPDATE)
        with patch.object(m, 'lavish_running', return_value=True), patch.object(m.shutil, 'which', return_value='/node/bin/lavish-axi'), patch.object(m.subprocess, 'Popen') as launch:
            self.assertEqual(m.main(['--plain']), 0)
            launch.assert_not_called()

    def test_idle_runs_only_lavish_update_with_its_node_path(self):
        self.assertTrue(UPDATE.exists(), 'Weekly updater is missing')
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / 'lavish-axi'
            receipt = Path(directory) / 'receipt'
            binary.write_text('#!/usr/bin/env python3\nimport os,sys\nfrom pathlib import Path\nPath(os.environ["RECEIPT"]).write_text(" ".join(sys.argv[1:])+"\\n"+os.environ["PATH"].split(os.pathsep)[0])\n')
            binary.chmod(0o755)
            m = load(UPDATE)
            with patch.object(m, 'lavish_running', return_value=False), patch.object(m.shutil, 'which', return_value=str(binary)), patch.dict(os.environ, RECEIPT=str(receipt)):
                self.assertEqual(m.main(['--plain']), 0)
            self.assertEqual(receipt.read_text(), 'update\n'+directory)

    def test_check_mode_and_failure_do_not_report_success(self):
        self.assertTrue(UPDATE.exists(), 'Weekly updater is missing')
        m = load(UPDATE)
        with patch.object(m, 'lavish_running', return_value=False), patch.object(m.shutil, 'which', return_value='/node/bin/lavish-axi'), patch.object(m.subprocess, 'Popen') as launch:
            self.assertEqual(m.main(['--check', '--plain']), 0)
            launch.assert_not_called()
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / 'lavish-axi'; binary.write_text('#!/bin/sh\nexit 7\n'); binary.chmod(0o755)
            with patch.object(m, 'lavish_running', return_value=False), patch.object(m.shutil, 'which', return_value=str(binary)):
                self.assertEqual(m.main(['--plain']), 1)

    def test_setup_installs_only_owned_units_and_captures_node_directory(self):
        self.assertTrue(SETUP.exists(), 'Timer setup helper is missing')
        m = load(SETUP)
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            source = home / 'linux-config'
            source_units = source / 'dot_config/systemd/user'
            source_units.mkdir(parents=True)
            for name in ('lavish-update.service', 'lavish-update.timer'):
                (source_units / name).write_bytes((ROOT / 'dot_config/systemd/user' / name).read_bytes())
            with patch.object(m, 'ROOT', source), patch.object(m.Path, 'home', return_value=home), patch.object(m.shutil, 'which', return_value='/node/version/bin/lavish-axi'), patch.object(m, 'verify_sources'), patch.object(m, 'systemctl') as ctl:
                self.assertEqual(m.main(['--enable', '--plain']), 0)
                units = home / '.config/systemd/user'
                self.assertIn('Sun', (units / 'lavish-update.timer').read_text())
                self.assertIn('/node/version/bin', (units / 'lavish-update.service.d/10-node-path.conf').read_text())
                self.assertEqual(ctl.call_args_list[-1].args[0], ['enable', '--now', 'lavish-update.timer'])
                (units / 'lavish-update.timer').write_text('unrelated custom file')
                self.assertEqual(m.main(['--enable', '--plain']), 1)
                self.assertEqual((units / 'lavish-update.timer').read_text(), 'unrelated custom file')


    def test_timeout_stops_only_its_owned_update_and_returns_failure(self):
        m = load(UPDATE)
        child = Mock(pid=123456)
        child.wait.side_effect = [subprocess.TimeoutExpired('update', 5), 0, 0]
        child.poll.return_value = None
        with patch.object(m, 'lavish_running', return_value=False), patch.object(m.shutil, 'which', return_value='/node/bin/lavish-axi'), patch.object(m.subprocess, 'Popen', return_value=child), patch.object(m.time, 'monotonic', side_effect=[0, 601]), patch.object(m.os, 'killpg') as stop:
            self.assertEqual(m.main(['--plain']), 1)
            self.assertEqual([call.args for call in stop.call_args_list],
                             [(123456, m.signal.SIGTERM), (123456, m.signal.SIGKILL)])

    def test_unknown_activity_fails_closed_and_slow_update_shows_progress(self):
        m = load(UPDATE)
        with patch.object(m, 'lavish_running', side_effect=PermissionError('Cannot inspect processes')), patch.object(m.shutil, 'which', return_value='/node/bin/lavish-axi'), patch.object(m.subprocess, 'Popen') as launch:
            self.assertEqual(m.main(['--plain']), 1)
            launch.assert_not_called()
        child = Mock()
        child.wait.side_effect = [subprocess.TimeoutExpired('update', 5), 0]
        child.poll.return_value = 0
        out = io.StringIO()
        with patch.object(m, 'lavish_running', return_value=False), patch.object(m.shutil, 'which', return_value='/node/bin/lavish-axi'), patch.object(m.subprocess, 'Popen', return_value=child), patch.object(m.time, 'monotonic', side_effect=[0, 5]), redirect_stdout(out):
            self.assertEqual(m.main(['--plain']), 0)
        self.assertIn('5s elapsed', out.getvalue())
        self.assertTrue(out.getvalue().isascii())

    def test_failed_unit_validation_installs_nothing(self):
        self.assertTrue(SETUP.exists())
        m = load(SETUP)
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            source = home / 'linux-config'
            source_units = source / 'dot_config/systemd/user'
            source_units.mkdir(parents=True)
            for name in ('lavish-update.service', 'lavish-update.timer'):
                (source_units / name).write_bytes((ROOT / 'dot_config/systemd/user' / name).read_bytes())
            with patch.object(m, 'ROOT', source), patch.object(m.Path, 'home', return_value=home), patch.object(m.shutil, 'which', return_value='/node/bin/lavish-axi'), patch.object(m, 'verify_sources', create=True, side_effect=ValueError('Unit validation failed')), patch.object(m, 'systemctl') as ctl:
                self.assertEqual(m.main(['--enable', '--plain']), 1)
                self.assertFalse((home / '.config/systemd/user').exists())
                ctl.assert_not_called()

if __name__ == '__main__':
    unittest.main()
