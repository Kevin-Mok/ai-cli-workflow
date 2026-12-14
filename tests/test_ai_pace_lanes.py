"""ai-pace lane and display regressions: retired cursor lane, codex model, order."""
import os
import runpy
import tempfile
import unittest
import unittest.mock
from datetime import datetime, timezone
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "dot_local/bin/executable_ai-pace"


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

    def test_use_now_column_shows_models_without_flags(self):
        state = self.mod["build"](self.now, self.local, throttled_quota(self.now))
        table = self.mod["render"](state, plain=True).split("# Quota & routing", 1)[1]
        self.assertIn("claude/opus", table)
        self.assertIn(self.mod["ZAI"], table)
        self.assertIn(self.mod["GO_FLASH"], table)
        self.assertNotIn(" -p", table)
        self.assertNotIn(" high ", table)
        self.assertNotIn(" low ", table)


if __name__ == "__main__":
    unittest.main()
