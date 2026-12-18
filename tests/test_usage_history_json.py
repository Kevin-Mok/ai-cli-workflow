"""Usage history JSON exporter tests: schema, backfill, idempotency, privacy."""
import contextlib
import io
import json
import os
import runpy
import sqlite3
import tempfile
import unittest
import unittest.mock
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

SCRIPT = Path(__file__).resolve().parents[1] / "dot_local/bin/executable_ai-pace"
TORONTO = ZoneInfo("America/Toronto")


def ts_local(text):
    return int(datetime.fromisoformat(text).replace(tzinfo=TORONTO).timestamp() * 1000)


def token_row(created_ms, provider, model, input=0, output=0, reasoning=0,
              cache_read=0, cache_write=0, finish="tool-calls"):
    return json.dumps({
        "time": {"created": created_ms},
        "model": {"id": model, "providerID": provider, "variant": "low"},
        "finish": finish,
        "tokens": {
            "input": input, "output": output, "reasoning": reasoning,
            "cache": {"read": cache_read, "write": cache_write},
        },
        "content": [{"type": "text", "text": "SECRET_PROMPT /home/kevin/linux-config"}],
    })


def free_limit_row(created_ms, retry_ms, with_model=True):
    obj = {
        "time": {"created": created_ms},
        "finish": "error",
        "error": {
            "type": "provider.quota",
            "message": "Free usage limit reached. org_SECRETWORKSPACE123",
            "status": 429,
            "response": {"body": json.dumps({"error": {
                "type": "FreeLimitGoActiveError",
                "message": "Free usage limit reached."}})},
            "retryAfterMs": retry_ms,
        },
    }
    if with_model:
        obj["model"] = {"id": "deepseek-v4.1-flash-free", "providerID": "opencode"}
    return json.dumps(obj)


def quota_payload():
    return {"providers": [
        {"provider": "claude", "windows": [
            {"id": "five_hour", "percentRemaining": 100},
            {"id": "seven_day", "percentRemaining": 63}]},
        {"provider": "zai", "windows": [
            {"id": "five_hour", "percentRemaining": 100},
            {"id": "weekly", "percentRemaining": 59}]},
        {"provider": "codex", "windows": [
            {"id": "window:720h", "percentRemaining": 79}]},
        {"provider": "opencode-go", "windows": [
            {"id": "rolling", "percentRemaining": 94},
            {"id": "weekly", "percentRemaining": 52},
            {"id": "monthly", "percentRemaining": 57}]},
    ]}


