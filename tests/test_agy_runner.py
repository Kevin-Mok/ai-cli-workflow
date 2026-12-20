"""Tests for dot_local/bin/executable_agy-runner using a fake `agy` binary."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNNER = ROOT / "dot_local/bin/executable_agy-runner"

FAKE_AGY = """#!/usr/bin/env bash
printf '%s\\n' "$*" >> "$FAKE_AGY_CALLS"
if [ -n "${FAKE_AGY_ENVS:-}" ]; then printf '%s\\n' "${AGY_CLI_DISABLE_AUTO_UPDATE:-}" >> "$FAKE_AGY_ENVS"; fi
if [ -n "${FAKE_AGY_STDERR:-}" ]; then printf '%s\\n' "$FAKE_AGY_STDERR" >&2; fi
case "$1" in
  login)
    if [ "${FAKE_LOGIN_OK:-1}" = "1" ]; then exit 0; fi
    printf 'Not logged in\\n' >&2
    exit 1
    ;;
  models)
    if [ "${FAKE_MODELS_FAIL:-0}" = "1" ]; then printf 'models failed\\n' >&2; exit 1; fi
    printf '%s\\n' "${FAKE_MODELS:-gemini-helium-low
gemini-helium-high
gemini-helium-xhigh}"
    exit 0
    ;;
  usage)
    if [ "${FAKE_USAGE_FAIL:-0}" = "1" ]; then printf 'usage failed\\n' >&2; exit 1; fi
    if [ -n "${FAKE_USAGE_JSON:-}" ]; then
      printf '%s\\n' "$FAKE_USAGE_JSON"
    else
      printf '%s\\n' '{"status":"SUCCESS","remaining_percent":80}'
    fi
    exit 0
    ;;
  -p)
    if [ -n "${FAKE_AGY_OUTPUT:-}" ]; then printf '%s\\n' "$FAKE_AGY_OUTPUT"; fi
    exit "${FAKE_AGY_EXIT:-0}"
    ;;
  *)
    printf 'unexpected args: %s\\n' "$*" >&2
    exit 2
    ;;
