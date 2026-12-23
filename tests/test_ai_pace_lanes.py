"""ai-pace lane, MiniMax benchmark, and Firstmate routing regressions."""
import contextlib
import io
import json
import os
import runpy
import sqlite3
import subprocess
import tempfile
import unittest
import unittest.mock
from datetime import datetime, timezone
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "dot_local/bin/executable_ai-pace"
ROUTER = Path(__file__).resolve().parents[1] / "dot_local/bin/executable_fm-model-router"


def quota_with_cursor():
    return {"providers": [
        {"provider": "cursor", "windows": [
            {"id": "included_usage", "percentRemaining": 100,
             "resetsAt": "2026-12-16T20:00:00+00:00",
             "pace": {"burnMultiple": 0.1}}]},
        {"provider": "opencode-go", "windows": [
            {"id": "monthly", "percentRemaining": 80,
             "resetsAt": "2027-01-10T00:00:00+00:00",
             "pace": {"burnMultiple": 1.0}}]},
    ]}


def throttled_quota(now):
    def resets(days):
        return datetime.fromtimestamp(now + days * 86400, timezone.utc).isoformat()

    return {"providers": [
        {"provider": "claude", "windows": [
            {"id": "five_hour", "percentRemaining": 100, "resetsAt": resets(0.1),
             "pace": {"burnMultiple": 0}},
            {"id": "seven_day", "percentRemaining": 70, "resetsAt": resets(3),
             "pace": {"burnMultiple": 0.5}}]},
        {"provider": "zai", "windows": [
            {"id": "weekly", "percentRemaining": 50, "resetsAt": resets(6),
             "pace": {"burnMultiple": 3.5}}]},
        {"provider": "codex", "windows": [
            {"id": "window:720h", "percentRemaining": 80, "resetsAt": resets(27),
             "pace": {"burnMultiple": 1.5}}]},
        {"provider": "opencode-go", "windows": [
            {"id": "monthly", "percentRemaining": 50, "resetsAt": resets(20),
             "pace": {"burnMultiple": 2.0}}]},
    ]}


class AiPaceCursorRemovalTest(unittest.TestCase):
    def setUp(self):
        self.mod = runpy.run_path(str(SCRIPT))
        self.now = datetime(2026, 12, 14, 17, 0, tzinfo=timezone.utc).timestamp()
        self.local = datetime.fromtimestamp(self.now, self.mod["TORONTO"])
        db_tmp = tempfile.TemporaryDirectory()
        self.addCleanup(db_tmp.cleanup)
        patcher = unittest.mock.patch.dict(
            os.environ,
            {"AI_PACE_OPENCODE_DB": str(Path(db_tmp.name) / "missing.db")})
        patcher.start()
        self.addCleanup(patcher.stop)

    def quota_table(self, mod, state):
        text = mod["render"](state, plain=True)
        lines = [line for line in text.split("\n\n")
                 if any(item.startswith("  Lane") for item in line.splitlines())][0]
        lines = [line for line in lines.splitlines() if line.strip()]
        sep = next(i for i, line in enumerate(lines) if line.strip().startswith("-----"))
        return lines[sep + 1:]

    def test_cursor_lane_not_reported(self):
        state = self.mod["build"](self.now, self.local, quota_with_cursor())
        providers = [lane["provider"] for lane in state["lanes"]]
        self.assertNotIn("cursor", providers)
        self.assertNotIn("cursor", self.mod["BEST_FOR"])

    def test_editor_never_selects_cursor_free(self):
        state = self.mod["build"](self.now, self.local, quota_with_cursor())
        editor = state["roles"]["editor"]
        self.assertNotIn("cursor", editor["model"].lower())
        self.assertNotIn("cursor", editor["abbr"].lower())
        self.assertTrue(editor["command"].startswith("opencode --model "))
        self.assertEqual(state["recommendations"]["editor_quick_coding"]["model"],
                         editor["model"])

    def test_render_shows_real_lanes_only(self):
        state = self.mod["build"](self.now, self.local, quota_with_cursor())
        output = self.mod["render"](state, plain=True)
        self.assertNotIn("Zen Free", output)
        self.assertNotIn("Zen:", output)
        self.assertNotIn(self.mod["FREE_VISION"], output)
        self.assertIn("oc-free", output)

    def test_render_folds_context_into_table_without_header_or_notices(self):
        state = self.mod["build"](self.now, self.local, throttled_quota(self.now))
        output = self.mod["render"](state, plain=True)
        self.assertNotIn("Informational", output)
        self.assertNotIn("ai-pace  \u00b7", output)
        self.assertNotIn("Context", output)
        self.assertNotIn("Item", output)
        self.assertNotIn("# Quota & routing", output)
        self.assertNotIn(state["toronto"], output)
        self.assertNotIn("off-peak 0.5x", output)
        self.assertNotIn("\U0001f319", output)
        for column in ("Lane", "Best for", "Use now", "Left", "Resets",
                       "Pace", "tok/24h", "Status"):
            self.assertIn(column, output)
        table = self.quota_table(self.mod, state)
        text = "\n".join(table)
        self.assertIn("2.5%/d", text)
        for expected in ("23.3%/d", "8.3%/d", "3.0%/d"):
            self.assertIn(expected, text)
        self.assertNotIn("sust ", text)
        self.assertNotIn("$/day", text)
        self.assertNotIn("track:", text)
        free_line = next(line for line in table if "oc-free" in line)
        self.assertNotIn("no tokens", free_line)
        self.assertNotIn("  Item", output)
        # Column headers are left aligned in their own columns and wrap.
        lines = output.splitlines()
        header = next(line for line in lines if "Lane" in line and "Best for" in line)
        self.assertTrue(header.startswith("  Lane"))
        pace_start = header.index("Pace")
        tok_line = next(line for line in lines if "tok/24h" in line)
        self.assertEqual(tok_line[pace_start:pace_start + 7], "tok/24h")
        colored = self.mod["render"](state, plain=False, color=False)
        for line in colored.splitlines():
            self.assertLessEqual(self.mod["dwidth"](line), 120, line)

    def test_cutoff_warning_is_not_rendered(self):
        now = datetime(2026, 12, 14, 19, 35, tzinfo=timezone.utc).timestamp()
        local = datetime.fromtimestamp(now, self.mod["TORONTO"])
        state = self.mod["build"](now, local, throttled_quota(now))
        output = self.mod["render"](state, plain=True)
        self.assertNotIn("Save Opus for 20:30 Firstmate", output)
        self.assertNotIn("Critical", output)
        self.assertNotIn("→ use", output)
        self.assertTrue(output.startswith("  Lane"))

    def test_kimi_debug_block_is_flag_gated(self):
        state = self.mod["build"](self.now, self.local, benchmark_quota(self.now, five_hour=50))
        default = self.mod["render"](state, plain=True)
        self.assertNotIn("MiniMax", default)
        self.assertNotIn("Kimi", default)
        debug = self.mod["render"](state, plain=True, debug=True)
        self.assertIn("MiniMax", debug)
        self.assertIn("Kimi", debug)

    def test_quota_table_budgets_every_window(self):
        state = self.mod["build"](self.now, self.local, benchmark_quota(self.now, five_hour=0, monthly=59))
        for debug in (False, True):
            output = self.mod["render"](state, plain=True, debug=debug)
            table = next(block for block in output.split("\n\n")
                         if any(line.startswith("  oc ") for line in block.splitlines()))
            lines = table.splitlines()
            idx = next(i for i, line in enumerate(lines)
                       if line.startswith("  oc "))
            block = [lines[idx]]
            for line in lines[idx + 1:]:
                if line.startswith("  ") and not line.startswith("    ") and line.strip():
                    break
                block.append(line)
            go = "\n".join(block)
            self.assertIn("5h 0%", go)
            self.assertIn("7d 100%", go)
            self.assertIn("30d 59%", go)
            self.assertIn("5h 0m", go)
            self.assertNotIn("in 5h", go)
            # Each budget window keeps its own reset on the same table line.
            weekly = next(line for line in block if "7d 100%" in line)
            self.assertIn("7d 0h", weekly)
            self.assertNotIn("5h 0m", weekly)
            monthly = next(line for line in block if "30d 59%" in line)
            self.assertIn("29d", monthly)
            self.assertNotIn("5h 0m", monthly)
            self.assertEqual([line for line in output.splitlines() if len(line) > 120], [])


class AiPaceResetClockTest(unittest.TestCase):
    def setUp(self):
        self.mod = runpy.run_path(str(SCRIPT))
        self.now = datetime(2026, 12, 14, 17, 0, tzinfo=timezone.utc).timestamp()
        self.local = datetime.fromtimestamp(self.now, self.mod["TORONTO"])
        db_tmp = tempfile.TemporaryDirectory()
        self.addCleanup(db_tmp.cleanup)
        patcher = unittest.mock.patch.dict(
            os.environ,
            {"AI_PACE_OPENCODE_DB": str(Path(db_tmp.name) / "missing.db")})
        patcher.start()
        self.addCleanup(patcher.stop)

    def ts(self, iso):
        return datetime.fromisoformat(iso).timestamp()

    def quota_table(self, mod, state):
        text = mod["render"](state, plain=True)
        lines = [line for line in text.split("\n\n")
                 if any(item.startswith("  Lane") for item in line.splitlines())][0]
        lines = [line for line in lines.splitlines() if line.strip()]
        sep = next(i for i, line in enumerate(lines) if line.strip().startswith("-----"))
        return lines[sep + 1:]

    def test_table_always_uses_duration_for_resets(self):
        def resets(iso):
            return iso
        quota = {"providers": [
            {"provider": "claude", "windows": [
                {"id": "five_hour", "percentRemaining": 90,
                 "resetsAt": resets("2026-12-14T19:00:00+00:00"),
                 "pace": {"burnMultiple": 0.2}},
                {"id": "seven_day", "percentRemaining": 50,
                 "resetsAt": resets("2026-12-15T23:00:00+00:00"),
                 "pace": {"burnMultiple": 0.5}}]},
            {"provider": "zai", "windows": [
                {"id": "five_hour", "percentRemaining": 10,
                 "resetsAt": resets("2026-12-14T17:30:00+00:00"),
                 "pace": {"burnMultiple": 0.2}},
                {"id": "weekly", "percentRemaining": 50,
                 "resetsAt": resets("2026-12-17T17:00:00+00:00"),
                 "pace": {"burnMultiple": 0.5}}]},
        ]}
        state = self.mod["build"](self.now, self.local, quota)
        table = self.quota_table(self.mod, state)
        claude = next(line for line in table if "claude" in line)
        zai = next(line for line in table if "z.ai" in line)
        claude_block = table[table.index(claude):table.index(claude) + 2]
        zai_block = table[table.index(zai):table.index(zai) + 2]
        self.assertIn("1d 6h", "\n".join(claude_block))
        self.assertNotIn("in 1d 6h", "\n".join(claude_block))
        self.assertNotIn("6pm tmr", "\n".join(claude_block))
        self.assertIn("30m", "\n".join(zai_block))
        self.assertNotIn("in 30m", "\n".join(zai_block))
        self.assertNotIn("Thu 12pm", "\n".join(zai_block))
        window = next(w for lane in state["lanes"]
                      if lane["provider"] == "claude"
                      for w in lane["windows"] if w["id"] == "seven_day")
        self.assertEqual(window["resets_in"], "in 1d 6h")


class AiPaceCodexAndOrderTest(unittest.TestCase):
    def setUp(self):
        self.mod = runpy.run_path(str(SCRIPT))
        self.now = datetime(2026, 12, 14, 17, 0, tzinfo=timezone.utc).timestamp()
        self.local = datetime.fromtimestamp(self.now, self.mod["TORONTO"])
        db_tmp = tempfile.TemporaryDirectory()
        self.addCleanup(db_tmp.cleanup)
        patcher = unittest.mock.patch.dict(
            os.environ,
            {"AI_PACE_OPENCODE_DB": str(Path(db_tmp.name) / "missing.db")})
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_codex_lane_shows_its_configured_model(self):
        with tempfile.NamedTemporaryFile("w", suffix=".toml", delete=False) as fh:
            fh.write('model = "gpt-test-codex"\n')
        with unittest.mock.patch.dict(os.environ,
                                      {"AI_PACE_CODEX_CONFIG": fh.name}):
            state = self.mod["build"](self.now, self.local, throttled_quota(self.now))
            output = self.mod["render"](state, plain=True)
        self.assertIn("gpt-test-codex", output)
        self.assertIn("Backup", output)

    def test_codex_lane_maps_five_hour_and_weekly_windows(self):
        now = self.now
        quota = {"providers": [
            {"provider": "codex", "windows": [
                {"id": "five_hour", "label": "session",
                 "percentRemaining": 97,
                 "resetsAt": datetime.fromtimestamp(
                     now + 5 * 3600, timezone.utc).isoformat(),
                 "pace": {"burnMultiple": 1.7}},
                {"id": "weekly", "label": "week",
                 "percentRemaining": 100,
                 "resetsAt": datetime.fromtimestamp(
                     now + 7 * 86400, timezone.utc).isoformat(),
                 "pace": {"burnMultiple": 0}}]},
        ]}
        state = self.mod["build"](now, self.local, quota)
        lane = next(lane for lane in state["lanes"]
                    if lane["provider"] == "codex")
        self.assertTrue(lane["available"])
        self.assertEqual([m["id"] for m in lane["windows"]],
                         ["five_hour", "weekly"])
        self.assertEqual([m["label"] for m in lane["windows"]], ["5h", "7d"])
        self.assertNotEqual(lane["status"], "UNKNOWN")
        output = self.mod["render"](state, plain=True)
        self.assertIn("codex", output)

    def test_usable_lanes_order_by_push_headroom(self):
        now = self.now
        quota = {"providers": [
            {"provider": "claude", "windows": [
                {"id": "five_hour", "percentRemaining": 90,
                 "resetsAt": datetime.fromtimestamp(
                     now + 2 * 3600, timezone.utc).isoformat(),
                 "pace": {"burnMultiple": 0.2}},
                {"id": "seven_day", "percentRemaining": 60,
                 "resetsAt": datetime.fromtimestamp(
                     now + 1.1 * 86400, timezone.utc).isoformat(),
                 "pace": {"burnMultiple": 1.5}}]},
            {"provider": "opencode-go", "windows": [
                {"id": "weekly", "percentRemaining": 80,
                 "resetsAt": datetime.fromtimestamp(
                     now + 4 * 86400, timezone.utc).isoformat(),
                 "pace": {"burnMultiple": 0.2}},
                {"id": "monthly", "percentRemaining": 70,
                 "resetsAt": datetime.fromtimestamp(
                     now + 20 * 86400, timezone.utc).isoformat(),
                 "pace": {"burnMultiple": 0.2}}]},
        ]}
        state = self.mod["build"](now, self.local, quota)
        output = self.mod["render"](state, plain=True)
        table = next(block for block in output.split("\n\n")
                     if any(line.startswith("  claude") for line in block.splitlines()))
        lines = table.splitlines()
        claude_idx = next(i for i, line in enumerate(lines)
                          if line.startswith("  claude"))
        go_idx = next(i for i, line in enumerate(lines)
                      if line.startswith("  oc "))
        claude_block = "\n".join(lines[claude_idx:go_idx]
                                 if claude_idx < go_idx else
                                 lines[claude_idx:claude_idx + 2])
        self.assertIn("Use now", claude_block)
        # go burns 0.2x, claude 1.5x: bigger headroom ranks first.
        self.assertLess(go_idx, claude_idx)

    def test_throttled_lanes_order_by_throttle_depth(self):
        state = self.mod["build"](self.now, self.local, throttled_quota(self.now))
        output = self.mod["render"](state, plain=True)
        table = output.split("Back off", 1)[1]
        # codex burns 1.5x, oc 2.0x, z.ai 3.5x: least throttled first, deepest last.
        positions = [table.index(name) for name in
                     ("codex", "oc", "z.ai")]
        self.assertEqual(positions, sorted(positions))
        self.assertIn("Throttle", output)

    def test_lane_windows_order_by_burn_depth(self):
        now = self.now
        quota = {"providers": [{"provider": "opencode-go", "windows": [
            {"id": "rolling", "percentRemaining": 100,
             "resetsAt": datetime.fromtimestamp(
                 now + 5 * 3600, timezone.utc).isoformat(),
             "pace": {"burnMultiple": 0.0}},
            {"id": "weekly", "percentRemaining": 73,
             "resetsAt": datetime.fromtimestamp(
                 now + 5 * 86400, timezone.utc).isoformat(),
             "pace": {"burnMultiple": 0.99}},
            {"id": "monthly", "percentRemaining": 18,
             "resetsAt": datetime.fromtimestamp(
                 now + 20 * 86400, timezone.utc).isoformat(),
             "pace": {"burnMultiple": 2.51}},
        ]}]}
        state = self.mod["build"](now, self.local, quota)
        lane = next(item for item in state["lanes"]
                    if item["provider"] == "opencode-go")
        self.assertEqual(lane["status"], "THROTTLE")
        # Deepest burn first: the 30d window bites, the fresh 5h window last.
        self.assertEqual([m["label"] for m in self.mod["window_budget"](lane)],
                         ["30d", "7d", "5h"])
        table = next(block for block in self.mod["render"](state, plain=True).split("\n\n")
                     if any(line.startswith("  oc ") for line in block.splitlines()))
        oc_block = table.split("  oc ", 1)[1]
        positions = [oc_block.index(label) for label in ("30d", "7d", "5h")]
        self.assertEqual(positions, sorted(positions))

    def test_use_now_column_shows_bare_models_without_flags(self):
        state = self.mod["build"](self.now, self.local, throttled_quota(self.now))
        table = next(block for block in self.mod["render"](state, plain=True).split("\n\n")
                     if any(line.startswith("  claude") for line in block.splitlines()))
        self.assertIn("opus", table)
        self.assertNotIn("claude/", table)
        self.assertIn(self.mod["ZAI"].split("/", 1)[1], table)
        self.assertNotIn("zai-coding-plan/", table)
        self.assertIn(self.mod["GO_FLASH"].split("/", 1)[1].replace(
            "deepseek-v4.1-flash", "ds-1214"), table)
        self.assertNotIn("opencode-go/", table)
        self.assertNotIn(" -p", table)
        self.assertNotIn(" high ", table)
        self.assertNotIn(" low ", table)


