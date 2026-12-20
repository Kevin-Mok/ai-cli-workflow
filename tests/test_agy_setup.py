"""Tests for scripts/executable_setup-agy-runner using fake agy binaries."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts/executable_setup-agy-runner"

FAKE_AGY = """#!/usr/bin/env bash
printf '%s\\n' "$*" >> "$FAKE_AGY_CALLS"
printf '%s\\n' "${AGY_CLI_DISABLE_AUTO_UPDATE:-}" >> "$FAKE_AGY_ENVS"
case "$1" in
  --version) printf '1.6.2\\n'; exit 0 ;;
  login)
    if [ "$2" = "--status" ]; then
      if [ -f "$FAKE_LOGIN_STATE" ]; then printf 'authenticated\\n'; exit 0; fi
      printf 'not logged in\\n' >&2
      exit 1
    fi
    touch "$FAKE_LOGIN_STATE"
    printf 'logged in\\n'
    exit 0
    ;;
  update) printf 'updated\\n'; exit 0 ;;
  models)
    if [ "${FAKE_MODELS_FAIL:-0}" = "1" ]; then printf 'models failed\\n' >&2; exit 1; fi
    printf '%s\\n' "${FAKE_MODELS:-gemini-helium-low
gemini-helium-high
gemini-helium-xhigh}"
    exit 0
    ;;
  usage)
    if [ -n "${FAKE_USAGE_JSON:-}" ]; then printf '%s\\n' "$FAKE_USAGE_JSON"
    else printf '%s\\n' '{"status":"SUCCESS","command":{"data":{"groups":[{"name":"Gemini models","buckets":[{"window":"5h","remaining_fraction":0.8,"reset_time":"later"},{"window":"weekly","remaining_fraction":0.7,"reset_time":"later"}]}]}}}'
    fi
    exit 0
    ;;
  -p)
    if [ -n "${FAKE_RAW_OUTPUT:-}" ]; then printf '%s\\n' "$FAKE_RAW_OUTPUT"
    else printf '%s\\n' '{"status":"SUCCESS","response":"OK","error":""}'
    fi
    exit "${FAKE_RAW_EXIT:-0}"
    ;;
  *) printf 'unexpected args: %s\\n' "$*" >&2; exit 2 ;;
