#!/usr/bin/env python3
"""Tests for the systemd-service skill script.

Run: python3 -m unittest discover -s tests -p test_systemd_service_skill.py
"""

from __future__ import annotations

import json
import os
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "dot_agents/skills/systemd-service/scripts/systemd-service.py"
EMOJI_GLYPHS = ("\U0001f9e9", "\u2139", "\u2705", "\u26a0", "\u274c", "\U0001f527")

FAKE_SYSTEMCTL = """#!/usr/bin/env bash
printf '%s\\n' "$*" >> "$SYSTEMCTL_LOG"
case "$*" in
  *"--user show"*) printf 'ActiveState=active\\nSubState=running\\nMainPID=1234\\nNRestarts=0\\nUnitFileState=enabled\\nFragmentPath=/tmp/x\\nExecMainStartTimestamp=now\\n' ;;
  *"is-active"*) printf 'active\\n' ;;
  *"is-enabled"*) printf 'enabled\\n' ;;
esac
exit 0
"""

FAKE_LOGINCTL = """#!/usr/bin/env bash
printf '%s\\n' "$*" >> "$LOGINCTL_LOG"
if [[ "$*" == *show-user* ]]; then printf 'Linger=yes\\n'; fi
exit 0
"""


class SystemdServiceScriptTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.home = self.root / "home"
        self.bin = self.root / "bin"
        self.bin.mkdir(parents=True)
        self.home.mkdir()
        for name, body in (("systemctl", FAKE_SYSTEMCTL), ("loginctl", FAKE_LOGINCTL)):
            path = self.bin / name
            path.write_text(body, encoding="utf-8")
            path.chmod(path.stat().st_mode | stat.S_IXUSR)
        (self.bin / "journalctl").write_text("#!/usr/bin/env bash\nexit 0\n", encoding="utf-8")
        (self.bin / "journalctl").chmod(0o755)
        (self.bin / "systemd-analyze").write_text("#!/usr/bin/env bash\nexit 0\n", encoding="utf-8")
        (self.bin / "systemd-analyze").chmod(0o755)
        self.env = {
            **os.environ,
            "HOME": str(self.home),
            "XDG_CONFIG_HOME": str(self.home / ".config"),
            "PATH": f"{self.bin}:{os.environ['PATH']}",
            "SYSTEMCTL_LOG": str(self.root / "systemctl.log"),
            "LOGINCTL_LOG": str(self.root / "loginctl.log"),
            "USER": "tester",
        }

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def call(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            ["python3", str(SCRIPT), *args], capture_output=True, text=True, env=self.env, timeout=120
        )

    def logs(self, name: str) -> str:
        path = self.root / name
        return path.read_text(encoding="utf-8") if path.exists() else ""

    def test_help_exits_zero_and_names_the_script(self) -> None:
        result = self.call("--help")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("systemd-service.py", result.stdout)
        self.assertIn("new", result.stdout)

    def test_unknown_flag_exits_two(self) -> None:
        result = self.call("new", "--name", "bot", "--exec", "~/x.sh", "--bogus")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--bogus", result.stderr)

    def test_relative_exec_is_rejected(self) -> None:
        result = self.call("new", "--name", "bot", "--exec", "run.sh")
        self.assertEqual(result.returncode, 2)
        self.assertIn("absolute path", result.stderr)

    def test_missing_exec_exits_two(self) -> None:
        result = self.call("new", "--name", "bot")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--exec", result.stderr)

    def test_new_prints_hardened_unit(self) -> None:
        result = self.call("new", "--name", "bot", "--exec", "~/code/bot/run.sh")
        self.assertEqual(result.returncode, 0, result.stderr)
        unit = result.stdout
        for line in (
            "Restart=always",
            "StartLimitIntervalSec=0",
            "ExecStart=%h/code/bot/run.sh",
            "WantedBy=default.target",
            "After=network-online.target",
        ):
            self.assertIn(line, unit)
        self.assertNotIn("~", unit.split("ExecStart=")[1].splitlines()[0])

    def test_new_writes_repo_unit_and_is_idempotent(self) -> None:
        target = self.root / "dot_config/systemd/user/bot.service"
        first = self.call("new", "--name", "bot", "--exec", "/usr/bin/true", "--out", str(target))
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertIn("wrote", first.stdout)
        second = self.call("new", "--name", "bot", "--exec", "/usr/bin/true", "--out", str(target))
        self.assertIn("unchanged", second.stdout)
        self.assertTrue(target.read_text(encoding="utf-8").startswith("[Unit]"))

    def test_system_scope_uses_multi_user_target(self) -> None:
        result = self.call(
            "new", "--name", "bot", "--exec", "/usr/local/bin/bot", "--scope", "system",
            "--run-as", "kevin",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("WantedBy=multi-user.target", result.stdout)
        self.assertIn("User=kevin", result.stdout)

    def test_install_enables_and_reports_status_plain(self) -> None:
        result = self.call(
            "install", "--name", "bot", "--exec", "/usr/bin/true", "--restart-sec", "2", "--plain"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        unit = self.home / ".config/systemd/user/bot.service"
        self.assertTrue(unit.exists())
        calls = self.logs("systemctl.log")
        for expected in ("--user daemon-reload", "--user enable bot.service",
                         "--user restart bot.service", "--user show"):
            self.assertIn(expected, calls)
        self.assertNotIn("Linger=no", self.logs("loginctl.log"))
        for glyph in EMOJI_GLYPHS:
            self.assertNotIn(glyph, result.stdout)

    def test_status_json_parses_and_has_no_emoji(self) -> None:
        self.call("install", "--name", "bot", "--exec", "/usr/bin/true")
        result = self.call("status", "--name", "bot", "--json", "--quiet")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["active"], "active")
        self.assertEqual(payload["restarts"], "0")
        for glyph in EMOJI_GLYPHS:
            self.assertNotIn(glyph, result.stdout)

    def test_status_for_missing_unit_exits_three(self) -> None:
        result = self.call("status", "--name", "ghost")
        self.assertEqual(result.returncode, 3)
        self.assertIn("not installed", result.stderr)

    def test_install_dry_run_changes_nothing(self) -> None:
        result = self.call("install", "--name", "bot", "--exec", "/usr/bin/true", "--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.home / ".config/systemd/user/bot.service").exists())
        self.assertEqual(self.logs("systemctl.log"), "")


if __name__ == "__main__":
    unittest.main()