def benchmark_quota(now, five_hour=100, monthly=100):
    def reset(seconds):
        return datetime.fromtimestamp(now + seconds, timezone.utc).isoformat()

    return {"providers": [{"provider": "opencode-go", "windows": [
        {"id": "rolling", "percentRemaining": five_hour,
         "resetsAt": reset(5 * 3600), "pace": {"burnMultiple": 1.0}},
        {"id": "weekly", "percentRemaining": 100,
         "resetsAt": reset(7 * 86400), "pace": {"burnMultiple": 1.0}},
        {"id": "monthly", "percentRemaining": monthly,
         "resetsAt": reset(29 * 86400), "pace": {"burnMultiple": 1.0}},
    ]}]}


def message_row(now, model, input_tokens=0, output_tokens=0, age_hours=1,
                cache_read=0, cache_write=0, reasoning=0):
    provider, model_id = model.split("/", 1)
    data = {
        "model": {"providerID": provider, "id": model_id},
        "tokens": {
            "input": input_tokens,
            "output": output_tokens,
            "reasoning": reasoning,
            "cache": {"read": cache_read, "write": cache_write},
        },
        "cost": 0,
    }
    return int((now - age_hours * 3600) * 1000), json.dumps(data)


class AiPaceClaudeLocalPaceTest(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 16, 17, 0, tzinfo=timezone.utc).timestamp()
        self.local = datetime.fromtimestamp(self.now, timezone.utc)

    def write_transcript(self, root, rows):
        path = Path(root) / "project" / "session.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w") as fh:
            for row in rows:
                fh.write(json.dumps(row) + "\n")

    def assistant_row(self, ts, msg_id, model="claude-sonnet-5-5", inp=0,
                      out=0, cache_read=0, cache_write=0):
        return {
            "type": "assistant",
            "timestamp": datetime.fromtimestamp(ts, timezone.utc).isoformat(),
            "message": {
                "id": msg_id, "model": model,
                "usage": {
                    "input_tokens": inp, "output_tokens": out,
                    "cache_read_input_tokens": cache_read,
                    "cache_creation_input_tokens": cache_write,
                },
            },
        }

    def claude_quota(self, rem=50, reset_days=4, burn=None):
        return {"providers": [{"provider": "claude", "windows": [
            {"id": "seven_day", "percentRemaining": rem,
             "resetsAt": datetime.fromtimestamp(
                 self.now + reset_days * 86400, timezone.utc).isoformat(),
             "pace": {"burnMultiple": burn}}]}]}

    def test_load_claude_usage_dedupes_and_weights_models(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.write_transcript(tmp, [
                self.assistant_row(self.now - 120, "dup", inp=1000, out=100),
                self.assistant_row(self.now - 60, "dup", inp=1000, out=100),
                self.assistant_row(self.now - 30, "opus", model="claude-opus-5-5",
                                   inp=1000, out=100),
                {"type": "assistant", "timestamp":
                 datetime.fromtimestamp(self.now - 10, timezone.utc).isoformat(),
                 "message": {"id": "syn", "model": "<synthetic>",
                             "usage": {"input_tokens": 9999}}},
            ])
            with unittest.mock.patch.dict(
                    os.environ, {"AI_PACE_CLAUDE_PROJECTS": tmp}):
                mod = runpy.run_path(str(SCRIPT))
                usage = mod["load_claude_usage"](self.now)
        self.assertTrue(usage["available"])
        events = usage["events"]
        self.assertEqual(len(events), 2)
        self.assertAlmostEqual(events[0][1], 3.0 / 1e6 * 1000 + 15.0 / 1e6 * 100)
        self.assertAlmostEqual(events[1][1], 15.0 / 1e6 * 1000 + 75.0 / 1e6 * 100)

    def test_stale_claude_pace_uses_local_usage_projection(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.write_transcript(tmp, [
                self.assistant_row(self.now - 2 * 86400, "old", inp=2000),
                self.assistant_row(self.now - 3600, "recent", inp=8000),
            ])
            with tempfile.TemporaryDirectory() as db_tmp:
                with unittest.mock.patch.dict(os.environ, {
                        "AI_PACE_CLAUDE_PROJECTS": tmp,
                        "AI_PACE_OPENCODE_DB": str(Path(db_tmp) / "missing.db")}):
                    mod = runpy.run_path(str(SCRIPT))
                    state = mod["build"](
                        self.now, self.local, self.claude_quota(burn=None))
                    output = mod["render"](state, plain=True)
        claude = next(lane for lane in state["lanes"]
                      if lane["provider"] == "claude")
        window = claude["windows"][0]
        self.assertEqual(window["pace_source"], "local-claude")
        self.assertAlmostEqual(window["burn_multiple"], 3.2, places=2)
        self.assertAlmostEqual(window["projected_remaining_pct"], -110.0, places=1)
        self.assertEqual(claude["status"], "THROTTLE")
        self.assertIn("3.2x fast", output)

    def test_fresh_claude_pace_overrides_local_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.write_transcript(tmp, [
                self.assistant_row(self.now - 2 * 86400, "old", inp=2000),
                self.assistant_row(self.now - 3600, "recent", inp=8000),
            ])
            with tempfile.TemporaryDirectory() as db_tmp:
                with unittest.mock.patch.dict(os.environ, {
                        "AI_PACE_CLAUDE_PROJECTS": tmp,
                        "AI_PACE_OPENCODE_DB": str(Path(db_tmp) / "missing.db")}):
                    mod = runpy.run_path(str(SCRIPT))
                    state = mod["build"](
                        self.now, self.local, self.claude_quota(burn=0.42))
        window = next(lane for lane in state["lanes"]
                      if lane["provider"] == "claude")["windows"][0]
        self.assertEqual(window["burn_multiple"], 0.42)
        self.assertNotEqual(window.get("pace_source"), "local-claude")

    def test_missing_claude_transcripts_leave_pace_unknown(self):
        with tempfile.TemporaryDirectory() as db_tmp:
            with unittest.mock.patch.dict(os.environ, {
                    "AI_PACE_CLAUDE_PROJECTS": str(
                        Path(db_tmp) / "missing-claude"),
                    "AI_PACE_OPENCODE_DB": str(Path(db_tmp) / "missing.db")}):
                mod = runpy.run_path(str(SCRIPT))
                state = mod["build"](
                    self.now, self.local, self.claude_quota(burn=None))
        window = next(lane for lane in state["lanes"]
                      if lane["provider"] == "claude")["windows"][0]
        self.assertIsNone(window["burn_multiple"])


class AiPaceMiniMaxBenchmarkTest(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 14, 17, 0, tzinfo=timezone.utc).timestamp()
        self.local = datetime.fromtimestamp(self.now, timezone.utc)
        # Never read the live OpenCode DB: default to a missing temp path.
        db_tmp = tempfile.TemporaryDirectory()
        self.addCleanup(db_tmp.cleanup)
        patcher = unittest.mock.patch.dict(
            os.environ, {"AI_PACE_OPENCODE_DB": str(Path(db_tmp.name) / "missing.db")})
        patcher.start()
        self.addCleanup(patcher.stop)

    def load_with_rows(self, rows, quota=None, dashboard=False):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        db_path = Path(tmp.name) / "opencode.db"
        db = sqlite3.connect(db_path)
        db.execute("CREATE TABLE session_message (time_created INTEGER, data TEXT)")
        db.executemany("INSERT INTO session_message VALUES (?, ?)", rows)
        db.commit()
        db.close()
        with unittest.mock.patch.dict(os.environ, {"AI_PACE_OPENCODE_DB": str(db_path)}):
            mod = runpy.run_path(str(SCRIPT))
            workload = mod["load_opencode_workload"](self.now)
            if dashboard:
                return mod, mod["build"](
                    self.now, self.local, quota or benchmark_quota(self.now))
        bench = mod["build_kimi_bench"](
            self.now, self.local, quota or benchmark_quota(self.now), workload)
        return mod, bench

    def test_go_pace_uses_worst_of_1214_spend_and_quota_burn(self):
        def resets(seconds):
            return datetime.fromtimestamp(
                self.now + seconds, timezone.utc).isoformat()

        quota = {"providers": [{"provider": "opencode-go", "windows": [
            {"id": "rolling", "percentRemaining": 89,
             "resetsAt": resets(5 * 3600), "pace": {"burnMultiple": 0.1}},
            {"id": "weekly", "percentRemaining": 50,
             "resetsAt": resets(3 * 86400), "pace": {"burnMultiple": 0.2}},
            {"id": "monthly", "percentRemaining": 35,
             "resetsAt": resets(23 * 86400), "pace": {"burnMultiple": 2.47}},
        ]}]}
        rows = [
            message_row(self.now, "opencode-go/kimi-k3.1-pro",
                        input_tokens=4_000_000, age_hours=2),
            message_row(self.now, "opencode-go/deepseek-v4.1-flash",
                        input_tokens=10_000, age_hours=1),
            message_row(self.now, "opencode/deepseek-v4.1-flash-free",
                        input_tokens=50_000_000, age_hours=1),
        ]
        mod, state = self.load_with_rows(
            rows, quota=quota, dashboard=True)
        go = next(lane for lane in state["lanes"]
                  if lane["provider"] == "opencode-go")
        by_id = {w["id"]: w for w in go["windows"]}
        self.assertEqual(by_id["rolling"]["remaining_pct"], 89.0)
        self.assertEqual(by_id["weekly"]["remaining_pct"], 50.0)
        self.assertEqual(by_id["monthly"]["remaining_pct"], 35.0)
        self.assertEqual(by_id["monthly"]["burn_multiple"], 2.47)
        self.assertEqual(by_id["monthly"]["pace_source"], "quota")
        self.assertEqual(by_id["monthly"]["status"], "THROTTLE")
        self.assertEqual(go["status"], "THROTTLE")
        self.assertEqual(mod["lane_pace"](go), 2.47)
        self.assertIn("2.5x fast", mod["render"](state, plain=True))

    def test_go_lane_throttles_when_worst_burn_is_5h(self):
        def resets(seconds):
            return datetime.fromtimestamp(
                self.now + seconds, timezone.utc).isoformat()

        quota = {"providers": [{"provider": "opencode-go", "windows": [
            {"id": "rolling", "percentRemaining": 60,
             "resetsAt": resets(5 * 3600), "pace": {"burnMultiple": 3.0}},
            {"id": "weekly", "percentRemaining": 80,
             "resetsAt": resets(5 * 86400), "pace": {"burnMultiple": 0.4}},
            {"id": "monthly", "percentRemaining": 80,
             "resetsAt": resets(20 * 86400), "pace": {"burnMultiple": 0.5}},
        ]}]}
        mod, state = self.load_with_rows(
            [], quota=quota, dashboard=True)
        go = next(lane for lane in state["lanes"]
                  if lane["provider"] == "opencode-go")
        by_id = {w["id"]: w for w in go["windows"]}
        self.assertEqual(by_id["rolling"]["burn_multiple"], 3.0)
        self.assertEqual(by_id["rolling"]["status"], "THROTTLE")
        self.assertEqual(go["status"], "THROTTLE")
        self.assertEqual(mod["lane_pace"](go), 3.0)
        output = mod["render"](state, plain=True)
        self.assertIn("3.0x fast", output)
        self.assertIn("Throttle", output)

    def test_lane_status_uses_worst_session_window_burn(self):
        def resets(seconds):
            return datetime.fromtimestamp(
                self.now + seconds, timezone.utc).isoformat()

        quota = {"providers": [{"provider": "claude", "windows": [
            {"id": "five_hour", "percentRemaining": 70,
             "resetsAt": resets(4 * 3600), "pace": {"burnMultiple": 3.0}},
            {"id": "seven_day", "percentRemaining": 90,
             "resetsAt": resets(5 * 86400), "pace": {"burnMultiple": 0.4}},
        ]}]}
        mod, state = self.load_with_rows(
            [], quota=quota, dashboard=True)
        claude = next(lane for lane in state["lanes"]
                      if lane["provider"] == "claude")
        self.assertEqual(claude["status"], "THROTTLE")
        self.assertEqual(mod["lane_pace"](claude), 3.0)

    def test_pace_rows_show_push_rate_per_window(self):
        def resets(seconds):
            return datetime.fromtimestamp(
                self.now + seconds, timezone.utc).isoformat()

        quota = {"providers": [{"provider": "claude", "windows": [
            {"id": "five_hour", "percentRemaining": 70,
             "resetsAt": resets(4 * 3600), "pace": {"burnMultiple": 0.26}},
            {"id": "seven_day", "percentRemaining": 90,
             "resetsAt": resets(5 * 86400), "pace": {"burnMultiple": 0.34}},
        ]}]}
        mod, state = self.load_with_rows(
            [], quota=quota, dashboard=True)
        claude = next(lane for lane in state["lanes"]
                      if lane["provider"] == "claude")
        row = next(r for r in mod["assemble_rows"](state)["all_rows"]
                   if not isinstance(r, tuple) and r["lane"] is claude)
        self.assertEqual(len(row["pace"]), len(row["left"]))
        self.assertEqual(row["pace"][0], "push 3.8x")
        self.assertEqual(row["pace"][1], "push 2.9x")
        # The single `Burn` column carries each window's own rate: `%/h` on
        # the `5h` line, `%/d` on `7d`.
        self.assertEqual(row["rate"], ["17.5%/h", "18.0%/d"])
        output = mod["render"](state, plain=True)
        self.assertIn("push 3.8x", output)
        self.assertIn("push 2.9x", output)
        cards = mod["render_mobile"](state, width=44, plain=True)
        self.assertIn("push 3.8x", cards)
        self.assertIn("push 2.9x", cards)

    def test_pace_shows_numeric_hammer_headroom(self):
        mod = runpy.run_path(str(SCRIPT))
        self.assertEqual(mod["pace_text"](None), "\u2014")
        self.assertEqual(mod["pace_text"](0.5), "slow 0.5x")
        self.assertEqual(mod["pace_advice"](0.5), "push 2.0x")
        self.assertEqual(mod["pace_advice"](0.2), "push 5.0x")
        self.assertEqual(mod["pace_advice"](0), "full headroom")
        self.assertEqual(mod["pace_text"](1.0), "on pace 1.0x")
        self.assertEqual(mod["pace_advice"](1.0), "hold")
        self.assertEqual(mod["window_pace_text"]({"burn_multiple": 1.0}),
                         "on pace 1.0x")
        self.assertEqual(mod["window_pace_text"]({"burn_multiple": 2.0}),
                         "2.0x fast")
        self.assertEqual(mod["pace_text"](2.0), "2.0x fast")
        self.assertEqual(mod["pace_advice"](2.0), "ease off")
        self.assertEqual(mod["allowance_text"](0.9), "0.9%/d \u00b7 0.04%/h")
        self.assertEqual(mod["allowance_text"](13.6), "13.6%/d \u00b7 0.57%/h")
        self.assertEqual(mod["allowance_text"](240), "240.0%/d \u00b7 10.0%/h")
        state = mod["build"](self.now, self.local, throttled_quota(self.now))
        output = mod["render"](state, plain=True)
        self.assertIn("push 2.0x", output)
        self.assertNotIn("slow 0.5x", output)
        self.assertIn("2.0x fast", output)
        self.assertIn("3.5x fast", output)
        self.assertNotIn("\u00b7 ease off", output)
        self.assertNotIn("\u00b7 hold", output)
        go_lines = [line for line in output.splitlines()
                    if "2.5%/d" in line]
        self.assertEqual(len(go_lines), 1, output)
        self.assertNotIn("sust ", output)
        self.assertNotIn("$1.50/", output)

    def test_daily_allowance_uses_remaining_budget_over_days_left(self):
        def resets(seconds):
            return datetime.fromtimestamp(
                self.now + seconds, timezone.utc).isoformat()

        quota = {"providers": [{"provider": "claude", "windows": [
            {"id": "seven_day", "percentRemaining": 63,
             "resetsAt": resets(29 * 3600), "pace": {"burnMultiple": 0.45}}]}]}
        mod = runpy.run_path(str(SCRIPT))
        state = mod["build"](self.now, self.local, quota)
        output = mod["render"](state, plain=True)
        self.assertIn("52.1%/d", output)
        self.assertNotIn("6.4%/d", output)

    def test_go_pace_throttles_when_actual_1214_spend_exceeds_pool(self):
        def resets(seconds):
            return datetime.fromtimestamp(
                self.now + seconds, timezone.utc).isoformat()

        quota = {"providers": [{"provider": "opencode-go", "windows": [
            {"id": "rolling", "percentRemaining": 80,
             "resetsAt": resets(5 * 3600), "pace": {"burnMultiple": 0.1}},
            {"id": "weekly", "percentRemaining": 80,
             "resetsAt": resets(5 * 86400), "pace": {"burnMultiple": 0.1}},
            {"id": "monthly", "percentRemaining": 80,
             "resetsAt": resets(16 * 86400), "pace": {"burnMultiple": 0.1}},
        ]}]}
        row = message_row(
            self.now, "opencode-go/deepseek-v4.1-flash",
            input_tokens=200_000_000, age_hours=1)
        _, state = self.load_with_rows([row], quota=quota, dashboard=True)
        go = next(lane for lane in state["lanes"]
                  if lane["provider"] == "opencode-go")
        self.assertEqual(go["status"], "THROTTLE")
        self.assertGreater(
            next(w for w in go["windows"] if w["id"] == "rolling")[
                "burn_multiple"], 1.25)

    def test_opendesign_is_default_while_free_pool_tracks(self):
        mod = runpy.run_path(str(SCRIPT))
        state = mod["build"](self.now, self.local, quota_with_cursor())
        self.assertEqual(state["roles"]["editor"]["model"], mod["OPENDESIGN_ECO"])
        self.assertEqual(state["roles"]["overflow"]["model"], mod["OPENDESIGN_ECO"])
        self.assertTrue(state["free_flash"]["enabled"])
        knobs = mod["desired_opencode_knobs"](state)
        self.assertEqual(knobs["model"], mod["OPENDESIGN_ECO"])
        self.assertEqual(knobs["small_model"], mod["OPENDESIGN_ECO"])
        self.assertEqual(knobs["general_model"], mod["FREE_FLASH"])
        self.assertEqual(knobs["explore_model"], mod["FREE_FLASH"])
        self.assertEqual(knobs["flashReasoningEffort"], "low")
        adapter = json.loads(mod["for_harness"](state, "opencode"))
        self.assertEqual(adapter["model"], mod["OPENDESIGN_ECO"])
        self.assertEqual(adapter["small_model"], mod["OPENDESIGN_ECO"])
        adapter_flash = adapter.get("provider", {}).get("opencode-go", {}).get(
            "models", {}).get("deepseek-v4.1-flash", {})
        self.assertEqual(adapter_flash.get("options", {}).get("reasoningEffort"), "low")
        ctx = mod["context_block"](state)
        self.assertIn("Interactive daily driver: %s" % mod["OPENDESIGN_ECO"].replace(
            "deepseek-v4.1-flash-eco", "1214-eco"), ctx)
        self.assertIn("explicit free ds-1214: %s" % mod["FREE_FLASH"].replace(
            "deepseek-v4.1-flash-free", "1214-free"), ctx)
        self.assertIn("paid Go fallback: %s" % mod["GO_FLASH"].replace(
            "deepseek-v4.1-flash", "ds-1214"), ctx)
        self.assertIn("use ocf (free ds-1214) -> ocd (paid ds-1214)", ctx)

    def test_subagent_knobs_use_free_flash_only_while_pool_open(self):
        mod = runpy.run_path(str(SCRIPT))
        open_knobs = mod["route_knobs"]({"enabled": True, "reason": "ok"})
        self.assertEqual(open_knobs["model"], mod["OPENDESIGN_ECO"])
        self.assertEqual(open_knobs["small_model"], mod["OPENDESIGN_ECO"])
        self.assertEqual(open_knobs["general_model"], mod["FREE_FLASH"])
        self.assertEqual(open_knobs["explore_model"], mod["FREE_FLASH"])
        closed_knobs = mod["route_knobs"](
            {"enabled": False, "reason": "free Flash quota exhausted"})
        self.assertEqual(set(closed_knobs.values()), {mod["OPENDESIGN_ECO"]})

    def test_display_abbreviates_deepseek_to_ds_1214(self):
        mod = runpy.run_path(str(SCRIPT))
        state = mod["build"](self.now, self.local, quota_with_cursor())
        output = mod["render"](state, plain=True, details=True)
        self.assertNotIn("deepseek", output.lower())
        self.assertIn("ds-1214", output)
        ctx = mod["context_block"](state)
        self.assertNotIn("deepseek", ctx.lower())
        self.assertIn("paid ds-1214", ctx)
        self.assertIn("opencode/1214-free", ctx)
        self.assertIn("opendesign/1214-eco", ctx)
        self.assertEqual(state["roles"]["editor"]["model"], mod["OPENDESIGN_ECO"])

    def test_free_flash_guard_disabled_keeps_opendesign_default(self):
        mod = runpy.run_path(str(SCRIPT))
        state = mod["build"](
            self.now, self.local, quota_with_cursor(),
            free_flash={"enabled": False, "reason": "model missing from OpenCode catalog"})
        self.assertFalse(state["free_flash"]["enabled"])
        self.assertEqual(state["roles"]["editor"]["model"], mod["OPENDESIGN_ECO"])
        self.assertEqual(state["roles"]["overflow"]["model"], mod["OPENDESIGN_ECO"])
        self.assertEqual(state["recommendations"]["firstmate"]["text_model"], mod["GO_FLASH"])
        knobs = mod["desired_opencode_knobs"](state)
        self.assertEqual(knobs["model"], mod["OPENDESIGN_ECO"])
        self.assertEqual(knobs["small_model"], mod["OPENDESIGN_ECO"])
        self.assertEqual(knobs["general_model"], mod["OPENDESIGN_ECO"])
        self.assertEqual(knobs["explore_model"], mod["OPENDESIGN_ECO"])
        adapter = json.loads(mod["for_harness"](state, "opencode"))
        self.assertEqual(adapter["model"], mod["OPENDESIGN_ECO"])
        ctx = mod["context_block"](state)
        self.assertIn("Free ds-1214 guard disabled", ctx)
        self.assertIn(mod["GO_FLASH"].replace("deepseek-v4.1-flash", "ds-1214"), ctx)

    def test_free_flash_guard_env_overrides(self):
        mod = runpy.run_path(str(SCRIPT))
        with unittest.mock.patch.dict(os.environ, {"AI_PACE_FREE_FLASH": "off"}):
            off = mod["free_flash_guard"](self.now)
        self.assertFalse(off["enabled"])
        self.assertEqual(off["source"], "override")
        self.assertIn("AI_PACE_FREE_FLASH=off", off["reason"])
        with unittest.mock.patch.dict(os.environ, {"AI_PACE_FREE_FLASH": "on"}):
            on = mod["free_flash_guard"](self.now)
        self.assertTrue(on["enabled"])
        self.assertEqual(on["source"], "override")

    def test_free_flash_catalog_parser_requires_missing_and_zero_cost(self):
        mod = runpy.run_path(str(SCRIPT))
        free = {"id": "deepseek-v4.1-flash-free", "cost": {"text": {
            "input": {"price": 0, "cache": {"read": 0}}, "output": {"price": 0}}}}
        self.assertTrue(mod["parse_free_flash_catalog"]({"data": [free]})["enabled"])
        missing = mod["parse_free_flash_catalog"]({"data": []})
        self.assertFalse(missing["enabled"])
        self.assertIn("missing", missing["reason"])
        paid = json.loads(json.dumps(free))
        paid["cost"]["text"]["input"]["price"] = 0.12
        not_free = mod["parse_free_flash_catalog"]({"data": [paid]})
        self.assertFalse(not_free["enabled"])
        self.assertIn("not free", not_free["reason"])
        no_cost = {"id": "deepseek-v4.1-flash-free"}
        self.assertFalse(mod["parse_free_flash_catalog"]({"data": [no_cost]})["enabled"])

    def test_free_flash_guard_caches_probe_and_assumes_free_without_cache(self):
        mod = runpy.run_path(str(SCRIPT))
        with tempfile.TemporaryDirectory() as tmp:
            cache = Path(tmp) / "free-flash.json"
            free = {"id": "deepseek-v4.1-flash-free", "cost": {"text": {
                "input": {"price": 0, "cache": {"read": 0}}, "output": {"price": 0}}}}
            payload = {"data": [free]}
            dry_cache = Path(tmp) / "dry-run.json"
            dry = mod["free_flash_guard"](
                self.now, cache_path=str(dry_cache), fetcher=lambda url: payload,
                read_only=True)
            self.assertTrue(dry["enabled"])
            self.assertFalse(dry_cache.exists())
            status = mod["free_flash_guard"](
                self.now, cache_path=str(cache), fetcher=lambda url: payload)
            self.assertTrue(status["enabled"])
            self.assertEqual(status["source"], "live")
            self.assertTrue(cache.exists())
            cached = mod["free_flash_guard"](
                self.now + 60, cache_path=str(cache),
                fetcher=lambda url: (_ for _ in ()).throw(RuntimeError("offline")))
            self.assertTrue(cached["enabled"])
            self.assertEqual(cached["source"], "cache")
            stale = mod["free_flash_guard"](
                self.now + mod["FREE_FLASH_CACHE_TTL"] + 60, cache_path=str(cache),
                fetcher=lambda url: (_ for _ in ()).throw(RuntimeError("offline")))
            self.assertTrue(stale["enabled"])
            self.assertEqual(stale["source"], "stale-cache")
            missing = mod["free_flash_guard"](
                self.now, cache_path=str(Path(tmp) / "absent.json"),
                fetcher=lambda url: (_ for _ in ()).throw(RuntimeError("offline")))
            self.assertTrue(missing["enabled"])
            self.assertEqual(missing["source"], "probe-failed")
            self.assertIn("assuming free", missing["reason"])

    def test_free_flash_limits_documented_without_rate_cap(self):
        mod = runpy.run_path(str(SCRIPT))
        payload = {"data": [{
            "id": "deepseek-v4.1-flash-free",
            "cost": {"text": {"input": {"price": 0, "cache": {"read": 0}},
                              "output": {"price": 0}}},
            "limit": {"context": 200000, "output": 32000},
        }]}
        with tempfile.TemporaryDirectory() as tmp:
            status = mod["free_flash_guard"](
                self.now, cache_path=str(Path(tmp) / "free-flash.json"),
                fetcher=lambda url: payload)
        self.assertTrue(status["enabled"])
        self.assertEqual(status["limits"]["context"], 200000)
        self.assertEqual(status["limits"]["output"], 32000)
        self.assertIsNone(status["limits"]["rate_limit"])
        self.assertIn("limited-time", status["limits"]["promo"])
        state = mod["build"](self.now, self.local, quota_with_cursor(),
                             free_flash=status)
        self.assertEqual(state["free_flash"]["limits"], status["limits"])
        self.assertEqual(state["zen_free"]["limits"], status["limits"])
        rendered = mod["render"](state, plain=True)
        self.assertNotIn("no published rate cap", rendered)
        self.assertNotIn("200k ctx / 32k out", rendered)
        self.assertNotIn("no tokens", rendered)
        details = mod["render"](state, plain=True, details=True)
        self.assertIn("200k ctx / 32k out", details)
        self.assertIn("no published rate cap", details)
        self.assertIn("limited-time promo", details)
        ctx = mod["context_block"](state)
        self.assertIn("200k ctx / 32k out", ctx)
        self.assertIn("no published rate cap", ctx)

    def quota_table(self, mod, state):
        text = mod["render"](state, plain=True)
        lines = [line for line in text.split("\n\n")
                 if any(item.startswith("  Lane") for item in line.splitlines())][0]
        lines = [line for line in lines.splitlines() if line.strip()]
        sep = next(i for i, line in enumerate(lines) if line.strip().startswith("-----"))
        return lines[sep + 1:]

    def test_free_pool_lane_renders_first_and_go_is_fallback(self):
        mod = runpy.run_path(str(SCRIPT))
        state = mod["build"](self.now, self.local, quota_with_cursor())
        self.assertEqual(state["free_pool"]["status"], "FREE")
        rows = self.quota_table(mod, state)
        free_line = next(line for line in rows if "oc-free" in line)
        self.assertIn("Use first", free_line)
        self.assertIn("24h open", free_line)
        self.assertIn("Paid fallback", "\n".join(rows))
        self.assertIn("Free pool: open", mod["context_block"](state))

    def test_free_pool_lane_shows_exhausted_with_reset(self):
        mod = runpy.run_path(str(SCRIPT))
        status = {"enabled": False, "source": "quota",
                  "reason": "free Flash quota exhausted until 2026-12-14T18:00:00+00:00",
                  "quota": {"exhausted": True, "until": self.now + 3600,
                            "until_iso": "2026-12-14T18:00:00+00:00",
                            "steps_24h": 3, "tokens_24h": 45000, "hits_24h": 1}}
        state = mod["build"](self.now, self.local, quota_with_cursor(), free_flash=status)
        pool = state["free_pool"]
        self.assertEqual(pool["status"], "EXHAUSTED")
        self.assertEqual(pool["resets_in"], "1h 0m")
        rows = self.quota_table(mod, state)
        table = "\n".join(rows)
        self.assertIn("Exhausted", table)
        self.assertIn("1h 0m", table)
        self.assertIn("45k tok/24h", table)
        self.assertNotIn("1214 Flash", table)
        self.assertNotIn("200k ctx / 32k out", table)
        self.assertNotIn("hits/24h", table)
        self.assertNotIn("track:", table)
        self.assertNotIn("fallback", table)
        free_lines = [line for line in rows if "oc-free" in line]
        self.assertEqual(len(free_lines), 1)
        self.assertIn("Free pool: empty", mod["context_block"](state))
        details = mod["render"](state, plain=True, details=True)
        self.assertIn("oc-free pool", details)
        self.assertIn("45k tok/24h", details)
        self.assertIn("1 limit hits/24h", details)
        rendered = mod["render"](state, plain=True)
        self.assertNotIn("Informational", rendered)
        self.assertIn("Exhausted", rendered)
        self.assertIn("45k tok/24h", rendered)
        self.assertEqual([l for l in rendered.splitlines() if len(l) > 120], [])

    def test_exhausted_free_pool_is_fenced_below_throttled_lanes(self):
        mod = runpy.run_path(str(SCRIPT))
        status = {"enabled": False, "source": "quota",
                  "reason": "free Flash quota exhausted",
                  "quota": {"exhausted": True, "until": self.now + 3600,
                            "until_iso": "2026-12-14T18:00:00+00:00",
                            "steps_24h": 3, "tokens_24h": 45000, "hits_24h": 1}}
        state = mod["build"](self.now, self.local, throttled_quota(self.now),
                             free_flash=status)
        lines = self.quota_table(mod, state)
        free_idx = next(i for i, line in enumerate(lines)
                        if "oc-free" in line)
        throttled_idx = [next(i for i, line in enumerate(lines) if name in line)
                         for name in ("oc", "codex", "z.ai")]
        self.assertTrue(all(i < free_idx for i in throttled_idx))
        last_throttled = max(throttled_idx)
        dividers = [i for i, line in enumerate(lines) if "Back off" in line]
        self.assertTrue(any(last_throttled < i < free_idx for i in dividers))
        self.assertIn("Exhausted", lines[free_idx])

    def make_free_db(self, rows):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        db_path = Path(tmp.name) / "opencode.db"
        db = sqlite3.connect(db_path)
        db.execute("CREATE TABLE session_message (time_created INTEGER, data TEXT)")
        db.executemany("INSERT INTO session_message VALUES (?, ?)", rows)
        db.commit()
        db.close()
        return db_path

    def free_payload(self):
        return {"data": [{
            "id": "deepseek-v4.1-flash-free",
            "name": "DeepSeek V4.1 Flash 1214 Free",
            "cost": {"text": {"input": {"price": 0, "cache": {"read": 0}},
                              "output": {"price": 0}}},
            "limit": {"context": 200000, "output": 32000},
        }]}

    def free_limit_error(self, created_ms, retry_after_ms):
        return json.dumps({
            "time": {"created": created_ms},
            "model": {"id": "deepseek-v4.1-flash-free", "providerID": "opencode"},
            "finish": "error",
            "error": {
                "type": "provider.quota",
                "message": "Free usage limit reached. This workspace has OpenCode Go",
                "status": 429,
                "response": {"body": json.dumps({"error": {
                    "type": "FreeLimitGoActiveError",
                    "message": "Free usage limit reached."}})},
                "retryAfterMs": retry_after_ms,
            },
        })

    def free_success(self, created_ms, finish="stop", tokens=0):
        return json.dumps({
            "time": {"created": created_ms},
            "model": {"id": "deepseek-v4.1-flash-free", "providerID": "opencode"},
            "finish": finish,
            "tokens": {"input": tokens, "output": 0, "reasoning": 0,
                       "cache": {"read": 0, "write": 0}},
        })

    def quoted_text_row(self, created_ms):
        return json.dumps({
            "time": {"created": created_ms}, "reason": "auto",
            "summary": "Earlier: Free usage limit reached. FreeLimitGoActiveError",
        })

    def guard_with_db(self, mod, rows, now=None):
        db_path = self.make_free_db(rows)
        with tempfile.TemporaryDirectory() as tmp:
            return mod["free_flash_guard"](
                now or self.now, cache_path=str(Path(tmp) / "free-flash.json"),
                fetcher=lambda url: self.free_payload(), db_path=str(db_path))

    def forecast_rows(self, recent_steps):
        """Build DB rows: a past limit hit sets the 24h capacity estimate."""
        now_ms = int(self.now * 1000)
        hit_ms = now_ms - 48 * 3600_000
        rows = []
        for i in range(10):
            rows.append((hit_ms - (i + 1) * 60_000,
                         self.free_success(hit_ms - (i + 1) * 60_000, tokens=1000)))
        rows.append((hit_ms, self.free_limit_error(hit_ms, 3600_000)))
        for age_min, tokens in recent_steps:
            created = now_ms - age_min * 60_000
            rows.append((created, self.free_success(created, tokens=tokens)))
        return rows

    def test_free_24h_track_is_on_track_with_low_recent_burn(self):
        mod = runpy.run_path(str(SCRIPT))
        rows = self.forecast_rows([(5, 1000), (2, 1000)])
        db_path = self.make_free_db(rows)
        quota = mod["detect_free_quota"](self.now, db_path=str(db_path))
        self.assertEqual(quota["track"], "ON_TRACK")
        self.assertFalse(quota["buffer_reached"])
        self.assertEqual(quota["limit_estimate"]["tokens_24h"], 10000)
        self.assertEqual(quota["limit_estimate"]["steps_24h"], 10)
        self.assertEqual(quota["buffer_tokens_30m"], 2000)
        self.assertEqual(quota["buffer_steps_30m"], 2)
        with tempfile.TemporaryDirectory() as tmp:
            status = mod["free_flash_guard"](
                self.now, cache_path=str(Path(tmp) / "free-flash.json"),
                fetcher=lambda url: self.free_payload(), db_path=str(db_path))
        self.assertTrue(status["enabled"])
        state = mod["build"](self.now, self.local, quota_with_cursor(), free_flash=status)
        self.assertEqual(state["free_pool"]["status"], "FREE")
        self.assertEqual(state["free_pool"]["track"], "ON_TRACK")
        rendered = mod["render"](state, plain=True)
        self.assertNotIn("track:", rendered)
        table = "\n".join(self.quota_table(mod, state))
        self.assertIn("free", table)
        self.assertIn("2k/10k", table)
        self.assertNotIn("no tokens", table)
        self.assertIn("on track", mod["context_block"](state))
        details = mod["render"](state, plain=True, details=True)
        self.assertIn("oc-free 24h track", details)
        self.assertIn("2k / 10k tok 24h used", details)

    def test_free_24h_buffer_switches_routing_to_paid_before_exhaustion(self):
        mod = runpy.run_path(str(SCRIPT))
        # Capacity 10 steps / 10k tokens; 9 steps in the last 10m leave one step,
        # less than the 30m-turn buffer, so route to paid Go before hitting the limit.
        rows = self.forecast_rows([(i + 1, 1000) for i in range(9)])
        db_path = self.make_free_db(rows)
        quota = mod["detect_free_quota"](self.now, db_path=str(db_path))
        self.assertEqual(quota["track"], "BUFFER")
        self.assertTrue(quota["buffer_reached"])
        with tempfile.TemporaryDirectory() as tmp:
            status = mod["free_flash_guard"](
                self.now, cache_path=str(Path(tmp) / "free-flash.json"),
                fetcher=lambda url: self.free_payload(), db_path=str(db_path))
        self.assertFalse(status["enabled"])
        self.assertEqual(status["source"], "buffer")
        self.assertIn("buffer", status["reason"])
        state = mod["build"](self.now, self.local, quota_with_cursor(), free_flash=status)
        self.assertEqual(state["roles"]["editor"]["model"], mod["OPENDESIGN_ECO"])
        self.assertEqual(mod["desired_opencode_knobs"](state)["model"], mod["OPENDESIGN_ECO"])
        self.assertEqual(state["free_pool"]["status"], "BUFFER")
        self.assertEqual(state["free_pool"]["track"], "BUFFER")
        rendered = mod["render"](state, plain=True)
        self.assertNotIn("track:", rendered)
        details = mod["render"](state, plain=True, details=True)
        self.assertIn("oc-free 24h track: buffer reached", details)
        self.assertIn("9k / 10k tok 24h used", details)
        table = "\n".join(self.quota_table(mod, state))
        self.assertIn("free", table)
        self.assertIn("9k/10k", table)
        self.assertNotIn("no tokens", table)
        top, bottom = table.split("Back off", 1)
        self.assertNotIn("oc-free", top)
        self.assertIn("oc-free", bottom)
        self.assertIn("Exhausted", bottom)
        self.assertNotIn("Buffer", table)
        self.assertNotIn("Free ds-1214 active", rendered)
        ctx = mod["context_block"](state)
        self.assertIn("Free ds-1214 guard disabled", ctx)
        self.assertIn("buffer", ctx)
        route = mod["route_knobs"](status)
        self.assertEqual(set(route.values()), {mod["OPENDESIGN_ECO"]})

    def test_free_24h_buffer_shows_reset_time_in_pool_row(self):
        mod = runpy.run_path(str(SCRIPT))
        rows = self.forecast_rows([(i + 1, 1000) for i in range(9)])
        db_path = self.make_free_db(rows)
        quota = mod["detect_free_quota"](self.now, db_path=str(db_path))
        self.assertEqual(quota["track"], "BUFFER")
        self.assertAlmostEqual(quota["buffer_until"], self.now + 29 * 60, delta=1)
        self.assertEqual(
            quota["buffer_until_iso"], "2026-12-14T17:29:00+00:00")
        with tempfile.TemporaryDirectory() as tmp:
            status = mod["free_flash_guard"](
                self.now, cache_path=str(Path(tmp) / "free-flash.json"),
                fetcher=lambda url: self.free_payload(), db_path=str(db_path))
        state = mod["build"](self.now, self.local, quota_with_cursor(),
                             free_flash=status)
        pool = state["free_pool"]
        self.assertEqual(pool["resets_in"], "29m")
        self.assertEqual(pool["until_iso"], "2026-12-14T17:29:00+00:00")
        free_line = next(line for line in self.quota_table(mod, state)
                         if "oc-free" in line)
        self.assertIn("29m", free_line)
        self.assertNotIn("in 29m", free_line)
        self.assertIn("24h 0%", free_line)
        self.assertNotIn("buffer", free_line)
        details = mod["render"](state, plain=True, details=True)
        self.assertIn("oc-free pool", details)

    def test_free_24h_buffer_reset_uses_oldest_24h_usage_expiry(self):
        mod = runpy.run_path(str(SCRIPT))
        now_ms = int(self.now * 1000)
        hit_ms = now_ms - 48 * 3600_000
        rows = []
        for i in range(10):
            created = hit_ms - (i + 1) * 60_000
            rows.append((created, self.free_success(created, tokens=1000)))
        rows.append((hit_ms, self.free_limit_error(hit_ms, 3600_000)))
        for age_min in range(31, 41):
            created = now_ms - age_min * 60_000
            rows.append((created, self.free_success(created, tokens=1000)))
        quota = mod["detect_free_quota"](
            self.now, db_path=str(self.make_free_db(rows)))
        self.assertTrue(quota["buffer_reached"])
        self.assertEqual(quota["track"], "BUFFER")
        self.assertNotIn("until", quota)
        self.assertAlmostEqual(
            quota["buffer_until"], self.now + 23 * 3600 + 20 * 60, delta=1)
        state = mod["build"](
            self.now, self.local, quota_with_cursor(),
            free_flash={"enabled": False, "source": "buffer",
                        "reason": "buffer", "quota": quota})
        free_line = next(line for line in self.quota_table(mod, state)
                         if "oc-free" in line)
        self.assertIn("23h 20m", free_line)
        self.assertNotIn("in 23h 20m", free_line)

    def test_free_24h_buffer_respects_step_limit_when_tokens_are_small(self):
        mod = runpy.run_path(str(SCRIPT))
        now_ms = int(self.now * 1000)
        hit_ms = now_ms - 48 * 3600_000
        rows = []
        for i in range(10):
            rows.append((hit_ms - (i + 1) * 60_000,
                         self.free_success(hit_ms - (i + 1) * 60_000, tokens=1000)))
        rows.append((hit_ms, self.free_limit_error(hit_ms, 3600_000)))
        for i in range(9):
            rows.append((now_ms - (i + 1) * 60_000,
                         self.free_success(now_ms - (i + 1) * 60_000, tokens=1)))
        quota = mod["detect_free_quota"](self.now, db_path=str(self.make_free_db(rows)))
        self.assertTrue(quota["buffer_reached"])
        self.assertEqual(quota["track"], "BUFFER")

    def test_free_24h_track_unknown_without_limit_history(self):
        mod = runpy.run_path(str(SCRIPT))
        now_ms = int(self.now * 1000)
        db_path = self.make_free_db([
            (now_ms - 60_000, self.free_success(now_ms - 60_000, tokens=500)),
        ])
        quota = mod["detect_free_quota"](self.now, db_path=str(db_path))
        self.assertEqual(quota["track"], "UNKNOWN")
        self.assertFalse(quota["buffer_reached"])
        self.assertIsNone(quota["limit_estimate"])

    def test_free_quota_exhaustion_falls_back_to_paid_go_until_retry(self):
        mod = runpy.run_path(str(SCRIPT))
        now_ms = int(self.now * 1000)
        db_path = self.make_free_db([
            (now_ms - 1000, self.free_limit_error(now_ms - 1000, 3600_000)),
        ])
        with tempfile.TemporaryDirectory() as tmp:
            status = mod["free_flash_guard"](
                self.now, cache_path=str(Path(tmp) / "free-flash.json"),
                fetcher=lambda url: self.free_payload(), db_path=str(db_path))
            self.assertFalse(status["enabled"])
            self.assertEqual(status["source"], "quota")
            self.assertIn("quota exhausted", status["reason"])
            self.assertTrue(status["quota"]["exhausted"])
            self.assertIsNotNone(status["quota"]["until"])
            state = mod["build"](self.now, self.local, quota_with_cursor(),
                                 free_flash=status)
            self.assertFalse(state["free_flash"]["enabled"])
            self.assertEqual(state["roles"]["editor"]["model"], mod["OPENDESIGN_ECO"])
            self.assertEqual(state["roles"]["overflow"]["model"], mod["OPENDESIGN_ECO"])
            self.assertEqual(mod["desired_opencode_knobs"](state)["model"],
                             mod["OPENDESIGN_ECO"])
            ctx = mod["context_block"](state)
            self.assertIn("quota exhausted", ctx)
            after = mod["free_flash_guard"](
                self.now + 3601, cache_path=str(Path(tmp) / "free-flash.json"),
                fetcher=lambda url: self.free_payload(), db_path=str(db_path))
            self.assertTrue(after["enabled"])
            # Catalog comes from the 6h cache; quota is re-read fresh every call.
            self.assertEqual(after["source"], "cache")
            self.assertFalse(after["quota"]["exhausted"])
            self.assertIn("retry window elapsed", after["quota"]["reason"])

    def test_free_quota_clears_after_later_successful_free_message(self):
        mod = runpy.run_path(str(SCRIPT))
        now_ms = int(self.now * 1000)
        db_path = self.make_free_db([
            (now_ms - 7200_000,
             self.free_limit_error(now_ms - 7200_000, 86400_000)),
            (now_ms - 60_000, self.free_success(now_ms - 60_000)),
        ])
        with tempfile.TemporaryDirectory() as tmp:
            status = mod["free_flash_guard"](
                self.now, cache_path=str(Path(tmp) / "free-flash.json"),
                fetcher=lambda url: self.free_payload(), db_path=str(db_path))
        self.assertTrue(status["enabled"])
        self.assertFalse(status["quota"]["exhausted"])
        self.assertIn("later successful", status["quota"]["reason"])

    def test_free_quota_ignores_quoted_text_rows(self):
        mod = runpy.run_path(str(SCRIPT))
        now_ms = int(self.now * 1000)
        rows = [(now_ms - 600_000, self.free_limit_error(now_ms - 600_000, 3600_000))]
        rows += [(now_ms - 500_000 + i, self.quoted_text_row(now_ms - 500_000 + i))
                 for i in range(15)]
        status = self.guard_with_db(mod, rows)
        self.assertFalse(status["enabled"])
        self.assertEqual(status["source"], "quota")

    def test_free_quota_cleared_by_tool_calls_finish(self):
        mod = runpy.run_path(str(SCRIPT))
        now_ms = int(self.now * 1000)
        status = self.guard_with_db(mod, [
            (now_ms - 7200_000, self.free_limit_error(now_ms - 7200_000, 86400_000)),
            (now_ms - 60_000, self.free_success(now_ms - 60_000, finish="tool-calls")),
        ])
        self.assertTrue(status["enabled"])
        self.assertIn("later successful", status["quota"]["reason"])

    def test_paid_go_quota_error_does_not_disable_free(self):
        mod = runpy.run_path(str(SCRIPT))
        now_ms = int(self.now * 1000)
        go_error = json.dumps({
            "model": {"id": "deepseek-v4.1-flash", "providerID": "opencode-go"},
            "finish": "error",
            "error": {"type": "provider.quota",
                      "message": "Go usage limit reached for this window",
                      "status": 429,
                      "response": {"body": json.dumps({"error": {"type": "GoUsageLimitError"}})},
                      "retryAfterMs": 3600_000},
        })
        status = self.guard_with_db(mod, [(now_ms - 60_000, go_error)])
        self.assertTrue(status["enabled"])

    def test_free_quota_reason_hides_workspace_id(self):
        mod = runpy.run_path(str(SCRIPT))
        now_ms = int(self.now * 1000)
        row = json.loads(self.free_limit_error(now_ms - 1000, 3600_000))
        row["error"]["message"] += " Details: https://opencode.ai/console/org_TESTWORKSPACE123/go"
        status = self.guard_with_db(mod, [(now_ms - 1000, json.dumps(row))])
        self.assertFalse(status["enabled"])
        state = mod["build"](self.now, self.local, quota_with_cursor(), free_flash=status)
        outputs = [json.dumps(status), mod["context_block"](state),
                   mod["render"](state, plain=True, details=True)]
        for text in outputs:
            self.assertNotIn("org_TESTWORKSPACE123", text)

    def test_free_pool_usage_counts_last_24h(self):
        mod = runpy.run_path(str(SCRIPT))
        now_ms = int(self.now * 1000)
        db_path = self.make_free_db([
            (now_ms - 25 * 3600_000, self.free_success(now_ms - 25 * 3600_000, tokens=9999)),
            (now_ms - 7200_000, self.free_success(now_ms - 7200_000, tokens=500)),
            (now_ms - 3600_000, self.free_success(now_ms - 3600_000, "tool-calls", 1000)),
            (now_ms - 1800_000, self.free_limit_error(now_ms - 1800_000, 3600_000)),
        ])
        quota = mod["detect_free_quota"](self.now, db_path=str(db_path))
        self.assertTrue(quota["exhausted"])
        self.assertEqual(quota["steps_24h"], 2)
        self.assertEqual(quota["tokens_24h"], 1500)
        self.assertEqual(quota["hits_24h"], 1)
        self.assertIn("last_hit_iso", quota)

    def test_free_pool_table_shows_24h_tokens_across_sessions(self):
        mod = runpy.run_path(str(SCRIPT))
        now_ms = int(self.now * 1000)
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "opencode.db"
            db = sqlite3.connect(db_path)
            db.execute(
                "CREATE TABLE session_message (id TEXT, session_id TEXT, type TEXT,"
                " time_created INTEGER, time_updated INTEGER, data TEXT)")
            db.executemany(
                "INSERT INTO session_message VALUES (?, ?, ?, ?, ?, ?)",
                [("m1", "ses_a", "assistant", now_ms - 7200_000,
                  now_ms - 7200_000,
                  self.free_success(now_ms - 7200_000, "tool-calls", 1500)),
                 ("m2", "ses_b", "assistant", now_ms - 3600_000,
                  now_ms - 3600_000,
                  self.free_success(now_ms - 3600_000, "stop", 1500))])
            db.commit()
            db.close()
            status = mod["free_flash_guard"](
                self.now, cache_path=str(Path(tmp) / "free-flash.json"),
                fetcher=lambda url: self.free_payload(), db_path=str(db_path))
            state = mod["build"](
                self.now, self.local, quota_with_cursor(), free_flash=status)
            self.assertEqual(state["free_pool"]["tokens_24h"], 3000)
            table = "\n".join(self.quota_table(mod, state))
            self.assertIn("3k tok/24h", table)
            self.assertNotIn("no tokens", table)

    def test_free_pool_table_always_shows_tokens_out_of_known_limit(self):
        mod = runpy.run_path(str(SCRIPT))
        status = {"enabled": False, "source": "quota",
                  "reason": "free Flash quota exhausted",
                  "quota": {"exhausted": True, "until": self.now + 3600,
                            "until_iso": "2026-12-14T18:00:00+00:00",
                            "steps_24h": 3, "tokens_24h": 45000,
                            "hits_24h": 1, "checked": True, "track": "UNKNOWN",
                            "limit_estimate": {"tokens_24h": 60000,
                                               "steps_24h": 10}}}
        state = mod["build"](self.now, self.local, quota_with_cursor(),
                             free_flash=status)
        table = "\n".join(self.quota_table(mod, state))
        self.assertIn("45k/60k", table)
        self.assertNotIn("no tokens", table)

    def test_free_quota_ordering_is_independent_of_paid_go_quota(self):
        mod = runpy.run_path(str(SCRIPT))
        quota = quota_with_cursor()
        quota["providers"][1]["windows"][0]["percentRemaining"] = 0
        state = mod["build"](self.now, self.local, quota)
        self.assertTrue(state["free_flash"]["enabled"])
        self.assertEqual(state["roles"]["editor"]["model"], mod["OPENDESIGN_ECO"])

    def test_free_flash_recommended_even_when_zai_is_off_peak(self):
        mod = runpy.run_path(str(SCRIPT))
        now = datetime(2026, 12, 14, 17, 0, tzinfo=timezone.utc).timestamp()  # 12:00 Toronto
        local = datetime.fromtimestamp(now, mod["TORONTO"])
        quota = {"providers": [{"provider": "zai", "windows": [
            {"id": "five_hour", "percentRemaining": 100,
             "resetsAt": "2026-12-14T22:00:00+00:00", "pace": {"burnMultiple": 0.5}},
            {"id": "weekly", "percentRemaining": 90,
             "resetsAt": "2026-12-20T00:00:00+00:00", "pace": {"burnMultiple": 0.5}}]}]}
        state = mod["build"](now, local, quota)
        self.assertTrue(state["zai_eligible"])
        self.assertEqual(state["recommendations"]["feature_slice"]["model"], mod["FREE_FLASH"])
        self.assertEqual(state["recommendations"]["firstmate"]["text_model"], mod["FREE_FLASH"])
        self.assertEqual(state["recommendations"]["firstmate"]["text_command"], mod["FREE_FLASH"])
        self.assertEqual(state["roles"]["editor"]["model"], mod["OPENDESIGN_ECO"])

    def test_free_flash_guard_probe_reverts_when_price_changes(self):
        mod = runpy.run_path(str(SCRIPT))
        with tempfile.TemporaryDirectory() as tmp:
            cache = Path(tmp) / "free-flash.json"
            paid = {"id": "deepseek-v4.1-flash-free", "cost": {"text": {
                "input": {"price": 0.12, "cache": {"read": 0.0024}},
                "output": {"price": 0.48}}}}
            status = mod["free_flash_guard"](
                self.now, cache_path=str(cache),
                fetcher=lambda url: {"data": [paid]})
            self.assertFalse(status["enabled"])
            self.assertIn("not free", status["reason"])

    def test_at_path_respects_free_flash_guard_without_writing_state(self):
        mod = runpy.run_path(str(SCRIPT))
        quota = quota_with_cursor()
        proc = unittest.mock.Mock(stdout=json.dumps(quota), returncode=0)
        with tempfile.TemporaryDirectory() as tmp, \
                unittest.mock.patch.dict(os.environ, {
                    "AI_PACE_FREE_FLASH": "off", "AI_PACE_STATE": tmp,
                    "AI_PACE_OPENCODE_DB": str(Path(tmp) / "missing.db")}), \
                unittest.mock.patch.object(mod["subprocess"], "run", return_value=proc), \
                unittest.mock.patch.object(mod["sys"], "argv", [
                    "ai-pace", "--at", "2026-12-15T12:00:00", "--json"]), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            rc = mod["main"]()
        self.assertEqual(rc, 0)
        state = json.loads(out.getvalue())
        self.assertFalse(state["free_flash"]["enabled"])
        self.assertEqual(state["roles"]["editor"]["model"], mod["OPENDESIGN_ECO"])
        self.assertFalse((Path(tmp) / "free-flash.json").exists())

    def test_opencode_config_defaults_to_opendesign_eco(self):
        cfg_path = Path(__file__).resolve().parents[1] / "dot_config/opencode/opencode.json"
        cfg = json.loads(cfg_path.read_text())
        self.assertEqual(cfg["model"], "opendesign/deepseek-v4.1-flash-eco")
        self.assertEqual(cfg["small_model"], "opendesign/deepseek-v4.1-flash-eco")
        self.assertEqual(cfg["agents"]["general"]["model"],
                         "opencode/deepseek-v4.1-flash-free")
        self.assertEqual(cfg["agents"]["explore"]["model"],
                         "opencode/deepseek-v4.1-flash-free")
        self.assertNotIn("deepseek-v4-pro",
                         cfg["provider"]["opencode-go"]["models"])

    def test_go_surplus_still_recommends_1214(self):
        mod = runpy.run_path(str(SCRIPT))
        state = mod["build"](self.now, self.local, quota_with_cursor())
        lane = {"provider": "opencode-go", "status": "SURPLUS"}
        self.assertEqual(mod["lane_use_now"](lane, state),
                         mod["GO_FLASH"].split("/", 1)[1])
        self.assertNotIn("GO_PRO", mod)

    def test_fish_ocp_uses_paid_1214(self):
        cfg_path = Path(__file__).resolve().parents[1] / "dot_config/fish/config.fish.tmpl"
        text = cfg_path.read_text()
        self.assertNotIn("deepseek-v4-pro", text)
        self.assertIn("abbr -a ocp", text)
        self.assertIn("opencode-go/deepseek-v4.1-flash", text)

    def test_minimax_rate_and_cap_table_renders_for_both_plans(self):
        mod, bench = self.load_with_rows([])
        self.assertEqual(bench.get("primary_model"), mod["MINIMAX_M4"])
        minimax = bench.get("minimax", {})
        self.assertEqual(minimax.get("rates_usd_per_million"), {
            "input": 0.80, "cache_read": 0.05, "output": 3.10, "cache_write": 0.80,
        })
        go = minimax.get("plans", {}).get("go", {})
        plus = minimax.get("plans", {}).get("go_plus", {})
        self.assertEqual(
            [go.get("monthly_pool_usd"), go.get("five_hour_pool_usd"),
             go.get("weekly_pool_usd"), go.get("daily_ceiling_usd"),
             go.get("five_hour_requests")],
            [15.0, 3.0, 7.5, 0.5, 790])
        self.assertEqual(
            [plus.get("monthly_pool_usd"), plus.get("five_hour_pool_usd"),
             plus.get("weekly_pool_usd"), plus.get("daily_ceiling_usd"),
             plus.get("five_hour_requests")],
            [60.0, 12.0, 30.0, 2.0, 3160])
        output = "\n".join(mod["render_kimi"](
            {"kimi_bench": bench}, detailed=True, plain=True))
        self.assertIn("MiniMax M4", output)
        self.assertIn("C$16.30", output)
        self.assertIn("C$65.20", output)
        self.assertIn("+C$48.90/mo", output)

    def test_replay_month_ratio_uses_monthly_cap_without_ten_x(self):
        mod = runpy.run_path(str(SCRIPT))
        workload = {"available": True, "windows": {
            "3d": {"total_tokens": 273_580_000, "kimi_cost_usd": 86.81,
                   "minimax_cost_usd": 25.09, "hybrid_cost_usd": 25.09},
            "24h": {},
        }}
        bench = mod["build_kimi_bench"](
            self.now, self.local, benchmark_quota(self.now), workload)
        self.assertAlmostEqual(
            bench["plans"]["go"]["replay"]["copies_per_month_100pct_kimi"], 0.69, places=2)
        self.assertAlmostEqual(
            bench["plans"]["go_plus"]["replay"]["copies_per_month_100pct_kimi"], 1.38, places=2)
        minimax = bench.get("minimax", {}).get("plans", {})
        self.assertAlmostEqual(
            minimax.get("go", {}).get("replay", {}).get(
                "copies_per_month_100pct_minimax", 0), 0.60, places=2)
        self.assertAlmostEqual(
            minimax.get("go_plus", {}).get("replay", {}).get(
                "copies_per_month_100pct_minimax", 0), 2.39, places=2)

    def test_zero_overnight_tokens_use_modeled_minimax_deepseek_hybrid(self):
        row = message_row(self.now, "opencode-go/deepseek-v4.1-flash", input_tokens=1_000_000)
        _, bench = self.load_with_rows([row])
        replay = bench["replay"]
        self.assertEqual(replay.get("cost_3d_minimax_usd"), 0.80)
        self.assertTrue(replay.get("hybrid_modeled"))
        self.assertAlmostEqual(replay["cost_3d_hybrid_usd"], 0.345, places=4)

    def test_observed_overnight_tokens_use_actual_minimax_deepseek_split(self):
        rows = [
            message_row(self.now, "opencode-go/deepseek-v4.1-flash",
                        input_tokens=1_000_000, age_hours=1),
            message_row(self.now, "opencode-go/deepseek-v4.1-flash",
                        input_tokens=1_000_000, age_hours=10),
        ]
        _, bench = self.load_with_rows(rows)
        self.assertFalse(bench["replay"]["hybrid_modeled"])
        self.assertAlmostEqual(bench["replay"]["cost_3d_hybrid_usd"], 0.95, places=4)

    def test_rolling_spend_prices_cache_output_and_reasoning(self):
        row = message_row(
            self.now, "opencode-go/minimax-m4", input_tokens=1_000_000,
            output_tokens=100_000, cache_read=1_000_000,
            cache_write=1_000_000, reasoning=100_000)
        _, bench = self.load_with_rows([row])
        spend = bench["model_spend_24h"]["opencode-go/minimax-m4"]
        self.assertAlmostEqual(spend["cost_usd"], 2.27, places=4)

    def test_malformed_db_rows_are_ignored(self):
        row = int(self.now * 1000), "{not-json"
        _, bench = self.load_with_rows([row])
        self.assertTrue(bench["workload"]["available"])
        self.assertEqual(bench["model_spend_24h"]["opencode-go/minimax-m4"]["cost_usd"], 0.0)

    def test_glm_cycle_spike_does_not_trigger_zero_spend_guardrails(self):
        row = message_row(self.now, "zai-coding-plan/glm-5.3", input_tokens=5_000_000)
        _, bench = self.load_with_rows(
            [row], benchmark_quota(self.now, five_hour=100, monthly=0))
        self.assertEqual(bench["guardrail"]["daily_burn_pct"], 100.0)
        self.assertEqual(bench["guardrail"]["thresholds"].get("daily_burn_pct"), 3.3)
        self.assertFalse(bench["guardrail"]["triggered"])
        self.assertFalse(bench.get("minimax_guardrail", {}).get("triggered", True))
        spend = bench.get("model_spend_24h", {})
        self.assertEqual(spend.get("opencode-go/minimax-m4", {}).get("cost_usd"), 0.0)
        self.assertEqual(spend.get("opencode-go/kimi-k3.1-pro", {}).get("cost_usd"), 0.0)

    def test_glm_cycle_spike_is_informational_not_a_critical_alarm(self):
        row = message_row(self.now, "zai-coding-plan/glm-5.3", input_tokens=5_000_000)
        mod, state = self.load_with_rows(
            [row], benchmark_quota(self.now, five_hour=100, monthly=0), dashboard=True)
        output = mod["render"](state, plain=True)
        self.assertNotIn("oc burning", output)
        self.assertNotIn("cap ($", output)
        self.assertNotIn("Informational", output)
        self.assertIn("0.0%/d", output)
        self.assertNotIn("rolling 24h model spend", output)
        self.assertIn(
            "rolling 24h model spend",
            mod["render"](state, plain=True, debug=True))

    def test_minimax_rolling_spend_uses_plan_thresholds_and_fallback_order(self):
        for tokens, expect_plus in ((937_500, False), (3_125_000, True)):
            with self.subTest(tokens=tokens):
                row = message_row(self.now, "opencode-go/minimax-m4", input_tokens=tokens)
                _, bench = self.load_with_rows([row])
                guard = bench.get("minimax_guardrail", {})
                reasons = guard.get("reasons", [])
                self.assertTrue(guard.get("triggered"))
                self.assertTrue(any("Go" in reason and "$0.50/day" in reason for reason in reasons))
                self.assertEqual(
                    any("Go Plus" in reason and "$2.00/day" in reason for reason in reasons),
                    expect_plus)
                advice = guard.get("advice", "")
                self.assertIn("ocd", advice)
                self.assertIn("ocf", advice)
                self.assertLess(advice.index("ocf"), advice.index("ocd"))

    def test_kimi_rolling_spend_uses_its_own_plan_thresholds(self):
        row = message_row(self.now, "opencode-go/kimi-k3.1-pro", input_tokens=1_125_000)
        _, bench = self.load_with_rows([row])
        reasons = bench["guardrail"].get("reasons", [])
        self.assertTrue(bench["guardrail"]["triggered"])
        self.assertTrue(any("Go" in reason and "$2.00/day" in reason for reason in reasons))
        self.assertFalse(any("Go Plus" in reason and "$4.00/day" in reason for reason in reasons))

    def test_missing_db_marks_spend_guardrail_partial_not_ok(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        missing = Path(tmp.name) / "missing.db"
        with unittest.mock.patch.dict(os.environ, {"AI_PACE_OPENCODE_DB": str(missing)}):
            mod = runpy.run_path(str(SCRIPT))
            workload = mod["load_opencode_workload"](self.now)
        self.assertFalse(workload["available"])
        bench = mod["build_kimi_bench"](
            self.now, self.local, benchmark_quota(self.now), workload)
        self.assertFalse(bench["minimax_guardrail"].get("spend_available"))
        output = "\n".join(mod["render_kimi"](
            {"kimi_bench": bench}, detailed=False, plain=True))
        self.assertIn("PARTIAL MiniMax guardrail", output)
        self.assertIn("spend unavailable", output)
        self.assertNotIn("OK MiniMax guardrail", output)

    def test_low_five_hour_headroom_triggers_without_model_spend(self):
        _, bench = self.load_with_rows([], benchmark_quota(self.now, five_hour=20))
        guard = bench.get("minimax_guardrail", {})
        self.assertTrue(guard.get("triggered"))
        self.assertTrue(any("5h" in reason and "25%" in reason for reason in guard.get("reasons", [])))

    def test_detailed_output_includes_steps_and_session_capacities(self):
        mod, bench = self.load_with_rows([], benchmark_quota(self.now, five_hour=50))
        output = "\n".join(mod["render_kimi"](
            {"kimi_bench": bench}, detailed=True, plain=True))
        self.assertIn("~395 steps", output)
        self.assertIn("~1580 steps", output)
        self.assertIn("15-turn", output)
        self.assertIn("25-turn", output)
        self.assertIn("50-turn", output)
        self.assertIn("fallback order: ocf (%s) -> ocd" % mod["FREE_FLASH"], output)

    def test_compact_benchmark_lines_fit_terminal(self):
        mod, bench = self.load_with_rows([], benchmark_quota(self.now, five_hour=50))
        output = "\n".join(mod["render_kimi"](
            {"kimi_bench": bench}, detailed=False, plain=True))
        self.assertEqual([line for line in output.splitlines() if len(line) > 120], [])


class AiPaceOpenDesignLaneTest(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 20, 17, 0, tzinfo=timezone.utc).timestamp()
        self.local = datetime.fromtimestamp(self.now, timezone.utc)
        db_tmp = tempfile.TemporaryDirectory()
        self.addCleanup(db_tmp.cleanup)
        self.missing_db = str(Path(db_tmp.name) / "missing.db")
        patcher = unittest.mock.patch.dict(
            os.environ, {"AI_PACE_OPENCODE_DB": self.missing_db})
        patcher.start()
        self.addCleanup(patcher.stop)

    def build_with_rows(self, quota, rows=None):
        if rows is None:
            mod = runpy.run_path(str(SCRIPT))
            return mod, mod["build"](self.now, self.local, quota)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        db_path = Path(tmp.name) / "opencode.db"
        db = sqlite3.connect(db_path)
        db.execute("CREATE TABLE session_message (time_created INTEGER, data TEXT)")
        db.executemany("INSERT INTO session_message VALUES (?, ?)", rows)
        db.commit()
        db.close()
        with unittest.mock.patch.dict(
                os.environ, {"AI_PACE_OPENCODE_DB": str(db_path)}):
            mod = runpy.run_path(str(SCRIPT))
            return mod, mod["build"](self.now, self.local, quota)

    def test_go_pool_limits_use_go_plus_constants(self):
        mod, state = self.build_with_rows(benchmark_quota(self.now, monthly=80))
        specs = {pid: spec for pid, _name, _unit, spec in mod["LANES"]}
        self.assertEqual(specs["opencode-go"]["rolling"], ("5h", 20.0))
        self.assertEqual(specs["opencode-go"]["weekly"], ("7d", 50.0))
        self.assertEqual(specs["opencode-go"]["monthly"], ("30d", 100.0))
        self.assertEqual(specs["opendesign"]["rolling_7d"], ("7d", 74.0))
        go = next(lane for lane in state["lanes"]
                  if lane["provider"] == "opencode-go")
        pools = {window["id"]: window["pool"] for window in go["windows"]}
        self.assertEqual(pools, {"rolling": 20.0, "weekly": 50.0,
                                 "monthly": 100.0})

    def test_opendesign_lane_details_and_local_rolling_spend(self):
        cheap = message_row(
            self.now, "opendesign/deepseek-v4.1-flash-eco",
            input_tokens=1_000_000, age_hours=2)
        explicit_ms, explicit_raw = message_row(
            self.now, "opendesign/deepseek-v4.1-flash", age_hours=3)
        explicit = json.loads(explicit_raw)
        explicit["cost"] = 3.25
        old = message_row(
            self.now, "opendesign/deepseek-v4.1-flash-eco",
            input_tokens=50_000_000, age_hours=8 * 24)
        other = message_row(
            self.now, "opencode-go/deepseek-v4.1-flash",
            input_tokens=50_000_000, age_hours=2)
        mod, state = self.build_with_rows(
            benchmark_quota(self.now, monthly=80),
            rows=[cheap, (explicit_ms, json.dumps(explicit)), old, other])
        self.assertAlmostEqual(state["opendesign"]["spend_7d_usd"], 3.4,
                               places=5)
        opendesign = next(lane for lane in state["lanes"]
                          if lane["provider"] == "opendesign")
        self.assertTrue(opendesign["available"])
        self.assertEqual(opendesign["status"], "SURPLUS")
        self.assertTrue(opendesign["windows"][0]["manual_check"])
        self.assertEqual(opendesign["local_spend"]["events"], 2)
        self.assertTrue(opendesign["local_spend"]["manual_check"])
        details = mod["render"](state, plain=True, details=True)
        self.assertIn("manual check", details)
        self.assertIn("local 7d opendesign/* spend: $3.40/$74", details)
        self.assertIn("local 7d opendesign/* spend", details)
        self.assertIn("US$290/mo Coding Plan", details)
        self.assertIn("US$74/7d Eco pool", details)
        self.assertIn("no 5h rolling cap", details)
        self.assertIn("20 concurrent", details)
        self.assertIn("US$20/mo window-free separate wallet", details)
        self.assertIn("US$16 mo1 (CA$23.99 billed)", details)
        self.assertIn("US$20 reg (CA$29.99 billed)", details)
        self.assertIn("local estimate, not server %", details)
        self.assertEqual(
            [line for line in details.splitlines() if len(line) > 120], [])

    def test_opendesign_row_uses_pct_pace_like_other_lanes(self):
        cheap = message_row(
            self.now, "opendesign/deepseek-v4.1-flash-eco",
            input_tokens=1_000_000, age_hours=2)
        explicit_ms, explicit_raw = message_row(
            self.now, "opendesign/deepseek-v4.1-flash", age_hours=3)
        explicit = json.loads(explicit_raw)
        explicit["cost"] = 3.25
        mod, state = self.build_with_rows(
            benchmark_quota(self.now, monthly=80),
            rows=[cheap, (explicit_ms, json.dumps(explicit))])
        opendesign = next(lane for lane in state["lanes"]
                          if lane["provider"] == "opendesign")
        window = opendesign["windows"][0]
        self.assertTrue(window["manual_check"])
        self.assertAlmostEqual(window["remaining_pct"], 95.405405, places=4)
        self.assertEqual(window["days_left"], 7.0)
        self.assertAlmostEqual(window["sustain_pct_day"], 13.629343,
                               places=4)
        self.assertAlmostEqual(window["burn_multiple"], 0.048163, places=4)
        row = next(r for r in mod["assemble_rows"](state)["all_rows"]
                   if not isinstance(r, tuple)
                   and r["lane"]["provider"] == "opendesign")
        self.assertEqual(row["left"], ["7d 95%"])
        self.assertEqual(row["resets"], ["6d 21h"])
        self.assertEqual(row["pace"], ["push 21x"])
        self.assertEqual(row["rate"], ["13.6%/d"])
        self.assertAlmostEqual(row["left_min"], 95.405405, places=4)
        plain = mod["render"](state, plain=True).splitlines()
        start = next(i for i, line in enumerate(plain)
                     if line.startswith("  od "))
        block = "\n".join(plain[start:start + 2])
        self.assertIn("7d 95%", block)
        self.assertIn("13.6%/d", block)
        self.assertIn("6d 21h", block)
        self.assertNotIn("$", block)
        self.assertNotIn("manual check", block)

    def test_routing_recommends_opendesign_when_go_below_20pct_monthly(self):
        mod, state = self.build_with_rows(benchmark_quota(self.now, monthly=10))
        self.assertFalse(state["opencode_go"]["throttled"])
        self.assertTrue(state["opendesign"]["recommended"])
        self.assertEqual(state["opendesign"]["reason"],
                         "below 20% 30d remaining")
        self.assertEqual(state["roles"]["primary_swarm"]["model"],
                         mod["OPENDESIGN_ECO"])
        self.assertEqual(state["recommendations"]["primary_swarm"]["model"],
                         mod["OPENDESIGN_ECO"])
        self.assertTrue(state["recommendations"]["primary_swarm"]["recommended"])
        self.assertTrue(state["recommendations"]["opendesign_go_plus"]["recommended"])
        ctx = mod["context_block"](state)
        self.assertIn("recommend opendesign/1214-eco", ctx)

    def test_routing_recommends_opendesign_when_go_throttled(self):
        def resets(seconds):
            return datetime.fromtimestamp(
                self.now + seconds, timezone.utc).isoformat()

        quota = {"providers": [{"provider": "opencode-go", "windows": [
            {"id": "rolling", "percentRemaining": 50,
             "resetsAt": resets(5 * 3600), "pace": {"burnMultiple": 3.0}},
            {"id": "weekly", "percentRemaining": 80,
             "resetsAt": resets(5 * 86400), "pace": {"burnMultiple": 0.5}},
            {"id": "monthly", "percentRemaining": 80,
             "resetsAt": resets(20 * 86400), "pace": {"burnMultiple": 0.5}},
        ]}]}
        mod, state = self.build_with_rows(quota)
        self.assertTrue(state["opencode_go"]["throttled"])
        self.assertTrue(state["opendesign"]["recommended"])
        self.assertEqual(state["opendesign"]["reason"], "throttled")
        self.assertEqual(state["recommendations"]["primary_swarm"]["model"],
                         mod["OPENDESIGN_ECO"])
        ctx = mod["context_block"](state)
        self.assertIn("recommend opendesign/1214-eco", ctx)

    def test_routing_keeps_go_recommendation_without_go_pressure(self):
        mod, state = self.build_with_rows(benchmark_quota(self.now, monthly=80))
        self.assertFalse(state["opendesign"]["recommended"])
        self.assertIsNone(state["opendesign"]["reason"])
        self.assertEqual(state["recommendations"]["primary_swarm"]["model"],
                         mod["GO_FLASH"])
        self.assertEqual(
            state["recommendations"]["primary_swarm"]["recommended_model"],
            mod["OPENDESIGN_ECO"])
        self.assertFalse(
            state["recommendations"]["primary_swarm"]["recommended"])
        ctx = mod["context_block"](state)
        self.assertNotIn("recommend opendesign/", ctx)

    def test_calendar_month_elapsed_days_uses_31_day_dec_to_jan_cycle(self):
        mod = runpy.run_path(str(SCRIPT))
        reset = datetime(2027, 1, 12, 0, 0, tzinfo=timezone.utc).timestamp()
        now = datetime(2027, 1, 1, 0, 0, tzinfo=timezone.utc).timestamp()
        elapsed = mod["calendar_month_elapsed_days"](
            {"resets_ts": reset}, now)
        self.assertAlmostEqual(elapsed, 20.0, places=6)
        # Naive 30 - days_left would report 19 days here.
        metric = {"resets_ts": reset, "days_left": (reset - now) / 86400.0}
        self.assertAlmostEqual(metric["days_left"], 11.0, places=6)
        self.assertAlmostEqual(elapsed, 20.0, places=6)

    def test_go_burn_uses_calendar_month_elapsed_for_daily_burn(self):
        mod = runpy.run_path(str(SCRIPT))
        now = datetime(2027, 1, 15, 12, 0, tzinfo=timezone.utc).timestamp()
        reset = datetime(2027, 1, 31, 12, 0, tzinfo=timezone.utc)
        quota = {"providers": [{"provider": "opencode-go", "windows": [
            {"id": "monthly", "percentRemaining": 70,
             "resetsAt": reset.isoformat(), "pace": {"burnMultiple": 1.0}},
        ]}]}
        state = mod["build"](
            now, datetime.fromtimestamp(now, timezone.utc), quota)
        self.assertAlmostEqual(
            state["opencode_go"]["daily_burn_pct"], 2.0, places=3)

    def test_go_burn_multiple_has_24h_elapsed_floor(self):
        mod = runpy.run_path(str(SCRIPT))
        reset = self.now + (7 * 86400.0 - 3600.0)
        metric = {"id": "weekly", "pool": 50.0, "resets_ts": reset}
        burn = mod["go_flash_burn_multiple"](
            metric, [(self.now - 60, 1.0)], self.now)
        self.assertAlmostEqual(burn, 1.0 / (50.0 * (1.0 / 7.0)), places=4)
        self.assertLess(burn, 0.2)

    def test_recent_go_spend_after_reset_does_not_trigger_false_weekly_throttle(self):
        def reset_hours(hours):
            return datetime.fromtimestamp(
                self.now + hours * 3600, timezone.utc).isoformat()

        quota = {"providers": [{"provider": "opencode-go", "windows": [
            {"id": "rolling", "percentRemaining": 95,
             "resetsAt": reset_hours(5), "pace": {"burnMultiple": 0.1}},
            {"id": "weekly", "percentRemaining": 99,
             "resetsAt": reset_hours(7 * 24 - 1),
             "pace": {"burnMultiple": 0.1}},
            {"id": "monthly", "percentRemaining": 99,
             "resetsAt": "2027-01-12T00:00:00+00:00",
             "pace": {"burnMultiple": 0.1}},
        ]}]}
        # Enough input to cost ~$1 at reviewed DeepSeek rates.
        row = message_row(
            self.now, "opencode-go/deepseek-v4.1-flash",
            input_tokens=6_666_667, age_hours=0.5)
        mod, state = self.build_with_rows(quota, rows=[row])
        go = next(lane for lane in state["lanes"]
                  if lane["provider"] == "opencode-go")
        by_id = {window["id"]: window for window in go["windows"]}
        self.assertLess(by_id["weekly"]["burn_multiple"], 0.2)
        self.assertNotEqual(go["status"], "THROTTLE")
        self.assertNotIn("THROTTLE oc",
                         [warning["text"] for warning in state["warnings"]])


class FirstmateDaytimePoolTest(unittest.TestCase):
    def route(self, model, kind="text"):
        with tempfile.TemporaryDirectory() as tmp:
            state = Path(tmp) / "routing-state.json"
            state.write_text(json.dumps({"recommendations": {"firstmate": {
                "text_model": model,
                "vision_model": model,
            }}}))
            env = dict(os.environ, AI_PACE_STATE=str(state))
            result = subprocess.run(
                ["bash", str(ROUTER), kind, "--plain"], check=True,
                capture_output=True, text=True, env=env)
            return result.stdout.strip()

    def test_rejects_minimax_and_kimi_from_automated_picks(self):
        for model in ("opencode-go/minimax-m4", "opencode-go/kimi-k3.1-pro"):
            with self.subTest(model=model):
                self.assertEqual(self.route(model), "opencode-go/deepseek-v4.1-flash")

    def test_rejects_minimax_and_kimi_from_automated_vision_picks(self):
        for model in ("opencode-go/minimax-m4", "opencode-go/kimi-k3.1-pro"):
            with self.subTest(model=model):
                self.assertEqual(
                    self.route(model, "vision"), "opencode/nemotron-3.5-super-vl-free")

    def test_preserves_deepseek_and_zai_worker_picks(self):
        for model in ("opencode-go/deepseek-v4.1-flash", "zai-coding-plan/glm-5.4"):
            with self.subTest(model=model):
                self.assertEqual(self.route(model), model)

    def run_router(self, model, exit_first):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            state = tmp_path / "routing-state.json"
            state.write_text(json.dumps({"recommendations": {"firstmate": {
                "text_model": model, "vision_model": model,
            }}}))
            log = tmp_path / "calls.log"
            fake = tmp_path / "opencode"
            fake.write_text(
                "#!/usr/bin/env bash\n"
                "printf '%s\\n' \"$*\" >> \"$CALL_LOG\"\n"
                "n=$(wc -l < \"$CALL_LOG\")\n"
                "if [ \"$n\" -eq 1 ] && [ \"${EXIT_FIRST:-0}\" = 1 ]; then exit 7; fi\n"
                "exit 0\n")
            fake.chmod(0o755)
            env = dict(os.environ, AI_PACE_STATE=str(state), CALL_LOG=str(log),
                       PATH=str(tmp_path) + os.pathsep + os.environ["PATH"],
                       EXIT_FIRST="1" if exit_first else "0")
            result = subprocess.run(
                ["bash", str(ROUTER), "--run", "--", "hello"], env=env,
                capture_output=True, text=True)
            calls = log.read_text().splitlines() if log.exists() else []
            return result, calls

    def test_only_retries_when_fallback_differs_from_primary(self):
        result, calls = self.run_router(
            "opencode/deepseek-v4.1-flash-free", exit_first=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(calls), 2)
        self.assertIn("opencode/deepseek-v4.1-flash-free", calls[0])
        self.assertIn("opencode-go/deepseek-v4.1-flash", calls[1])

        result, calls = self.run_router(
            "opencode-go/deepseek-v4.1-flash", exit_first=True)
        self.assertEqual(result.returncode, 7)
        self.assertEqual(len(calls), 1)
        self.assertIn("no distinct fallback", result.stderr)


class AiPaceRouteOpencodeTest(unittest.TestCase):
    FREE = "opencode/deepseek-v4.1-flash-free"
    GO = "opencode-go/deepseek-v4.1-flash"
    OD = "opendesign/deepseek-v4.1-flash-eco"

    def setUp(self):
        self.now = datetime(2026, 12, 14, 17, 0, tzinfo=timezone.utc).timestamp()
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.live = self.home / ".config/opencode/opencode.json"
        self.live.parent.mkdir(parents=True)
        self.live.write_text(json.dumps({
            "model": self.FREE, "small_model": self.FREE,
            "agents": {"general": {"model": self.FREE}, "explore": {"model": self.FREE}},
        }))
        patcher = unittest.mock.patch.dict(os.environ, {
            "HOME": str(self.home),
            "AI_PACE_OPENCODE_DB": str(self.home / "missing.db")})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.mod = runpy.run_path(str(SCRIPT))

    def models(self):
        cfg = json.loads(self.live.read_text())
        return [cfg["model"], cfg["small_model"], cfg["agents"]["general"]["model"],
                cfg["agents"]["explore"]["model"]]

    def test_route_overwrites_go_with_opendesign_and_reloads_once(self):
        self.live.write_text(json.dumps({
            "model": self.GO, "small_model": self.GO,
            "agents": {"general": {"model": self.GO}, "explore": {"model": self.GO}},
        }))
        proc = unittest.mock.Mock(returncode=0, stdout="", stderr="")
        exhausted = {"enabled": False, "reason": "free Flash quota exhausted until X"}
        with unittest.mock.patch.object(self.mod["subprocess"], "run", return_value=proc) as run, \
                contextlib.redirect_stderr(io.StringIO()) as err:
            first = self.mod["route_opencode"](self.now, free_flash=exhausted)
            again = self.mod["route_opencode"](self.now, free_flash=exhausted)
            self.assertEqual(self.models(), [self.OD] * 4)
            back = self.mod["route_opencode"](self.now, free_flash={"enabled": True, "reason": "ok"})
            self.assertEqual(self.models(), [self.OD, self.OD, self.FREE, self.FREE])
        self.assertEqual((first["changed"], first["reloaded"]), (True, True))
        self.assertEqual((again["changed"], again["reloaded"]), (False, False))
        self.assertEqual((back["changed"], back["model"]), (True, self.OD))
        self.assertEqual(run.call_count, 2)
        self.assertEqual(run.call_args[0][0][-3:], ["api", "POST", "/api/location/reload"])
        self.assertIn("OpenCode -> %s" % self.OD.replace(
            "deepseek-v4.1-flash-eco", "1214-eco"), err.getvalue())

    def test_route_flag_exits_zero_even_on_error(self):
        def boom(*args, **kwargs):
            raise RuntimeError("probe exploded")
        with unittest.mock.patch.dict(self.mod["main"].__globals__, {"route_opencode": boom}), \
                unittest.mock.patch.object(self.mod["sys"], "argv", ["ai-pace", "--route-opencode"]), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            rc = self.mod["main"]()
        self.assertEqual(rc, 0)
        self.assertIn("route failed", err.getvalue())

    def test_sync_if_due_routes_even_when_state_is_fresh(self):
        state_dir = self.home / ".cache/ai-pace"
        state_dir.mkdir(parents=True)
        state_file = state_dir / "routing-state.json"
        state_file.write_text("{}\n")
        fresh = self.now - 30
        os.utime(state_file, (fresh, fresh))
        proc = unittest.mock.Mock(returncode=0, stdout="", stderr="")
        globals_ = self.mod["sync_if_due"].__globals__
        refresh = unittest.mock.Mock(side_effect=AssertionError("refresh_quota called"))
        with unittest.mock.patch.dict(os.environ, {"AI_PACE_FREE_FLASH": "off"}), \
                unittest.mock.patch.object(self.mod["subprocess"], "run", return_value=proc), \
                unittest.mock.patch.dict(globals_, {"refresh_quota": refresh}), \
                contextlib.redirect_stderr(io.StringIO()):
            self.mod["sync_if_due"](self.now)
        self.assertEqual(self.models(), [self.OD] * 4)
        refresh.assert_not_called()

    def test_auto_sync_leaves_route_knobs_to_router(self):
        state = self.mod["build"](self.now, datetime.fromtimestamp(self.now, timezone.utc),
                                  quota_with_cursor(),
                                  free_flash={"enabled": False, "reason": "exhausted"})
        for step in range(4):
            self.mod["auto_sync_if_due"](state, self.now + step * 1000)
        self.assertEqual(self.models(), [self.FREE] * 4)


class AiPaceWatchTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        patcher = unittest.mock.patch.dict(
            os.environ,
            {"HOME": tmp.name,
             "AI_PACE_OPENCODE_DB": str(Path(tmp.name) / "missing.db")})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.mod = runpy.run_path(str(SCRIPT))

    class FakeOut(io.StringIO):
        def __init__(self, tty=True):
            super().__init__()
            self.tty = tty
            self.flushed = 0

        def isatty(self):
            return self.tty

        def flush(self):
            self.flushed += 1
            super().flush()

    def test_watch_refreshes_clears_and_restores_alternate_screen(self):
        out = self.FakeOut(tty=True)
        frames = iter(["first frame", "second frame"])
        sleeps = []

        def sleep(seconds):
            sleeps.append(seconds)
            if len(sleeps) == 2:
                raise KeyboardInterrupt

        rc = self.mod["watch_dashboard"](
            lambda: next(frames), 5.0, out=out, sleep=sleep, is_tty=True)
        text = out.getvalue()
        self.assertEqual(rc, 130)
        self.assertEqual(sleeps, [5.0, 5.0])
        self.assertEqual(text.count("\x1b[?1049h"), 1)
        self.assertEqual(text.count("\x1b[H\x1b[2J"), 2)
        self.assertLess(text.index("first frame"), text.index("second frame"))
        self.assertNotIn("refresh every", text)
        self.assertNotIn("Ctrl-C", text)
        self.assertTrue(text.endswith("\x1b[?1049l"))
        self.assertGreater(out.flushed, 0)

    def test_watch_holds_old_frame_until_next_frame_loads(self):
        out = self.FakeOut(tty=True)
        calls = []
        sleeps = []

        def render():
            calls.append(1)
            if len(calls) == 2:
                self.assertEqual(out.getvalue().count("\x1b[H\x1b[2J"), 1)
                self.assertIn("first frame", out.getvalue())
                self.assertNotIn("Reload failed", out.getvalue())
            return "first frame" if len(calls) == 1 else "second frame"

        def sleep(seconds):
            sleeps.append(seconds)
            if len(sleeps) == 2:
                raise KeyboardInterrupt

        rc = self.mod["watch_dashboard"](
            render, 5.0, out=out, sleep=sleep, is_tty=True)
        text = out.getvalue()
        self.assertEqual(rc, 130)
        self.assertEqual(text.count("\x1b[H\x1b[2J"), 2)
        self.assertLess(text.index("first frame"),
                        text.rindex("\x1b[H\x1b[2J"))
        self.assertLess(text.rindex("\x1b[H\x1b[2J"),
                        text.index("second frame"))

    def test_watch_pads_one_row_short_so_the_header_never_scrolls(self):
        out = self.FakeOut(tty=True)
        sleeps = []

        def sleep(seconds):
            sleeps.append(seconds)
            if len(sleeps) == 2:
                raise KeyboardInterrupt

        with unittest.mock.patch.dict(
                self.mod["watch_dashboard"].__globals__,
                {"terminal_size": lambda: (44, 8)}):
            rc = self.mod["watch_dashboard"](
                lambda: "header\nlane one\nlane two", 5.0, out=out,
                sleep=sleep, is_tty=True)
        self.assertEqual(rc, 130)
        first = out.getvalue().split("\x1b[H\x1b[2J")[1].split("\x1b[?1049l")[0]
        self.assertEqual(first.count("\n"), 7)  # 8 rows, last one left empty
        self.assertTrue(first.startswith("header"))

    def test_watch_can_skip_the_alternate_screen_for_phone_scrollback(self):
        out = self.FakeOut(tty=True)
        sleeps = []

        def sleep(seconds):
            sleeps.append(seconds)
            if len(sleeps) == 2:
                raise KeyboardInterrupt

        with unittest.mock.patch.dict(
                self.mod["watch_dashboard"].__globals__,
                {"terminal_size": lambda: (44, 10)}):
            rc = self.mod["watch_dashboard"](
                lambda: "phone frame", 5.0, out=out, sleep=sleep, is_tty=True,
                alt_screen=False)
        text = out.getvalue()
        self.assertEqual(rc, 130)
        self.assertNotIn("\x1b[?1049h", text)
        self.assertNotIn("\x1b[?1049l", text)
        self.assertEqual(text.count("\x1b[H\x1b[2J"), 2)
        self.assertEqual(text.count("phone frame"), 2)

    def test_watch_alt_screen_env_switch_disables_the_alternate_buffer(self):
        named = self.mod["WATCH_NO_ALT_SCREEN_ENV"]
        out = self.FakeOut(tty=True)
        sleeps = []

        def sleep(seconds):
            sleeps.append(seconds)
            if len(sleeps) == 2:
                raise KeyboardInterrupt

        with unittest.mock.patch.dict(self.mod["watch_dashboard"].__globals__,
                                      {"terminal_size": lambda: (120, 30)}), \
                unittest.mock.patch.dict(os.environ, {named: "1"}):
            rc = self.mod["watch_dashboard"](
                lambda: "wide frame", 5.0, out=out, sleep=sleep, is_tty=True)
        self.assertEqual(rc, 130)
        self.assertNotIn("\x1b[?1049h", out.getvalue())

    def test_watch_retries_refresh_errors_until_next_frame(self):
        out = self.FakeOut(tty=False)
        calls = []
        sleeps = []

        def render():
            calls.append(1)
            if len(calls) == 1:
                raise RuntimeError("quota probe exploded")
            return "recovered frame"

        def sleep(seconds):
            sleeps.append(seconds)
            if len(sleeps) == 2:
                raise KeyboardInterrupt

        rc = self.mod["watch_dashboard"](
            render, 2.5, plain=True, out=out, sleep=sleep, is_tty=False)
        text = out.getvalue()
        self.assertEqual(rc, 130)
        self.assertEqual(len(calls), 2)
        self.assertEqual(sleeps, [2.5, 2.5])
        self.assertIn("! Refresh failed: quota probe exploded", text)
        self.assertIn("recovered frame", text)
        self.assertNotIn("refresh every", text)
        self.assertNotIn("\x1b[", text)

    def test_dashboard_auto_watches_on_tty_with_five_second_default(self):
        out = self.FakeOut(tty=True)
        watched = {}

        def fake_watch(render_once, interval, **kwargs):
            watched["interval"] = interval
            watched["plain"] = kwargs.get("plain")
            return 0

        with unittest.mock.patch.object(self.mod["sys"], "argv", ["ai-pace", "--plain"]), \
                unittest.mock.patch.object(self.mod["sys"], "stdout", out), \
                unittest.mock.patch.dict(self.mod["main"].__globals__,
                                          {"watch_dashboard": fake_watch}):
            rc = self.mod["main"]()
        self.assertEqual(rc, 0)
        self.assertEqual(watched, {"interval": 5.0, "plain": True})

    def test_watch_flag_uses_custom_interval_even_without_tty(self):
        out = self.FakeOut(tty=False)
        watched = {}

        def fake_watch(render_once, interval, **kwargs):
            watched["interval"] = interval
            watched["is_tty"] = kwargs.get("is_tty")
            return 0

        with unittest.mock.patch.object(
                self.mod["sys"], "argv", ["ai-pace", "--watch", "7.5"]), \
                unittest.mock.patch.object(self.mod["sys"], "stdout", out), \
                unittest.mock.patch.dict(self.mod["main"].__globals__,
                                          {"watch_dashboard": fake_watch}):
            rc = self.mod["main"]()
        self.assertEqual(rc, 0)
        self.assertEqual(watched["interval"], 7.5)
        self.assertFalse(watched["is_tty"])

    def test_dashboard_watch_passes_script_reload_check(self):
        out = self.FakeOut(tty=True)
        watched = {}

        def fake_watch(render_once, interval, **kwargs):
            watched["check_reload"] = kwargs.get("check_reload")
            return 0

        with unittest.mock.patch.object(self.mod["sys"], "argv",
                                        ["ai-pace", "--plain"]), \
                unittest.mock.patch.object(self.mod["sys"], "stdout", out), \
                unittest.mock.patch.dict(self.mod["main"].__globals__,
                                          {"watch_dashboard": fake_watch}):
            rc = self.mod["main"]()
        self.assertEqual(rc, 0)
        self.assertTrue(callable(watched["check_reload"]))

    def test_reload_argv_picks_newest_script_only_when_newer(self):
        with tempfile.TemporaryDirectory() as tmp:
            old = Path(tmp) / "old-ai-pace"
            new = Path(tmp) / "new-ai-pace"
            old.write_text("old")
            new.write_text("new")
            os.utime(old, (1000, 1000))
            os.utime(new, (2000, 2000))
            argv = ["ai-pace", "--plain", "--watch", "1"]
            self.assertEqual(
                self.mod["reload_argv_if_newer"](
                    1500, candidates=[str(old), str(new)], argv=argv,
                    executable="/usr/bin/python3"),
                ["/usr/bin/python3", str(new), "--plain", "--watch", "1"])
            self.assertIsNone(self.mod["reload_argv_if_newer"](
                2000, candidates=[str(old), str(new)], argv=argv))
            self.assertIsNone(self.mod["reload_argv_if_newer"](
                3000, candidates=[str(old), str(new)], argv=argv))

    def test_watch_reloads_newer_script_without_leaving_alternate_screen(self):
        out = self.FakeOut(tty=True)
        checks = []
        exec_calls = []
        env_name = self.mod["WATCH_ALT_SCREEN_ENV"]
        before_exec = {}

        def check_reload():
            checks.append(1)
            if len(checks) == 1:
                return None
            return ["/usr/bin/python3", "/new/ai-pace", "--plain"]

        def execv(exe, args):
            exec_calls.append((exe, list(args)))
            before_exec["text"] = out.getvalue()
            before_exec["marker"] = os.environ.get(env_name)
            raise KeyboardInterrupt

        with unittest.mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(env_name, None)
            rc = self.mod["watch_dashboard"](
                lambda: "frame", 5.0, out=out, sleep=lambda seconds: None,
                is_tty=True, check_reload=check_reload, execv=execv)
        self.assertEqual(rc, 130)
        self.assertEqual(checks, [1, 1])
        self.assertEqual(exec_calls, [
            ("/usr/bin/python3", ["/usr/bin/python3", "/new/ai-pace", "--plain"])])
        self.assertEqual(before_exec["text"].count("\x1b[?1049h"), 1)
        self.assertEqual(before_exec["text"].count("\x1b[?1049l"), 0)
        self.assertIn("frame", before_exec["text"])
        self.assertEqual(before_exec["marker"], "1")
        self.assertEqual(out.getvalue().count("\x1b[?1049l"), 1)

    def test_watch_resumes_existing_alternate_screen_from_env(self):
        out = self.FakeOut(tty=True)
        env_name = self.mod["WATCH_ALT_SCREEN_ENV"]
        sleeps = []

        def sleep(seconds):
            sleeps.append(seconds)
            raise KeyboardInterrupt

        with unittest.mock.patch.dict(os.environ, {env_name: "1"}):
            rc = self.mod["watch_dashboard"](
                lambda: "reloaded frame", 5.0, out=out, sleep=sleep,
                is_tty=True)
            self.assertNotIn(env_name, os.environ)
        text = out.getvalue()
        self.assertEqual(rc, 130)
        self.assertEqual(sleeps, [5.0])
        self.assertEqual(text.count("\x1b[?1049h"), 0)
        self.assertEqual(text.count("\x1b[?1049l"), 1)
        self.assertIn("reloaded frame", text)

    def test_watch_reload_exec_failure_keeps_dashboard_running(self):
        out = self.FakeOut(tty=False)
        checks = []
        sleeps = []

        def check_reload():
            checks.append(1)
            if len(checks) == 1:
                return ["/usr/bin/python3", "/new/ai-pace"]
            return None

        def execv(exe, args):
            raise OSError("not executable")

        def sleep(seconds):
            sleeps.append(seconds)
            if len(sleeps) == 2:
                raise KeyboardInterrupt

        rc = self.mod["watch_dashboard"](
            lambda: "still here", 5.0, plain=True, out=out, sleep=sleep,
            is_tty=False, check_reload=check_reload, execv=execv)
        self.assertEqual(rc, 130)
        self.assertEqual(len(checks), 2)
        self.assertIn("! Reload failed: not executable", out.getvalue())
        self.assertEqual(out.getvalue().count("still here"), 2)

    def test_once_prints_one_dashboard_snapshot_without_watching(self):
        out = self.FakeOut(tty=True)
        state = self.mod["build"](
            self.mod["datetime"](2026, 12, 14, 17, 0, tzinfo=self.mod["timezone"].utc).timestamp(),
            self.mod["datetime"](2026, 12, 14, 12, 0, tzinfo=self.mod["TORONTO"]),
            quota_with_cursor())
        watched = unittest.mock.Mock(side_effect=AssertionError("watch called"))
        with unittest.mock.patch.object(
                self.mod["sys"], "argv", ["ai-pace", "--plain", "--once"]), \
                unittest.mock.patch.object(self.mod["sys"], "stdout", out), \
                unittest.mock.patch.dict(self.mod["main"].__globals__, {
                    "refresh_quota": lambda now: state,
                    "write_state": lambda st: None,
                    "apply_context_file": lambda st: None,
                    "watch_dashboard": watched,
                }):
            rc = self.mod["main"]()
        self.assertEqual(rc, 0)
        watched.assert_not_called()
        self.assertIn("Lane", out.getvalue())

    def test_once_and_invalid_watch_intervals_are_rejected(self):
        for argv in (["ai-pace", "--watch", "--once"],
                     ["ai-pace", "--watch", "0"],
                     ["ai-pace", "--watch", "-1"]):
            stderr = io.StringIO()
            with unittest.mock.patch.object(self.mod["sys"], "argv", argv), \
                    contextlib.redirect_stderr(stderr), \
                    self.assertRaises(SystemExit) as raised:
                self.mod["main"]()
            self.assertEqual(raised.exception.code, 2, argv)
            self.assertTrue(stderr.getvalue(), argv)


class AiPaceTerminalThemeTest(unittest.TestCase):
    FG = "\x1b[38;2;230;237;243m"
    GREEN = "38;2;57;211;83"
    RED = "38;2;255;107;107"

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        patcher = unittest.mock.patch.dict(
            os.environ,
            {"HOME": tmp.name,
             "AI_PACE_OPENCODE_DB": str(Path(tmp.name) / "missing.db")})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.mod = runpy.run_path(str(SCRIPT))
        self.now = datetime(2026, 12, 14, 17, 0, tzinfo=timezone.utc).timestamp()
        self.local = datetime.fromtimestamp(self.now, self.mod["TORONTO"])
        self.state = self.mod["build"](
            self.now, self.local, throttled_quota(self.now))

    def test_color_output_uses_fixed_truecolor_palette_without_opaque_background(self):
        text = self.mod["render"](self.state, plain=False, color=True)
        self.assertNotIn("\x1b[32m", text)
        self.assertNotIn("\x1b[48;", text)
        self.assertIn(self.GREEN, text)
        self.assertIn(self.RED, text)
        for line in text.splitlines():
            if line:
                self.assertTrue(line.startswith(self.FG), line)
                self.assertTrue(line.endswith("\x1b[0m"), line)
        claude = next(line for line in text.splitlines() if "claude" in line)
        self.assertIn(self.GREEN, claude)
        throttle = next(line for line in text.splitlines() if "Throttle" in line)
        self.assertIn(self.RED, throttle)

    def test_plain_output_stays_ansi_free(self):
        for kwargs in ({"plain": True, "color": True},
                       {"plain": False, "color": False}):
            text = self.mod["render"](self.state, **kwargs)
            self.assertNotIn("\x1b[", text, kwargs)

    def test_watch_keeps_terminal_transparent_and_plain_clean(self):
        class FakeOut(io.StringIO):
            def __init__(self, tty=True):
                super().__init__()
                self.tty = tty
            def isatty(self):
                return self.tty

        out = FakeOut(tty=True)
        with unittest.mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("NO_COLOR", None)
            os.environ.pop("KITTY_LISTEN_ON", None)
            rc = self.mod["watch_dashboard"](
                lambda: "frame", 5.0, out=out,
                sleep=lambda seconds: (_ for _ in ()).throw(KeyboardInterrupt()),
                is_tty=True)
        text = out.getvalue()
        self.assertEqual(rc, 130)
        self.assertIn(self.FG, text)
        self.assertIn(self.FG + "frame", text)
        self.assertIn("\x1b[0m\n" + self.FG, text)
        self.assertNotIn("\x1b[48;", text)

        plain = FakeOut(tty=False)
        rc = self.mod["watch_dashboard"](
            lambda: "plain frame", 5.0, plain=True, out=plain,
            sleep=lambda seconds: (_ for _ in ()).throw(KeyboardInterrupt()),
            is_tty=False)
        self.assertEqual(rc, 130)
        self.assertNotIn("\x1b[", plain.getvalue())

    def test_watch_does_not_change_kitty_opacity(self):
        out = io.StringIO()
        with unittest.mock.patch.dict(os.environ, {
                "KITTY_LISTEN_ON": "unix:/tmp/kitty-1",
                "KITTY_WINDOW_ID": "7",
                "AI_PACE_KITTEN": "/usr/bin/kitten"}), \
                unittest.mock.patch.object(self.mod["subprocess"], "run") as run:
            rc = self.mod["watch_dashboard"](
                lambda: "frame", 5.0, out=out,
                sleep=lambda seconds: (_ for _ in ()).throw(KeyboardInterrupt()),
                is_tty=True)
        self.assertEqual(rc, 130)
        run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
