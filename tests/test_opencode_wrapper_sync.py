import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
FUNCTION = REPO / "dot_config" / "fish" / "functions" / "opencode.fish"

FAKE_OPENCODE = """#!/usr/bin/env bash
printf 'opencode %s\\n' "$*" >> "$FAKE_LOG"
exit "${FAKE_OPENCODE_STATUS:-0}"
"""

FAKE_SYNC = """#!/usr/bin/env bash
printf 'sync %s\\n' "$*" >> "$FAKE_LOG"
exit 0
"""


@unittest.skipUnless(shutil.which("fish"), "fish not installed")
class OpencodeWrapperSyncTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.home = self.root / "home"
        self.home.mkdir()
        self.bin = self.root / "bin"
        self.bin.mkdir()
        for name, body in (("opencode", FAKE_OPENCODE),
                           ("sync-opencode-sessions", FAKE_SYNC)):
            path = self.bin / name
            path.write_text(body)
            path.chmod(0o755)
        self.log = self.root / "calls.log"
        self.log.write_text("")
        self.env = dict(os.environ)
        self.env.update({
            "HOME": str(self.home),
            "PATH": "%s:%s" % (self.bin, os.environ["PATH"]),
            "FAKE_LOG": str(self.log),
        })
        self.env.pop("OPENCODE_SYNC_DISABLE", None)

    def run_wrapper(self, **env_overrides):
        env = dict(self.env)
        env.update(env_overrides)
        return subprocess.run(
            ["fish", "-c",
             "source %s; opencode --version" % FUNCTION],
            capture_output=True, text=True, env=env)

    def test_exit_code_is_preserved(self):
        result = self.run_wrapper(FAKE_OPENCODE_STATUS="7")
        self.assertEqual(result.returncode, 7, result.stderr)
        self.assertIn("opencode --version", self.log.read_text())

    def test_no_sync_outside_termux(self):
        result = self.run_wrapper()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("sync ", self.log.read_text())

    def test_sync_is_skipped_when_disabled_on_termux(self):
        result = self.run_wrapper(PREFIX="/data/data/com.termux/files/usr",
                                  OPENCODE_SYNC_DISABLE="1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("sync ", self.log.read_text())

    def test_termux_falls_back_to_the_repo_script_path(self):
        # No sync-opencode-sessions on PATH; only the repo checkout fallback.
        fallback = self.home / "linux-config"
        scripts = fallback / "scripts"
        scripts.mkdir(parents=True)
        target = scripts / "executable_sync-opencode-sessions"
        target.write_text(FAKE_SYNC.replace("$FAKE_LOG", str(self.log)))
        target.chmod(0o755)
        (self.bin / "sync-opencode-sessions").unlink()
        result = subprocess.run(
            ["fish", "-i", "-c",
             "source %s; opencode --version" % FUNCTION],
            capture_output=True, text=True,
            env=dict(self.env, PREFIX="/data/data/com.termux/files/usr"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("sync --quiet", self.log.read_text())


if __name__ == "__main__":
    unittest.main()
