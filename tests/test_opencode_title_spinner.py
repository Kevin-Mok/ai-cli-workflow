"""Pure title/spinner helpers for the OpenCode title-spinner plugin.

Node 22 strips types itself, so the test imports src/title.ts directly.
"""

import json
import shutil
import subprocess
import unittest
from pathlib import Path

NODE = shutil.which("node")
ROOT = Path(__file__).resolve().parent.parent
TITLE = ROOT / "dot_config/opencode/plugins/title-spinner/src/title.ts"
FONT = ROOT / "dot_local/share/fonts/HackSquareSpinner-Bold.ttf"


def run_js(body: str) -> dict:
    script = f"""
import * as t from "{TITLE.as_uri()}"
{body}
console.log(JSON.stringify(result))
"""
    out = subprocess.run(
        [NODE, "--no-warnings", "--experimental-strip-types", "--input-type=module", "-e", script],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(out.stdout.strip().splitlines()[-1])


@unittest.skipIf(NODE is None, "node not installed")
class TitleSpinnerTest(unittest.TestCase):
    def test_spinner_uses_outlined_square_with_moving_filled_square_frames(self):
        result = run_js("""
const frames = Array.from({ length: 8 }, (_, i) => t.spinnerGlyph(i));
const result = { frames, interval: t.SPINNER_INTERVAL_MS };
""")
        # Bundled glyphs: outlined square with a filled square cycling clockwise.
        ul, ur, lr, ll = "\U000fff00", "\U000fff01", "\U000fff02", "\U000fff03"
        self.assertEqual(result["frames"], [ul, ur, lr, ll] * 2)
        self.assertEqual(result["interval"], 100)

    def test_spinner_font_is_bundled_and_maps_each_frame_to_a_glyph(self):
        self.assertTrue(FONT.is_file(), f"missing bundled spinner font: {FONT}")
        try:
            from fontTools.ttLib import TTFont
        except ImportError:
            self.skipTest("fontTools not installed")
        font = TTFont(FONT)
        cmap = font.getBestCmap()
        self.assertEqual(
            [cmap.get(cp) for cp in range(0xFFF00, 0xFFF04)],
            ["spinner1", "spinner2", "spinner3", "spinner4"],
        )
        self.assertEqual(font["name"].getDebugName(1), "Hack Square Spinner")
        glyf = font["glyf"]
        contours = [glyf[cmap[cp]].numberOfContours for cp in range(0xFFF00, 0xFFF04)]
        self.assertEqual(contours, [5, 5, 5, 5])

    def test_session_title_format_and_truncation_match_builtin(self):
        result = run_js("""
const long = "x".repeat(41);
const result = {
  short: t.baseTitle({ type: "session", sessionID: "s1" }, "Fix title"),
  exactly40: t.baseTitle({ type: "session", sessionID: "s1" }, "y".repeat(40)),
  long: t.baseTitle({ type: "session", sessionID: "s1" }, long),
  missing: t.baseTitle({ type: "session", sessionID: "s1" }, undefined),
  defaultNew: t.baseTitle({ type: "session", sessionID: "s1" }, "New session - 2026-12-15T10:00:00.000Z"),
  defaultChild: t.baseTitle({ type: "session", sessionID: "s1" }, "Child session - 2026-12-15T10:00:00.000Z"),
  home: t.baseTitle({ type: "home" }, undefined),
  plugin: t.baseTitle({ type: "plugin", name: "demo" }, undefined),
};
""")
        self.assertEqual(result["short"], "OC | Fix title")
        self.assertEqual(result["exactly40"], "OC | " + "y" * 40)
        self.assertEqual(result["long"], "OC | " + "x" * 37 + "\u2026")
        self.assertEqual(result["missing"], "OpenCode")
        self.assertEqual(result["defaultNew"], "OpenCode")
        self.assertEqual(result["defaultChild"], "OpenCode")
        self.assertEqual(result["home"], "OpenCode")
        self.assertEqual(result["plugin"], "OC | demo")

    def test_busy_title_keeps_prefix_and_adds_spinner_after_it(self):
        result = run_js("""
const result = {
  session: t.busyTitle("OC | Fix title", "\\u258c"),
  fallback: t.busyTitle("OpenCode", "\\u258c"),
};
""")
        self.assertEqual(result["session"], "OC | \u258c Fix title")
        self.assertEqual(result["fallback"], "\u258c OpenCode")

    def test_busy_state_matches_running_or_non_synthetic_pending(self):
        result = run_js("""
const result = {
  running: t.isSessionBusy("running", []),
  idle: t.isSessionBusy("idle", []),
  pending: t.isSessionBusy("idle", [{ type: "user" }]),
  syntheticOnly: t.isSessionBusy("idle", [{ type: "synthetic" }]),
  compaction: t.isSessionBusy("idle", [{ type: "compaction" }]),
};
""")
        self.assertEqual(
            result,
            {
                "running": True,
                "idle": False,
                "pending": True,
                "syntheticOnly": False,
                "compaction": True,
            },
        )

    def test_title_sanitizes_control_characters_like_builtin_renderer(self):
        result = run_js("""
const result = t.sanitizeTitle("a\\n\\t\\u0000b\\u009fc");
""")
        self.assertEqual(result, "a b c")

    def test_plugin_package_and_cli_config_are_wired(self):
        package = json.loads(
            (ROOT / "dot_config/opencode/plugins/title-spinner/package.json").read_text()
        )
        cli = json.loads((ROOT / "dot_config/opencode/cli.json").read_text())
        self.assertIn("./tui", package["exports"])
        self.assertEqual(package["exports"]["./tui"], "./src/tui.ts")
        self.assertIn("./plugins/title-spinner", cli["plugins"])


if __name__ == "__main__":
    unittest.main()
