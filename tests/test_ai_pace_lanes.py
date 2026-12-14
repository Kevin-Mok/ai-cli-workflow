"""Cursor Free was retired; ai-pace must ignore it as a lane and editor."""
import runpy
import unittest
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
        self.assertIn("Zen: ", output)
        self.assertIn(self.mod["FREE_FLASH"], output)
        self.assertIn(self.mod["FREE_VISION"], output)


if __name__ == "__main__":
    unittest.main()
