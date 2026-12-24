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


STATEFUL_SYSTEMCTL = """#!/usr/bin/env bash
printf '%s\\n' "$*" >> "$SYSTEMCTL_LOG"
pid="$(cat "$STATE_DIR/pid" 2>/dev/null || printf '4321')"
restarts="$(cat "$STATE_DIR/restarts" 2>/dev/null || printf '0')"
case "$*" in
  *"show"*)
    printf 'ActiveState=active\\nSubState=running\\nMainPID=%s\\nNRestarts=%s\\nUnitFileState=enabled\\nFragmentPath=/tmp/x\\nExecMainStartTimestamp=now\\nActiveEnterTimestampMonotonic=0\\n' "$pid" "$restarts"
    ;;
  *"is-active"*) printf 'active\\n' ;;
esac
exit 0
"""

FAKE_KILL = """#!/usr/bin/env bash
printf '%s\\n' "$*" >> "$KILL_LOG"
pid="$(cat "$STATE_DIR/pid" 2>/dev/null || printf '4321')"
step="${RESTART_STEP:-1}"
printf '%s' "$((pid + 1))" > "$STATE_DIR/pid"
restarts="$(cat "$STATE_DIR/restarts" 2>/dev/null || printf '0')"
printf '%s' "$((restarts + step))" > "$STATE_DIR/restarts"
exit 0
"""


