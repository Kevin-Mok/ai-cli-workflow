"""Autofix for stale OpenCode background service missing OpenDesign key."""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/executable_fix-opendesign-service"
FUNCTION = ROOT / "dot_config/fish/functions/opencode.fish"

FAKE_OPENCODE = """#!/usr/bin/env bash
if [ "${1:-}" = "service" ] && [ "${2:-}" = "restart" ]; then
  printf 'restart key=%s\\n' "${OPENDESIGN_API_KEY:+yes}" >> "$FAKE_LOG"
fi
if [ "${1:-}" = "--version" ]; then
  command -v fix-opendesign-service >/dev/null 2>&1 && \
    printf 'fix-present\\n' >/dev/null
fi
exit 0
"""

FAKE_FIX = """#!/usr/bin/env bash
printf 'fix %s\\n' "$*" >> "$FAKE_LOG"
exit 0
"""


class FixOpenDesignServiceTest(unittest.TestCase):
    KEY = "sk-amr-testkey"

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.home = self.root / "home"
        self.config = self.home / ".config/opencode"
        self.config.mkdir(parents=True)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.log = self.root / "calls.log"
        self.log.write_text("")
        self.env = dict(os.environ)
        self.env.update({
            "HOME": str(self.home),
            "PATH": "%s:%s" % (self.bin, os.environ.get("PATH", "")),
            "FAKE_LOG": str(self.log),
        })
        self.env.pop("OPENDESIGN_API_KEY", None)
        self.env.pop("OPENCODE_AUTOFIX_DISABLE", None)

    def write_fake_opencode(self):
        fake = self.bin / "opencode"
        fake.write_text(FAKE_OPENCODE)
        fake.chmod(0o755)

    def start_service_process(self, with_key):
        env = dict(self.env)
        if with_key:
            env["OPENDESIGN_API_KEY"] = self.KEY
        else:
            env.pop("OPENDESIGN_API_KEY", None)
        svc_dir = self.root / "svc"
        svc_dir.mkdir(exist_ok=True)
        svc = svc_dir / "opencode"
        if not svc.exists():
            svc.write_text("#!/usr/bin/python3\nimport time\ntime.sleep(60)\n")
            svc.chmod(0o755)
        proc = subprocess.Popen(
            [str(svc), "serve", "--service"],
            env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.addCleanup(proc.wait)
        self.addCleanup(proc.terminate)
        return proc

    def run_script(self, *args):
        return subprocess.run(
            ["bash", str(SCRIPT), *args], capture_output=True, text=True,
            env=self.env, timeout=30)

    def test_healthy_service_check_passes_without_restart(self):
        self.write_fake_opencode()
        self.start_service_process(with_key=True)
        proc = self.run_script("--check")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(self.log.read_text(), "")

    def test_stale_service_is_restarted_with_key_from_env_file(self):
        self.write_fake_opencode()
        self.config.joinpath(".env.local").write_text(
            "export OPENDESIGN_API_KEY=%s\n" % self.KEY)
        self.start_service_process(with_key=False)
        proc = self.run_script()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("restart key=yes", self.log.read_text())
        self.assertNotIn(self.KEY, proc.stdout + proc.stderr)

    def test_check_mode_reports_stale_service_without_restart(self):
        self.write_fake_opencode()
        self.start_service_process(with_key=False)
        proc = self.run_script("--check")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("missing OPENDESIGN_API_KEY", proc.stderr)
        self.assertEqual(self.log.read_text(), "")

    def test_stale_service_without_available_key_fails_actionably(self):
        self.write_fake_opencode()
        self.start_service_process(with_key=False)
        proc = self.run_script()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("OPENDESIGN_API_KEY", proc.stderr)
        self.assertEqual(self.log.read_text(), "")

    def test_quiet_healthy_service_prints_nothing(self):
        self.start_service_process(with_key=True)
        proc = self.run_script("--quiet")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stdout + proc.stderr, "")

    def test_wrapper_invokes_autofix_before_opencode(self):
        fake_fix = self.bin / "fix-opendesign-service"
        fake_fix.write_text(FAKE_FIX.replace("$FAKE_LOG", str(self.log)))
        fake_fix.chmod(0o755)
        fake_opencode = self.bin / "opencode"
        fake_opencode.write_text(
            FAKE_OPENCODE.replace(
                'exit 0\n', 'printf \'opencode %s\\n\' "$*" >> "$FAKE_LOG"\n'
                'exit 0\n'))
        fake_opencode.chmod(0o755)
        self.config.joinpath(".env.local").write_text(
            "export OPENDESIGN_API_KEY=%s\n" % self.KEY)
        proc = subprocess.run(
            ["fish", "-c", "source %s; opencode --version" % FUNCTION],
            capture_output=True, text=True, env=self.env, timeout=30)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        lines = self.log.read_text().splitlines()
        self.assertIn("fix --quiet", lines)
        self.assertLess(lines.index("fix --quiet"),
                        next(i for i, line in enumerate(lines)
                             if line.startswith("opencode ")))

    def test_wrapper_autofix_can_be_disabled(self):
        fake_fix = self.bin / "fix-opendesign-service"
        fake_fix.write_text(FAKE_FIX.replace("$FAKE_LOG", str(self.log)))
        fake_fix.chmod(0o755)
        fake_opencode = self.bin / "opencode"
        fake_opencode.write_text(FAKE_OPENCODE)
        fake_opencode.chmod(0o755)
        self.config.joinpath(".env.local").write_text(
            "export OPENDESIGN_API_KEY=%s\n" % self.KEY)
        env = dict(self.env, OPENCODE_AUTOFIX_DISABLE="1")
        proc = subprocess.run(
            ["fish", "-c", "source %s; opencode --version" % FUNCTION],
            capture_output=True, text=True, env=env, timeout=30)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(self.log.read_text(), "")


if __name__ == "__main__":
    unittest.main()
