"""Disposable Linux flock holders and clients. Never touch the user's Codex home."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
import uuid

SKILL = Path(__file__).resolve().parents[1] / 'dot_agents/skills/postmortem-memory-fix'
SCRIPT = SKILL / 'scripts/executable_fix-codex-resume.sh'
HOLDER = """
import fcntl, signal, sys
lock = open(sys.argv[1], 'a')
fcntl.flock(lock, fcntl.LOCK_EX)
print('ready', flush=True)
signal.pause()
"""
CLIENT = """
import signal
print('ready', flush=True)
signal.pause()
"""


class ResumeLockTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.thread = str(uuid.uuid4())
        self.env = dict(os.environ, CODEX_HOME=tmp.name)
        self.lock = self.root / 'thread-writer-locks' / (self.thread + '.lock')
        self.lock.parent.mkdir()
        self.binary = self.root / 'codex'
        shutil.copy(sys.executable, self.binary)
        for name, code in [('exec', HOLDER), ('app-server', HOLDER), ('resume', CLIENT)]:
            (self.root / name).write_text(code)

    def start(self, verb, arg):
        process = subprocess.Popen([self.binary, verb, arg], cwd=self.root, env=self.env,
                                   stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        self.addCleanup(process.stdout.close)
        self.addCleanup(process.wait, timeout=3)
        self.addCleanup(process.kill)
        self.assertEqual(process.stdout.readline(), 'ready\n')
        # Compare distinct process start ticks, never PID magnitude.
        time.sleep(2 / os.sysconf('SC_CLK_TCK'))
        return process

    def run_check(self, *args, code=0):
        result = subprocess.run(['bash', SCRIPT, *map(str, args)], env=self.env,
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout

    def test_check_is_read_only_and_respects_output_modes(self):
        self.assertIn('--release', self.run_check('--help'))
        self.run_check('../unsafe', code=2)
        self.assertIn('🔎', self.run_check(self.thread))
        self.assertFalse(self.lock.exists())
        self.assertEqual(self.run_check(self.thread, '--quiet'), '')
        self.lock.touch()
        self.assertTrue(self.run_check(self.thread, '--plain').isascii())
        self.assertEqual(json.loads(self.run_check(self.thread, '--json'))['state'], 'free')

    def test_release_only_verified_holder_then_repeat_safely(self):
        owner = self.start('exec', self.lock)
        other = self.start('exec', self.root / 'other.lock')
        client = self.start('resume', self.thread)
        args = (self.thread, '--release', owner.pid)
        self.assertEqual(json.loads(self.run_check(self.thread, '--json'))['owner'], owner.pid)
        self.run_check(self.thread, '--release', other.pid, code=3)
        self.run_check(*args, '--dry-run')
        self.assertIsNone(owner.poll())
        inode = self.lock.stat().st_ino
        self.assertEqual(json.loads(self.run_check(*args, '--json'))['state'], 'released')
        owner.wait(timeout=2)
        self.assertEqual(json.loads(self.run_check(*args, '--json'))['state'], 'free')
        self.assertEqual(inode, self.lock.stat().st_ino)
        self.assertIsNone(client.poll())
        self.assertIsNone(other.poll())

    def test_protect_shared_app_server(self):
        owner = self.start('app-server', self.lock)
        self.start('resume', self.thread)
        self.run_check(self.thread, '--release', owner.pid, code=3)
        self.assertIsNone(owner.poll())

    def test_refuse_older_resume_and_wrong_thread(self):
        self.start('resume', self.thread)
        owner = self.start('exec', self.lock)
        self.start('resume', str(uuid.uuid4()))
        self.run_check(self.thread, '--release', owner.pid, code=3)
        self.assertIsNone(owner.poll())

    def test_registry_dependencies_are_deployed(self):
        paths = (SKILL.parents[2] / 'sync-paths').read_text().splitlines()
        findings = json.loads((SKILL / 'sources.json').read_text())['findings']
        files = {entry['reference'].split('#')[0] for entry in findings}
        files.add('scripts/' + SCRIPT.name)
        missing = [file for file in files
                   if f'"dot_agents/skills/postmortem-memory-fix/{file}"' not in paths]
        self.assertEqual(missing, [])

    def test_registry_requires_approval_and_targets_the_fixture(self):
        owner = self.start('exec', self.lock)
        client = self.start('resume', self.thread)
        env = dict(self.env, CODEX_RESUME_THREAD=self.thread, CODEX_RESUME_RELEASE_PID=str(owner.pid))
        cmd = [sys.executable, SKILL / 'scripts/postmortem_memory.py', 'fix-run',
               'local-codex-resume-writer-lock', '--knowledge', SKILL]
        denied = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=10)
        self.assertEqual(denied.returncode, 2)
        self.assertIn('--allow-destructive', denied.stdout)
        self.assertIsNone(owner.poll())
        applied = subprocess.run([*cmd, '--allow-destructive'], env=env, capture_output=True,
                                 text=True, timeout=12)
        self.assertEqual(applied.returncode, 0, applied.stdout + applied.stderr)
        self.assertIn('released', json.loads(applied.stdout)['stdout'])
        owner.wait(timeout=2)
        self.assertIsNone(client.poll())

    def test_refuse_symlink(self):
        self.lock.symlink_to(self.root / 'other.lock')
        self.run_check(self.thread, code=3)


if __name__ == '__main__':
    unittest.main()