class HealthAndPreflightTest(SystemdServiceScriptTest):
    """Health enforcement, preflight validation and restart-loop detection."""

    def setUp(self) -> None:
        super().setUp()
        self.state = self.root / "state"
        self.state.mkdir()
        for name, body in (("systemctl", STATEFUL_SYSTEMCTL), ("kill", FAKE_KILL)):
            path = self.bin / name
            path.write_text(body, encoding="utf-8")
            path.chmod(0o755)
        self.healthy = self.root / "health-ok.sh"
        self.healthy.write_text("#!/usr/bin/env bash\nexit 0\n", encoding="utf-8")
        self.healthy.chmod(0o755)
        self.unhealthy = self.root / "health-fail.sh"
        self.unhealthy.write_text("#!/usr/bin/env bash\nexit 1\n", encoding="utf-8")
        self.unhealthy.chmod(0o755)
        self.env.update({
            "STATE_DIR": str(self.state),
            "KILL_LOG": str(self.root / "kill.log"),
        })

    def wrapper(self, name: str = "bot") -> Path:
        return self.home / f".local/share/systemd-service/{name}-healthcheck.sh"

    def test_new_stamps_health_metadata(self) -> None:
        result = self.call(
            "new", "--name", "bot", "--exec", "/usr/bin/true",
            "--health-cmd", "/bin/true", "--health-interval", "30",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("# health-check: /bin/true", result.stdout)
        self.assertIn("# health-interval: 30", result.stdout)

    def test_new_watchdog_emits_notify_unit(self) -> None:
        result = self.call(
            "new", "--name", "bot", "--exec", "/usr/bin/true", "--watchdog-sec", "30"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        for line in ("Type=notify", "WatchdogSec=30", "NotifyAccess=main"):
            self.assertIn(line, result.stdout)

    def test_install_with_health_interval_writes_timer_wrapper_and_enables_it(self) -> None:
        result = self.call(
            "install", "--name", "bot", "--exec", "/usr/bin/true", "--plain",
            "--health-cmd", str(self.healthy), "--health-interval", "30",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        unit_dir = self.home / ".config/systemd/user"
        check_service = (unit_dir / "bot-healthcheck.service").read_text(encoding="utf-8")
        timer = (unit_dir / "bot-healthcheck.timer").read_text(encoding="utf-8")
        wrapper = self.wrapper()
        self.assertIn("ExecStart=/bin/bash " + str(wrapper), check_service)
        self.assertIn("Unit=bot-healthcheck.service", timer)
        self.assertIn("OnUnitActiveSec=30s", timer)
        self.assertIn("WantedBy=timers.target", timer)
        self.assertTrue(wrapper.exists())
        self.assertTrue(os.access(wrapper, os.X_OK))
        self.assertIn('systemctl --user restart "$unit"', wrapper.read_text(encoding="utf-8"))
        calls = self.logs("systemctl.log")
        self.assertIn("--user enable bot-healthcheck.timer", calls)
        self.assertIn("--user start bot-healthcheck.timer", calls)

    def test_install_refuses_missing_exec_binary_before_changing_anything(self) -> None:
        result = self.call("install", "--name", "bot", "--exec", "/nope/bot-runner", "--plain")
        self.assertEqual(result.returncode, 3)
        self.assertIn("not found", result.stderr)
        self.assertFalse((self.home / ".config/systemd/user/bot.service").exists())
        self.assertEqual(self.logs("systemctl.log"), "")

    def test_install_refuses_missing_workdir(self) -> None:
        result = self.call(
            "install", "--name", "bot", "--exec", "/usr/bin/true",
            "--workdir", str(self.root / "missing-dir"), "--plain",
        )
        self.assertEqual(result.returncode, 3)
        self.assertIn("WorkingDirectory", result.stderr)
        self.assertEqual(self.logs("systemctl.log"), "")

    def test_install_warns_about_world_readable_env_file(self) -> None:
        env_file = self.root / "bot.env"
        env_file.write_text("TOKEN=abc\n", encoding="utf-8")
        env_file.chmod(0o644)
        result = self.call(
            "install", "--name", "bot", "--exec", "/usr/bin/true",
            "--environment-file", str(env_file), "--plain",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("world-readable", result.stdout)
        self.assertIn(f"EnvironmentFile={env_file}", (self.home / ".config/systemd/user/bot.service").read_text(encoding="utf-8"))

    def test_healthcheck_wrapper_restarts_unit_when_probe_fails(self) -> None:
        self.call(
            "install", "--name", "bot", "--exec", "/usr/bin/true", "--quiet",
            "--health-cmd", str(self.unhealthy), "--health-interval", "30",
        )
        wrapper = self.wrapper()
        self.assertTrue(os.access(wrapper, os.X_OK))
        before = self.logs("systemctl.log")
        probe = subprocess.run([str(wrapper)], capture_output=True, text=True, env=self.env, timeout=60)
        self.assertEqual(probe.returncode, 0, probe.stdout + probe.stderr)
        self.assertIn("health check failed", probe.stderr)
        self.assertIn("restart issued", probe.stderr)
        added = self.logs("systemctl.log")[len(before):]
        self.assertIn("--user restart bot.service", added)

    def test_healthcheck_wrapper_leaves_a_healthy_unit_alone(self) -> None:
        self.call(
            "install", "--name", "bot", "--exec", "/usr/bin/true", "--quiet",
            "--health-cmd", str(self.healthy), "--health-interval", "30",
        )
        wrapper = self.wrapper()
        before = self.logs("systemctl.log")
        probe = subprocess.run([str(wrapper)], capture_output=True, text=True, env=self.env, timeout=60)
        self.assertEqual(probe.returncode, 0, probe.stdout + probe.stderr)
        added = self.logs("systemctl.log")[len(before):]
        self.assertNotIn("restart", added)

    def test_healthcheck_wrapper_exits_one_when_the_restart_fails(self) -> None:
        self.call(
            "install", "--name", "bot", "--exec", "/usr/bin/true", "--quiet",
            "--health-cmd", str(self.unhealthy), "--health-interval", "30",
        )
        failbin = self.root / "failbin"
        failbin.mkdir()
        (failbin / "systemctl").write_text(
            "#!/usr/bin/env bash\n"
            'if [[ "$*" == *"restart"* ]]; then exit 1; fi\n'
            "exit 0\n",
            encoding="utf-8",
        )
        (failbin / "systemctl").chmod(0o755)
        env = {**self.env, "PATH": f"{failbin}:{self.env['PATH']}"}
        probe = subprocess.run([str(self.wrapper())], capture_output=True, text=True, env=env, timeout=60)
        self.assertEqual(probe.returncode, 1, probe.stdout + probe.stderr)
        self.assertIn("FAILED", probe.stderr)

    def test_test_reuses_stored_health_command_and_reports_unhealthy(self) -> None:
        self.call(
            "install", "--name", "bot", "--exec", "/usr/bin/true", "--quiet",
            "--health-cmd", str(self.unhealthy),
        )
        result = self.call("test", "--name", "bot", "--wait", "5", "--health-wait", "2", "--plain")
        self.assertEqual(result.returncode, 3)
        self.assertIn("health", result.stderr.lower())
        self.assertIn("FAIL", result.stdout)

    def test_test_passes_healthy_service_and_reports_checks(self) -> None:
        self.call(
            "install", "--name", "bot", "--exec", "/usr/bin/true", "--quiet",
            "--health-cmd", str(self.healthy), "--health-interval", "30",
        )
        result = self.call("test", "--name", "bot", "--wait", "5", "--health-wait", "5", "--plain")
        self.assertEqual(result.returncode, 0, result.stderr)
        for check in ("restart after crash", "no crash loop", "healthy after restart",
                      "restart via systemctl", "starts at login/boot", "survives logout",
                      "health timer armed"):
            self.assertIn(check, result.stdout)

    def test_test_detects_restart_loop(self) -> None:
        self.call("install", "--name", "bot", "--exec", "/usr/bin/true", "--quiet")
        self.env["RESTART_STEP"] = "20"
        result = self.call("test", "--name", "bot", "--wait", "5", "--stable-sec", "0", "--plain")
        self.assertEqual(result.returncode, 3)
        self.assertIn("crash loop", result.stderr)

    def test_status_json_reports_health_timer(self) -> None:
        self.call(
            "install", "--name", "bot", "--exec", "/usr/bin/true", "--quiet",
            "--health-cmd", str(self.healthy), "--health-interval", "30",
        )
        result = self.call("status", "--name", "bot", "--json", "--quiet")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["health_timer"], "active")
        self.assertEqual(payload["health_interval"], "30")


if __name__ == "__main__":
    unittest.main()
