"""Tests for the live i3 titlebar font adjustment script and its i3 wiring."""

import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts/executable_i3-titlebar-font"
TEMPLATE = ROOT / "dot_config/i3/config.tmpl"
README = ROOT / "README.md"
SMOKE = ROOT / "docs/smoke-tests.md"

FIXTURE = """# i3 config file (v4)
set $mod Mod1
set $sb_font Hack Nerd Font Mono Bold
font pango:$sb_font 11
# font pango:$sb_font 99
bar {
    font pango:$sb_font 46.2667
}
bindsym $mod+o exec true
"""


class TitlebarFontTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.config = Path(self.tmp.name) / "config"
        self.config.write_text(FIXTURE)

    def run_script(self, *args):
        return subprocess.run(
            [
                str(SCRIPT),
                "--config",
                str(self.config),
                "--no-reload",
                "--no-notify",
                "--plain",
                *args,
            ],
            capture_output=True,
            text=True,
        )

    def top_font_line(self):
        lines = [
            line
            for line in self.config.read_text().splitlines()
            if line.startswith("font pango:")
        ]
        self.assertEqual(len(lines), 1, self.config.read_text())
        return lines[0]

    def test_steps_reset_and_explicit_size_only_touch_titlebar_font(self):
        self.assertEqual(self.run_script("up").returncode, 0)
        self.assertEqual(self.top_font_line(), "font pango:$sb_font 12")
        self.assertEqual(self.run_script("down").returncode, 0)
        self.assertEqual(self.top_font_line(), "font pango:$sb_font 11")
        self.assertEqual(self.run_script("reset").returncode, 0)
        self.assertEqual(self.top_font_line(), "font pango:$sb_font 18.5")
        self.assertEqual(self.run_script("15.5").returncode, 0)
        self.assertEqual(self.top_font_line(), "font pango:$sb_font 15.5")
        text = self.config.read_text()
        self.assertIn("# font pango:$sb_font 99", text)
        self.assertIn("    font pango:$sb_font 46.2667", text)
        self.assertIn("bindsym $mod+o exec true", text)

    def test_up_clamps_at_maximum_and_down_at_minimum(self):
        self.assertEqual(self.run_script("set").returncode, 2)
        self.assertEqual(self.run_script("29").returncode, 0)
        self.assertEqual(self.run_script("up").returncode, 0)
        self.assertEqual(self.top_font_line(), "font pango:$sb_font 30")
        self.assertEqual(self.run_script("up").returncode, 0)
        self.assertEqual(self.top_font_line(), "font pango:$sb_font 30")
        self.assertEqual(self.run_script("9").returncode, 0)
        self.assertEqual(self.run_script("down").returncode, 0)
        self.assertEqual(self.top_font_line(), "font pango:$sb_font 8")

    def test_invalid_input_or_missing_font_leaves_config_unchanged(self):
        before = self.config.read_text()
        self.assertEqual(self.run_script("sideways").returncode, 2)
        self.assertEqual(self.config.read_text(), before)
        self.config.write_text("# i3 config file (v4)\nset $mod Mod1\n")
        missing = self.config.read_text()
        self.assertNotEqual(self.run_script("up").returncode, 0)
        self.assertEqual(self.config.read_text(), missing)

    def test_script_rejects_config_with_two_global_font_lines(self):
        self.config.write_text(FIXTURE + "font pango:monospace 12\n")
        before = self.config.read_text()
        self.assertNotEqual(self.run_script("up").returncode, 0)
        self.assertEqual(self.config.read_text(), before)

    def test_template_and_docs_use_larger_default_and_shortcuts(self):
        template = TEMPLATE.read_text()
        self.assertIn("font pango:$sb_font 18.5", template)
        for binding in (
            "bindsym $mod+period exec --no-startup-id /home/kevin/scripts/i3-titlebar-font up",
            "bindsym $mod+comma exec --no-startup-id /home/kevin/scripts/i3-titlebar-font down",
            "bindsym $mod+Shift+t exec --no-startup-id /home/kevin/scripts/i3-titlebar-font reset",
        ):
            self.assertIn(binding, template)
        readme = README.read_text()
        self.assertIn("i3-titlebar-font", readme)
        self.assertIn("18.5-point", readme)
        self.assertIn("46px", readme)
        smoke = SMOKE.read_text()
        self.assertIn("Alt+period", smoke)
        self.assertIn("18.5 points", smoke)
        self.assertIn("46px", smoke)


if __name__ == "__main__":
    unittest.main()
