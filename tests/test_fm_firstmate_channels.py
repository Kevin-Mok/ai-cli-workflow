#!/usr/bin/env python3
import os
import pathlib
import subprocess
import tempfile
import time
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "dot_local/bin/executable_fm-firstmate-channels"


class FirstmateChannelsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = pathlib.Path(self.tmp.name)
        self.state = self.home / "state"
        self.state.mkdir()
        self.lock = self.state / ".lock"
        self.env = {
            **os.environ,
            "FM_HOME": str(self.home),
            "FM_STATE_OVERRIDE": str(self.state),
            "CLI_PLAIN": "1",
        }

    def run_script(self, *args):
        return subprocess.run(
            ["bash", str(SCRIPT), "--plain", *args],
            env=self.env, text=True, capture_output=True,
        )

    def test_recycled_non_claude_pid_is_archived_as_stale(self):
        proc = subprocess.Popen(["sleep", "30"])
        self.addCleanup(lambda: (proc.terminate(), proc.wait()))
        self.lock.write_text(f"{proc.pid}\n")
        result = self.run_script("status")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("archived stale lock", result.stdout)
        self.assertFalse(self.lock.exists())
        self.assertTrue(list(self.state.glob(".lock.stale.*")))

    def test_live_claude_cmdline_keeps_lock_valid(self):
        proc = subprocess.Popen(["bash", "-c", "exec -a claude sleep 30"])
        self.addCleanup(lambda: (proc.terminate(), proc.wait()))
        time.sleep(0.1)
        self.lock.write_text(f"{proc.pid}\n")
        result = self.run_script("status")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("cmdline matches claude", result.stdout)
        self.assertTrue(self.lock.exists())

    def test_dead_pid_is_archived(self):
        self.lock.write_text("99999999\n")
        result = self.run_script("status")
        self.assertEqual(result.returncode, 1)
        self.assertIn("PID not alive", result.stdout)
        self.assertFalse(self.lock.exists())

    def launch_command(self, **extra):
        """Run `launch` against a fake tmux and return the window command."""
        (self.home / "plugins/fm-discord").mkdir(parents=True, exist_ok=True)
        bindir = self.home / "bin"
        bindir.mkdir(exist_ok=True)
        log = self.home / "tmux.log"
        fake = bindir / "tmux"
        fake.write_text(
            '#!/bin/sh\n'
            'case "$1" in\n'
            f'new-window) for a; do last=$a; done; printf %s "$last" > "{log}" ;;\n'
            'capture-pane) echo "I am using this for local development" ;;\n'
            'esac\n')
        fake.chmod(0o755)
        self.env.pop("FM_NATIVE_ORCH", None)
        self.env.update(PATH=f"{bindir}:{os.environ['PATH']}",
                        CLAUDE_BIN="/bin/true", HOME=str(self.home), **extra)
        result = self.run_script("launch")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return log.read_text()

    def test_launch_default_has_no_system_prompt(self):
        self.assertNotIn("--append-system-prompt", self.launch_command())

    def test_launch_native_orch_appends_rules_file(self):
        rules = self.home / ".claude/native-orch.md"
        rules.parent.mkdir()
        rules.write_text("rules\n")
        cmd = self.launch_command(FM_NATIVE_ORCH="1")
        self.assertIn(f"--append-system-prompt-file '{rules}'", cmd)

    def test_launch_native_orch_without_rules_file_fails(self):
        with self.assertRaisesRegex(AssertionError, "missing native-orch rules"):
            self.launch_command(FM_NATIVE_ORCH="1")


if __name__ == "__main__":
    unittest.main()