esac
"""

FAKE_RUNNER = """#!/usr/bin/env bash
printf '%s\\n' "$*" >> "$FAKE_RUNNER_CALLS"
printf 'OK\\n'
exit "${FAKE_RUNNER_EXIT:-0}"
"""


class AgySetupTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="agy-setup-test-")
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        self.bin = self.home / ".local/bin"
        self.bin.mkdir(parents=True)
        self.agy = self.bin / "agy"
        self.agy.write_text(FAKE_AGY)
        self.agy.chmod(0o755)
        self.runner = self.bin / "agy-runner"
        self.runner.write_text(FAKE_RUNNER)
        self.runner.chmod(0o755)
        self.calls = self.home / "agy-calls.log"
        self.envs = self.home / "agy-envs.log"
        self.runner_calls = self.home / "runner-calls.log"
        self.login_state = self.home / "login-state"
        self.settings = self.home / ".gemini/antigravity-cli/settings.json"
        self.capture = self.home / "capture"
        self.env = {
            "PATH": f"{self.bin}:/usr/bin:/bin",
            "HOME": str(self.home),
            "FAKE_AGY_CALLS": str(self.calls),
            "FAKE_AGY_ENVS": str(self.envs),
            "FAKE_RUNNER_CALLS": str(self.runner_calls),
            "FAKE_LOGIN_STATE": str(self.login_state),
            "CLI_PLAIN": "1",
        }

    def run_script(self, *args, **env_overrides):
        env = {**self.env, **env_overrides}
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            capture_output=True, text=True, env=env,
        )

    def test_help_and_invalid_timeout(self):
        result = self.run_script("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("--install", result.stdout)
        result = self.run_script("--timeout", "soon")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--timeout", result.stderr)

    def test_missing_agy_without_install_reports_guidance(self):
        self.agy.unlink()
        self.runner.unlink()
        result = self.run_script()
        self.assertEqual(result.returncode, 127)
        self.assertIn("--install", result.stderr)
        self.assertIn("antigravity.google/cli/install.sh", result.stderr)

    def test_dry_run_does_not_mutate(self):
        result = self.run_script("--dry-run", "--write-settings", "--login")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(self.settings.exists())
        self.assertFalse(self.login_state.exists())
        self.assertFalse(self.calls.exists())
        self.assertIn("would check: agy login --status", result.stderr)

    def test_dry_run_install_when_agy_missing_does_not_install(self):
        self.agy.unlink()
        result = self.run_script("--dry-run", "--install", "--plain")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(self.agy.exists())
        self.assertIn("would run: curl -fsSL", result.stderr)

    def test_full_capture_and_smoke_passes_with_nested_usage(self):
        self.login_state.touch()
        result = self.run_script(
            "--capture-dir", str(self.capture), "--plain",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("ok=true", result.stdout)
        for name in (
            "version.txt", "login-status.txt", "models.txt", "usage.json",
            "smoke-raw.json", "smoke-runner.txt", "handoff-prompt.md", "summary.json",
        ):
            path = self.capture / name
            self.assertTrue(path.exists(), name)
            self.assertEqual(path.stat().st_mode & 0o777, 0o600, name)
        summary = json.loads((self.capture / "summary.json").read_text())
        self.assertTrue(summary["ok"])
        self.assertEqual(summary["usage"]["buckets"], 2)
        self.assertEqual(summary["usage"]["missing_reset_time"], 0)
        self.assertTrue(summary["smoke_raw"]["ok"])
        self.assertTrue(summary["smoke_runner"]["ok"])
        self.assertIn("Reconcile agy-runner", (self.capture / "handoff-prompt.md").read_text())
        self.assertEqual(set(self.envs.read_text().splitlines()), {"true"})
        calls = self.calls.read_text().splitlines()
        self.assertIn("login --status", calls)
        self.assertIn("models", calls)
        self.assertIn("usage --json", calls)
        smoke_call = next(call for call in calls if call.startswith("-p Reply with exactly: OK"))
        self.assertIn("--model gemini-helium-low", smoke_call)
        self.assertIn("--smoke --plain --print-timeout 10m", self.runner_calls.read_text())

    def test_nested_usage_without_reset_time_is_reported_allowed(self):
        self.login_state.touch()
        usage = json.dumps({"status": "SUCCESS", "command": {"data": {"groups": [{
            "name": "3p-weekly",
            "buckets": [{"window": "weekly", "remaining_fraction": 0.2}],
        }]}}})
        result = self.run_script(
            "--capture-dir", str(self.capture), "--json", FAKE_USAGE_JSON=usage,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        summary = json.loads(result.stdout)
        self.assertEqual(summary["usage"]["missing_reset_time"], 1)
        self.assertAlmostEqual(summary["usage"]["lowest_remaining_percent"], 20.0)

    def test_login_with_no_browser_and_settings_write(self):
        result = self.run_script(
            "--login", "--no-browser", "--yes", "--write-settings",
            "--capture-dir", str(self.capture),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        calls = self.calls.read_text().splitlines()
        self.assertIn("login --no-browser", calls)
        self.assertIn("login --status", calls)
        self.assertTrue(self.settings.exists())
        payload = json.loads(self.settings.read_text())
        self.assertIn("command(git)", payload["permissions"]["allow"])
        self.assertEqual(self.settings.stat().st_mode & 0o777, 0o600)

    def test_existing_settings_are_preserved(self):
        self.login_state.touch()
        self.settings.parent.mkdir(parents=True)
        original = '{"permissions":{"allow":["command(git)"]},"keep":true}\n'
        self.settings.write_text(original)
        result = self.run_script(
            "--write-settings", "--capture-dir", str(self.capture),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.settings.read_text(), original)

    def test_invalid_usage_json_warns_but_smoke_still_passes(self):
        self.login_state.touch()
        result = self.run_script(
            "--capture-dir", str(self.capture), "--json", FAKE_USAGE_JSON="not json",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        summary = json.loads(result.stdout)
        self.assertTrue(summary["ok"])
        self.assertFalse(summary["usage"]["ok"])
        self.assertTrue(any("usage capture issue" in item for item in summary["warnings"]))

    def test_smoke_failure_returns_nonzero_and_json(self):
        self.login_state.touch()
        result = self.run_script(
            "--capture-dir", str(self.capture), "--json",
            FAKE_RUNNER_EXIT="1",
        )
        self.assertEqual(result.returncode, 1)
        summary = json.loads(result.stdout)
        self.assertTrue(summary["smoke_raw"]["ok"])
        self.assertFalse(summary["smoke_runner"]["ok"])
        self.assertFalse(summary["ok"])

    def test_login_failure_without_login_flag(self):
        result = self.run_script("--capture-dir", str(self.capture))
        self.assertEqual(result.returncode, 1)
        self.assertIn("--login", result.stderr)

    def test_source_keeps_auto_update_disabled_guidance(self):
        text = SCRIPT.read_text()
        self.assertIn("AGY_CLI_DISABLE_AUTO_UPDATE", text)
        self.assertIn("/etc/apparmor.d/agy", text)
        self.assertIn("AGY_CLI_FORCE_FILE_TOKEN_STORAGE", text)


if __name__ == "__main__":
    unittest.main()