esac
"""

OK_JSON = json.dumps({
    "conversation_id": "conv-1",
    "status": "SUCCESS",
    "response": "OK",
    "error": "",
    "duration_seconds": 1.2,
    "num_turns": 1,
    "usage": {"input_tokens": 1, "output_tokens": 1},
})


class AgyRunnerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        self.bin = self.home / "bin"
        self.bin.mkdir()
        agy = self.bin / "agy"
        agy.write_text(FAKE_AGY)
        agy.chmod(0o755)
        self.calls = self.home / "agy-calls.log"
        self.envs = self.home / "agy-envs.log"
        self.log = self.home / "outcomes.jsonl"
        self.env = {
            "PATH": f"{self.bin}:/usr/bin:/bin",
            "HOME": str(self.home),
            "FAKE_AGY_CALLS": str(self.calls),
            "FAKE_AGY_ENVS": str(self.envs),
            "CLI_PLAIN": "1",
        }

    def tearDown(self):
        self.tmp.cleanup()

    def run_runner(self, *args, **env_overrides):
        env = {**self.env, **env_overrides}
        return subprocess.run(
            [sys.executable, str(RUNNER), "--log", str(self.log), *args],
            capture_output=True,
            text=True,
            env=env,
        )

    def call_lines(self):
        if not self.calls.exists():
            return []
        return self.calls.read_text().splitlines()

    def log_records(self):
        if not self.log.exists():
            return []
        return [json.loads(line) for line in self.log.read_text().splitlines() if line]

    def test_missing_agy_fails_with_install_guidance(self):
        result = self.run_runner("hello", PATH=str(self.home / "empty"))
        self.assertEqual(result.returncode, 127)
        self.assertIn("agy CLI not found", result.stderr)
        self.assertIn("agy login", result.stderr)
        self.assertNotIn("hello", self.log.read_text() if self.log.exists() else "")

    def test_unauthenticated_login_fails(self):
        result = self.run_runner("hello", FAKE_LOGIN_OK="0")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Not logged in", result.stderr)
        self.assertIn("agy login", result.stderr)
        self.assertIn("login --status", self.call_lines()[0])

    def test_models_failure_suggests_update(self):
        result = self.run_runner("hello", FAKE_MODELS_FAIL="1")
        self.assertEqual(result.returncode, 1)
        self.assertIn("agy update", result.stderr)

    def test_missing_helium_models_suggests_update(self):
        result = self.run_runner("hello", FAKE_MODELS="other-model")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Gemini Helium", result.stderr)
        self.assertIn("agy update", result.stderr)

    def test_unknown_model_fails(self):
        result = self.run_runner("hello", "--model", "gemini-helium-none")
        self.assertEqual(result.returncode, 1)
        self.assertIn("not listed", result.stderr)

    def test_success_json_prints_response_and_flags(self):
        result = self.run_runner(
            "do the thing", "--sandbox", "--settings", '{"permissions":{"allow":["command(git)"]}}',
            "--print-timeout", "3m", FAKE_AGY_OUTPUT=OK_JSON,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "OK")
        calls = self.call_lines()
        self.assertEqual(calls[0], "login --status")
        self.assertEqual(calls[1], "models")
        self.assertEqual(calls[2], "usage --json")
        run_call = calls[3]
        self.assertIn("-p do the thing", run_call)
        self.assertIn("--model gemini-helium-low", run_call)
        self.assertIn("--output-format json", run_call)
        self.assertIn("--print-timeout 3m", run_call)
        self.assertIn("--sandbox", run_call)
        self.assertIn('--settings {"permissions":{"allow":["command(git)"]}}', run_call)
        self.assertNotIn("--dangerously-skip-permissions", run_call)
        records = self.log_records()
        self.assertEqual(records[-1]["event"], "agy_success")
        self.assertNotIn("do the thing", self.log.read_text())

    def test_default_model_and_timeout(self):
        result = self.run_runner("hi", FAKE_AGY_OUTPUT=OK_JSON)
        self.assertEqual(result.returncode, 0, result.stderr)
        run_call = self.call_lines()[3]
        self.assertIn("--model gemini-helium-low", run_call)
        self.assertIn("--print-timeout 10m", run_call)

    def test_stream_json_terminal_result(self):
        stream = "\n".join([
            json.dumps({"type": "init", "conversation_id": "c"}),
            json.dumps({"type": "step_update", "status": "RUNNING"}),
            json.dumps({"type": "result", "result": {
                "conversation_id": "c", "status": "SUCCESS", "response": "streamed", "error": ""}}),
        ])
        result = self.run_runner("hi", "--output-format", "stream-json", FAKE_AGY_OUTPUT=stream)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "streamed")
        self.assertIn("--output-format stream-json", self.call_lines()[3])

    def test_stream_json_requires_result_event(self):
        stream = json.dumps({"type": "step_update", "status": "RUNNING"})
        fallback = self.home / "fallback.sh"
        fallback.write_text("#!/usr/bin/env bash\nprintf 'fallback ran'\n")
        fallback.chmod(0o755)
        result = self.run_runner(
            "hi", "--output-format", "stream-json", "--fallback-cmd", str(fallback),
            FAKE_AGY_OUTPUT=stream,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("fallback ran", result.stdout)

    def make_fallback(self, body="printf 'fallback ran'\n"):
        path = self.home / "fallback.sh"
        path.write_text("#!/usr/bin/env bash\n" + body)
        path.chmod(0o755)
        return path

    def test_low_quota_falls_back_and_logs(self):
        fallback = self.make_fallback()
        usage = json.dumps({"status": "SUCCESS", "remaining_percent": 5})
        result = self.run_runner(
            "hi", "--fallback-cmd", str(fallback), FAKE_USAGE_JSON=usage,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("fallback ran", result.stdout)
        self.assertIn("quota blocked", result.stderr)
        events = [record["event"] for record in self.log_records()]
        self.assertIn("quota_blocked", events)
        self.assertIn("fallback_result", events)
        self.assertEqual(len(self.call_lines()), 3)  # no agy -p call

    def test_exhausted_quota_text_falls_back(self):
        fallback = self.make_fallback()
        usage = json.dumps({"status": "SUCCESS", "message": "Quota exhausted"})
        result = self.run_runner("hi", "--fallback-cmd", str(fallback), FAKE_USAGE_JSON=usage)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("fallback ran", result.stdout)

    def test_usage_error_falls_back(self):
        fallback = self.make_fallback()
        result = self.run_runner("hi", "--fallback-cmd", str(fallback), FAKE_USAGE_FAIL="1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("fallback ran", result.stdout)

    def test_quota_skip_flag(self):
        result = self.run_runner("hi", "--no-quota-check", FAKE_AGY_OUTPUT=OK_JSON)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.call_lines()[2].split()[0], "-p")

    def test_nested_usage_remaining_fraction_parses_without_reset_time(self):
        usage = json.dumps({"status": "SUCCESS", "command": {"data": {"groups": [{
            "name": "Gemini models",
            "buckets": [
                {"window": "5h", "remaining_fraction": 0.8, "reset_time": "later"},
                {"window": "weekly", "remaining_fraction": 0.7},
            ],
        }]}}})
        result = self.run_runner("hi", FAKE_AGY_OUTPUT=OK_JSON, FAKE_USAGE_JSON=usage)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.call_lines()[3].split()[0], "-p")

    def test_nested_usage_low_remaining_fraction_falls_back(self):
        fallback = self.make_fallback()
        usage = json.dumps({"status": "SUCCESS", "command": {"data": {"groups": [{
            "name": "3p-weekly",
            "buckets": [{"window": "weekly", "remaining_fraction": 0.05}],
        }]}}})
        result = self.run_runner(
            "hi", "--fallback-cmd", str(fallback), FAKE_USAGE_JSON=usage,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("fallback ran", result.stdout)
        self.assertIn("5% is at/below 10%", result.stderr)

    def test_agy_subprocess_disables_auto_update_by_default_and_respects_override(self):
        result = self.run_runner("hi", "--no-quota-check", FAKE_AGY_OUTPUT=OK_JSON)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(set(self.envs.read_text().splitlines()), {"true"})
        result = self.run_runner(
            "hi", "--no-quota-check", FAKE_AGY_OUTPUT=OK_JSON,
            AGY_CLI_DISABLE_AUTO_UPDATE="false",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.envs.read_text().splitlines()[-1], "false")

    def test_error_status_falls_back(self):
        fallback = self.make_fallback()
        bad = json.dumps({"status": "ERROR", "response": "", "error": "quota exceeded"})
        result = self.run_runner(
            "hi", "--fallback-cmd", str(fallback), FAKE_AGY_OUTPUT=bad, FAKE_AGY_EXIT="1",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("fallback ran", result.stdout)
        self.assertIn("agy exited 1", result.stderr)

    def test_nonzero_exit_falls_back(self):
        fallback = self.make_fallback()
        result = self.run_runner(
            "hi", "--fallback-cmd", str(fallback), FAKE_AGY_OUTPUT=OK_JSON, FAKE_AGY_EXIT="1",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("fallback ran", result.stdout)

    def test_no_fallback_returns_error(self):
        result = self.run_runner(
            "hi", "--no-fallback", FAKE_AGY_OUTPUT=json.dumps({"status": "ERROR", "error": "x"}),
            FAKE_AGY_EXIT="1",
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.log_records()[-1]["event"], "fallback_disabled")

    def test_smoke_requires_exact_ok_and_skips_quota(self):
        result = self.run_runner("--smoke", FAKE_AGY_OUTPUT=OK_JSON)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "OK")
        calls = self.call_lines()
        self.assertEqual(calls[0], "login --status")
        self.assertEqual(calls[1], "models")
        self.assertIn("-p Reply with exactly: OK", calls[2])
        self.assertIn("--model gemini-helium-low", calls[2])

    def test_smoke_bad_response_fails_without_fallback(self):
        bad = json.dumps({"status": "SUCCESS", "response": "NOPE", "error": ""})
        result = self.run_runner("--smoke", FAKE_AGY_OUTPUT=bad)
        self.assertEqual(result.returncode, 1)
        self.assertIn("expected 'OK'", result.stderr)

    def test_smoke_rejects_prompt(self):
        result = self.run_runner("--smoke", "extra")
        self.assertEqual(result.returncode, 2)

    def test_missing_prompt_usage_error(self):
        result = self.run_runner()
        self.assertEqual(result.returncode, 2)
        self.assertIn("missing prompt", result.stderr)

    def test_source_has_no_token_extraction_or_permission_bypass(self):
        text = RUNNER.read_text()
        for forbidden in ("oauth", "access_token", "refresh_token", "bearer",
                          "dangerously-skip-permissions"):
            self.assertNotIn(forbidden, text.lower())


if __name__ == "__main__":
    unittest.main()
