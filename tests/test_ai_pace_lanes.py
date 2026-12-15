"""ai-pace lane, MiniMax benchmark, and Firstmate routing regressions."""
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
        self.assertNotIn(self.mod["FREE_FLASH"], output)
        self.assertNotIn(self.mod["FREE_VISION"], output)

    def test_cutoff_warning_is_a_direct_action(self):
        now = datetime(2026, 12, 14, 19, 35, tzinfo=timezone.utc).timestamp()
        local = datetime.fromtimestamp(now, self.mod["TORONTO"])
        state = self.mod["build"](now, local, throttled_quota(now))
        output = self.mod["render"](state, plain=True)
        alt = state["recommendations"]["feature_slice"]["model"]
        self.assertIn("Save Opus for 20:30 Firstmate", output)
        self.assertIn("→ use %s (5h resets in 2h 24m)" % alt, output)
        self.assertNotIn("in in ", output)
        self.assertEqual(self.mod["dwidth"]("⚠️"), 2)
        self.assertEqual(self.mod["dwidth"]("🔥"), 2)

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
            go = [line for line in output.splitlines()
                  if line.startswith("  OpenCode Go")]
            self.assertEqual(len(go), 1, output)
            self.assertIn("5h 0%", go[0])
            self.assertIn("7d 100%", go[0])
            self.assertIn("30d 59%", go[0])
            self.assertIn("in 5h", go[0])
            self.assertEqual([line for line in output.splitlines() if len(line) > 120], [])


class AiPaceCodexAndOrderTest(unittest.TestCase):
    def setUp(self):
        self.mod = runpy.run_path(str(SCRIPT))
        self.now = datetime(2026, 12, 14, 17, 0, tzinfo=timezone.utc).timestamp()
        self.local = datetime.fromtimestamp(self.now, self.mod["TORONTO"])

    def test_codex_lane_shows_its_configured_model(self):
        with tempfile.NamedTemporaryFile("w", suffix=".toml", delete=False) as fh:
            fh.write('model = "gpt-test-codex"\n')
        with unittest.mock.patch.dict(os.environ,
                                      {"AI_PACE_CODEX_CONFIG": fh.name}):
            state = self.mod["build"](self.now, self.local, throttled_quota(self.now))
            output = self.mod["render"](state, plain=True)
        self.assertIn("gpt-test-codex", output)
        self.assertIn("Backup", output)

    def test_throttled_lanes_keep_daily_driver_order(self):
        state = self.mod["build"](self.now, self.local, throttled_quota(self.now))
        output = self.mod["render"](state, plain=True)
        table = output.split("Back off", 1)[1]
        positions = [table.index(name) for name in
                     ("OpenCode Go", "Codex Free", "Z.ai Lite")]
        self.assertEqual(positions, sorted(positions))
        self.assertIn("Throttle", output)

    def test_use_now_column_shows_bare_models_without_flags(self):
        state = self.mod["build"](self.now, self.local, throttled_quota(self.now))
        table = self.mod["render"](state, plain=True).split("# Quota & routing", 1)[1].split("\n\n", 1)[0]
        self.assertIn("opus", table)
        self.assertNotIn("claude/", table)
        self.assertIn(self.mod["ZAI"].split("/", 1)[1], table)
        self.assertNotIn("zai-coding-plan/", table)
        self.assertIn(self.mod["GO_FLASH"].split("/", 1)[1], table)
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


class AiPaceMiniMaxBenchmarkTest(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 14, 17, 0, tzinfo=timezone.utc).timestamp()
        self.local = datetime.fromtimestamp(self.now, timezone.utc)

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

    def test_go_flash_is_default_everywhere(self):
        mod = runpy.run_path(str(SCRIPT))
        state = mod["build"](self.now, self.local, quota_with_cursor())
        self.assertEqual(state["roles"]["editor"]["model"], mod["GO_FLASH"])
        knobs = mod["desired_opencode_knobs"](state)
        self.assertEqual(knobs["model"], mod["GO_FLASH"])
        self.assertEqual(knobs["flashReasoningEffort"], "low")
        adapter = json.loads(mod["for_harness"](state, "opencode"))
        self.assertEqual(adapter["model"], mod["GO_FLASH"])
        adapter_flash = adapter.get("provider", {}).get("opencode-go", {}).get(
            "models", {}).get("deepseek-v4.1-flash", {})
        self.assertEqual(adapter_flash.get("options", {}).get("reasoningEffort"), "low")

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
        self.assertNotIn("OpenCode Go burning", output)
        self.assertNotIn("cap ($", output)
        self.assertIn("Informational", output)
        self.assertIn("OpenCode Go cycle pace", output)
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
                self.assertLess(advice.index("ocd"), advice.index("ocf"))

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
        self.assertIn("fallback order: ocd", output)

    def test_compact_benchmark_lines_fit_terminal(self):
        mod, bench = self.load_with_rows([], benchmark_quota(self.now, five_hour=50))
        output = "\n".join(mod["render_kimi"](
            {"kimi_bench": bench}, detailed=False, plain=True))
        self.assertEqual([line for line in output.splitlines() if len(line) > 120], [])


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

class OpencodeNativeOrchTest(unittest.TestCase):
    def test_master_and_subagents_default_to_free_flash(self):
        root = Path(__file__).resolve().parents[1]
        config = json.loads((root / "dot_config/opencode/opencode.json").read_text())
        free = "opencode/deepseek-v4.1-flash-free"
        self.assertEqual(config["model"], free)
        self.assertEqual(config["agents"]["general"]["model"], free)
        self.assertEqual(config["agents"]["explore"]["model"], free)
        self.assertIn("~/.config/opencode/worker-rules.md", config["instructions"])
        self.assertTrue((root / "dot_config/opencode/worker-rules.md").is_file())


if __name__ == "__main__":
    unittest.main()
