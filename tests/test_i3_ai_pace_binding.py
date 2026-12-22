"""Keep Windows+A on the zoomed ai-pace dashboard on the tools workspace."""
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
CONFIG = ROOT / "dot_config" / "i3" / "config.tmpl"
LAUNCHER = ROOT / "scripts" / "executable_ai-pace-zoom"


class AiPaceBindingTest(unittest.TestCase):
    def test_windows_a_launches_the_zoom_launcher_on_the_tools_workspace(self):
        lines = CONFIG.read_text().splitlines()
        active = [line for line in lines if line.startswith("bindsym Mod4+a ")]
        self.assertEqual(
            active,
            ["bindsym Mod4+a workspace $ws7; exec $scripts_path/ai-pace-zoom"],
        )

    def test_old_android_file_transfer_binding_is_commented_out(self):
        text = CONFIG.read_text()
        self.assertIn("# bindsym Mod4+a workspace $ws7; exec android-file-transfer", text)
        self.assertNotIn("\nbindsym Mod4+a workspace $ws7; exec android", text)

    def test_launcher_starts_the_monitor_font_watcher_before_kitty(self):
        text = LAUNCHER.read_text()
        watcher = text.index("systemctl --user start kitty-monitor-font.service")
        launch = text.index('exec kitty -o font_size=27 -e ai-pace')
        self.assertLess(watcher, launch)


if __name__ == "__main__":
    unittest.main()