class UsageHistoryJsonTest(unittest.TestCase):
    def setUp(self):
        self.mod = runpy.run_path(str(SCRIPT))
        self.now = datetime(2026, 12, 15, 21, 0, tzinfo=TORONTO).timestamp()
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.db_path = self.root / "opencode.db"
        rows = [
            # 2026-12-12 22:30 Toronto: local date stays 2026-12-12.
            (ts_local("2026-12-12T22:30:00"), token_row(
                ts_local("2026-12-12T22:30:00"), "opencode-go",
                "deepseek-v4.1-flash", input=100, finish="stop")),
            # Day 1: paid DeepSeek, Kimi, free successes.
            (ts_local("2026-12-13T15:00:00"), token_row(
                ts_local("2026-12-13T15:00:00"), "opencode-go",
                "deepseek-v4.1-flash", input=1_000_000, cache_read=2_000_000,
                output=100_000, reasoning=50_000, finish="stop")),
            (ts_local("2026-12-13T16:00:00"), token_row(
                ts_local("2026-12-13T16:00:00"), "opencode-go",
                "kimi-k3.1-pro", input=1_000_000, cache_read=500_000,
                output=100_000, finish="stop")),
            (ts_local("2026-12-13T17:00:00"), token_row(
                ts_local("2026-12-13T17:00:00"), "opencode",
                "deepseek-v4.1-flash-free", input=200, cache_read=50,
                output=25, finish="stop")),
            # Day 2: free before hit, duplicate/twin limit rows, paid fallback,
            # later free success clears cooldown (20 minutes).
            (ts_local("2026-12-14T09:00:00"), token_row(
                ts_local("2026-12-14T09:00:00"), "opencode",
                "deepseek-v4.1-flash-free", input=60, output=40, finish="stop")),
            (ts_local("2026-12-14T10:00:00"), free_limit_row(
                ts_local("2026-12-14T10:00:00"), 3_600_000, True)),
            (ts_local("2026-12-14T10:00:00"), free_limit_row(
                ts_local("2026-12-14T10:00:00"), 3_600_000, True)),
            (ts_local("2026-12-14T10:00:00"), free_limit_row(
                ts_local("2026-12-14T10:00:00"), 3_600_000, False)),
            (ts_local("2026-12-14T10:10:00"), token_row(
                ts_local("2026-12-14T10:10:00"), "opencode-go",
                "deepseek-v4.1-flash", input=10_000, output=1_000, finish="stop")),
            (ts_local("2026-12-14T10:20:00"), token_row(
                ts_local("2026-12-14T10:20:00"), "opencode",
                "deepseek-v4.1-flash-free", input=30, output=20, finish="stop")),
            # Prompt/privacy row with sensitive content.
            (ts_local("2026-12-14T11:00:00"), json.dumps({
                "time": {"created": ts_local("2026-12-14T11:00:00")},
                "text": ("SECRET_PROMPT /home/kevin/linux-config linux-config "
                         "session title: private-session-title "
                         "wrk_SESSION123 sk-SECRETAPIKEY999 org_SECRETWORKSPACE123"),
            })),
            # Today: one free step and one paid Go step.
            (ts_local("2026-12-15T20:00:00"), token_row(
                ts_local("2026-12-15T20:00:00"), "opencode",
                "deepseek-v4.1-flash-free", input=10, output=5, finish="stop")),
            (ts_local("2026-12-15T20:30:00"), token_row(
                ts_local("2026-12-15T20:30:00"), "opencode-go",
                "deepseek-v4.1-flash", input=100_000, output=10_000,
                finish="tool-calls")),
        ]
        db = sqlite3.connect(self.db_path)
        db.execute("CREATE TABLE session_message (time_created INTEGER, data TEXT)")
        db.executemany("INSERT INTO session_message VALUES (?, ?)", rows)
        db.commit()
        db.close()

    def build(self, now=None, existing=None, quota=None):
        return self.mod["build_usage_history"](
            now or self.now, db_path=str(self.db_path),
            quota=quota if quota is not None else quota_payload(),
            existing=existing)

    def test_schema_backfill_tokens_and_quota_eod(self):
        data = self.build()
        self.assertEqual(set(data), {"meta", "daily", "free_limit_events"})
        meta = data["meta"]
        self.assertEqual(meta["schema_version"], 1)
        self.assertEqual(meta["earliest_date"], "2026-12-12")
        self.assertEqual(meta["latest_date"], "2026-12-15")
        self.assertEqual(meta["total_days_recorded"], 4)
        self.assertIn("USD", meta["currency_note"])
        self.assertTrue(meta["last_updated_utc"].endswith("+00:00"))

        # Local Toronto date boundary (UTC Dec 13 03:30 -> Dec 12 Toronto).
        self.assertEqual(list(data["daily"]), [
            "2026-12-12", "2026-12-13", "2026-12-14", "2026-12-15"])

        day1 = data["daily"]["2026-12-13"]
        ds = day1["by_model"]["opencode-go/deepseek-v4.1-flash"]
        self.assertEqual(ds["steps"], 1)
        self.assertEqual(ds["uncached_in"], 1_000_000)
        self.assertEqual(ds["cached_in"], 2_000_000)
        self.assertEqual(ds["out"], 150_000)
        self.assertAlmostEqual(ds["est_allowance_usd"], 0.246, places=6)
        kimi = day1["by_model"]["opencode-go/kimi-k3.1-pro"]
        self.assertAlmostEqual(kimi["est_allowance_usd"], 3.1, places=6)
        free = day1["by_model"]["opencode/deepseek-v4.1-flash-free"]
        self.assertEqual(free["est_allowance_usd"], 0.0)
        self.assertEqual(day1["free_pool"], {
            "steps": 1, "tokens": 275, "exhaustion_hits": 0,
            "fallback_minutes": 0.0})

        day2 = data["daily"]["2026-12-14"]
        self.assertEqual(day2["free_pool"]["steps"], 2)
        self.assertEqual(day2["free_pool"]["tokens"], 150)
        self.assertEqual(day2["free_pool"]["exhaustion_hits"], 1)
        self.assertAlmostEqual(day2["free_pool"]["fallback_minutes"], 20.0, places=2)

        self.assertEqual(day1["quota_eod"], {
            "go_5h_pct": None, "go_7d_pct": None, "go_30d_pct": None,
            "claude_5h_pct": None, "claude_7d_pct": None,
            "zai_7d_pct": None, "codex_30d_pct": None})
        today = data["daily"]["2026-12-15"]["quota_eod"]
        self.assertEqual(today, {
            "go_5h_pct": 94.0, "go_7d_pct": 52.0, "go_30d_pct": 57.0,
            "claude_5h_pct": 100.0, "claude_7d_pct": 63.0,
            "zai_7d_pct": 59.0, "codex_30d_pct": 79.0})

    def test_free_limit_events_dedupe_and_before_hit_counts(self):
        data = self.build()
        events = data["free_limit_events"]
        self.assertEqual(len(events), 1)
        event = events[0]
        self.assertEqual(set(event), {
            "timestamp_utc", "retry_after_ms",
            "free_steps_before_hit", "free_tokens_before_hit"})
        self.assertEqual(event["retry_after_ms"], 3_600_000)
        self.assertEqual(event["free_steps_before_hit"], 1)
        self.assertEqual(event["free_tokens_before_hit"], 100)
        parsed = datetime.fromisoformat(event["timestamp_utc"])
        self.assertEqual(parsed.tzinfo, timezone.utc)
        self.assertEqual(parsed.astimezone(TORONTO).strftime("%H:%M"), "10:00")

    def test_privacy_gate_strips_secrets_paths_titles_workspaces_and_keys(self):
        text = json.dumps(self.build(), indent=2, sort_keys=True)
        for secret in ("SECRET_PROMPT", "/home/kevin", "linux-config",
                       "private-session-title", "wrk_SESSION123",
                       "sk-SECRETAPIKEY999", "org_SECRETWORKSPACE123",
                       "SECRETWORKSPACE123", "Free usage limit"):
            self.assertNotIn(secret, text)

    def test_exporter_is_deterministic_with_newline_and_indent(self):
        out = self.root / "data" / "usage-history.json"
        rc = self.mod["export_usage_history"](
            str(out), now=self.now, db_path=str(self.db_path),
            quota=quota_payload())
        self.assertEqual(rc, 0)
        raw = out.read_text()
        self.assertTrue(raw.endswith("\n"))
        data = json.loads(raw)
        self.assertEqual(raw, json.dumps(data, indent=2, sort_keys=True) + "\n")

    def test_rerun_updates_today_preserves_closed_days_and_dedupes_events(self):
        out = self.root / "usage-history.json"
        self.mod["export_usage_history"](
            str(out), now=self.now, db_path=str(self.db_path),
            quota=quota_payload())
        first = json.loads(out.read_text())
        first_raw = out.read_text()

        # Idle rerun five minutes later: no churn at all (same content + timestamp).
        self.mod["export_usage_history"](
            str(out), now=self.now + 300, db_path=str(self.db_path),
            quota=quota_payload())
        self.assertEqual(out.read_text(), first_raw)
        self.assertEqual(json.loads(out.read_text())["meta"]["last_updated_utc"],
                         first["meta"]["last_updated_utc"])

        # Append duplicate free-limit row + new today row, rerun five minutes later.
        db = sqlite3.connect(self.db_path)
        db.execute("INSERT INTO session_message VALUES (?, ?)", (
            ts_local("2026-12-14T10:00:00"),
            free_limit_row(ts_local("2026-12-14T10:00:00"), 3_600_000, True)))
        db.execute("INSERT INTO session_message VALUES (?, ?)", (
            ts_local("2026-12-15T20:45:00"), token_row(
                ts_local("2026-12-15T20:45:00"), "opencode-go",
                "deepseek-v4.1-flash", input=50_000, output=5_000, finish="stop")))
        db.commit()
        db.close()
        self.mod["export_usage_history"](
            str(out), now=self.now + 600, db_path=str(self.db_path),
            quota=quota_payload())
        second = json.loads(out.read_text())
        self.assertNotEqual(second["meta"]["last_updated_utc"],
                            first["meta"]["last_updated_utc"])
        for day in ("2026-12-12", "2026-12-13", "2026-12-14"):
            self.assertEqual(second["daily"][day], first["daily"][day])
        self.assertEqual(len(second["free_limit_events"]), 1)
        today = second["daily"]["2026-12-15"]["by_model"]["opencode-go/deepseek-v4.1-flash"]
        self.assertEqual(today["steps"], 2)
        self.assertEqual(today["uncached_in"], 150_000)

        # Closed-day bytes unchanged in formatted file.
        first_lines = first_raw.splitlines()
        second_lines = out.read_text().splitlines()
        closed = json.dumps(first["daily"]["2026-12-13"], indent=2, sort_keys=True)
        self.assertIn(closed.splitlines()[0], first_lines)
        self.assertIn(closed.splitlines()[0], second_lines)

    def test_existing_closed_day_quota_eod_is_preserved(self):
        existing = {"daily": {"2026-12-13": {
            "quota_eod": {"go_5h_pct": 42.0, "go_7d_pct": 43.0,
                          "go_30d_pct": 44.0, "claude_5h_pct": 45.0,
                          "claude_7d_pct": 46.0, "zai_7d_pct": 47.0,
                          "codex_30d_pct": 48.0}}}}
        data = self.build(existing=existing)
        self.assertEqual(data["daily"]["2026-12-13"]["quota_eod"]["go_5h_pct"], 42.0)
        self.assertEqual(data["daily"]["2026-12-15"]["quota_eod"]["go_5h_pct"], 94.0)

    def test_cli_export_history_writes_file_without_touching_state(self):
        out = self.root / "cli-usage-history.json"
        proc = unittest.mock.Mock(stdout=json.dumps(quota_payload()), returncode=0,
                                  stderr="")
        argv = ["ai-pace", "--export-history", str(out)]
        with unittest.mock.patch.dict(os.environ, {
                "AI_PACE_OPENCODE_DB": str(self.db_path)}), \
                unittest.mock.patch.object(self.mod["subprocess"], "run",
                                           return_value=proc), \
                unittest.mock.patch.object(self.mod["sys"], "argv", argv), \
                contextlib.redirect_stdout(io.StringIO()) as stdout:
            rc = self.mod["main"]()
        self.assertEqual(rc, 0)
        data = json.loads(out.read_text())
        self.assertEqual(data["meta"]["total_days_recorded"], 4)
        self.assertIn("usage-history", stdout.getvalue())

    def test_cli_default_export_uses_local_state_path(self):
        out = self.root / "state" / "usage-history.json"
        proc = unittest.mock.Mock(stdout=json.dumps(quota_payload()), returncode=0,
                                  stderr="")
        argv = ["ai-pace", "--export-history"]
        with unittest.mock.patch.dict(os.environ, {
                "AI_PACE_OPENCODE_DB": str(self.db_path)}), \
                unittest.mock.patch.dict(self.mod["main"].__globals__, {
                    "USAGE_HISTORY_FILE": str(out)}), \
                unittest.mock.patch.object(self.mod["subprocess"], "run",
                                           return_value=proc), \
                unittest.mock.patch.object(self.mod["sys"], "argv", argv), \
                contextlib.redirect_stdout(io.StringIO()):
            rc = self.mod["main"]()
        self.assertEqual(rc, 0)
        self.assertTrue(out.exists())
        self.assertEqual(json.loads(out.read_text())["meta"]["total_days_recorded"], 4)
        self.assertFalse((self.root / "data" / "usage-history.json").exists())


if __name__ == "__main__":
    unittest.main()
