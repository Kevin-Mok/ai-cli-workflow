"""Keep Alt+A and Windows+A on the zoomed ai-pace Rust dashboard."""
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
CONFIG = ROOT / "dot_config" / "i3" / "config.tmpl"
LAUNCHER = ROOT / "scripts" / "executable_ai-pace-zoom"


class AiPaceBindingTest(unittest.TestCase):
    def test_alt_a_and_windows_a_launch_the_zoom_launcher_on_the_tools_workspace(self):
        lines = CONFIG.read_text().splitlines()
        expected = [
            "bindsym Mod4+a workspace $ws7; layout tabbed; exec $scripts_path/ai-pace-zoom",
            "bindsym $mod+a workspace $ws7; layout tabbed; exec $scripts_path/ai-pace-zoom",
        ]
        active = [
            line for line in lines
            if line.startswith("bindsym Mod4+a ") or line.startswith("bindsym $mod+a ")
        ]
        self.assertEqual(active, expected)

    def test_old_android_file_transfer_binding_is_commented_out(self):
        text = CONFIG.read_text()
        self.assertIn("# bindsym Mod4+a workspace $ws7; exec android-file-transfer", text)
        self.assertNotIn("\nbindsym Mod4+a workspace $ws7; exec android", text)

    def test_dashboard_fills_the_tabbed_tools_workspace_without_fullscreen(self):
        text = CONFIG.read_text()
        self.assertNotIn('for_window [class="ai-pace-dashboard"] fullscreen enable', text)
        self.assertNotIn('for_window [class="ai-pace-dashboard"] floating enable', text)
        self.assertIn('for_window [class="ai-pace-dashboard"] floating disable', text)
        self.assertIn('layout tabbed', text)
        self.assertIn('i3-msg \'[class="ai-pace-dashboard"] fullscreen disable\'', LAUNCHER.read_text())

    def test_launcher_starts_the_monitor_font_watcher_before_kitty(self):
        text = LAUNCHER.read_text()
        watcher = text.index("systemctl --user start kitty-monitor-font.service")
        launch = text.index("kitty --class ai-pace-dashboard -o font_size=27 -e ai-pace-rust &")
        self.assertLess(watcher, launch)

    def test_launcher_opens_the_rust_dashboard_with_its_own_class(self):
        text = LAUNCHER.read_text()
        self.assertIn("--class ai-pace-dashboard", text)
        self.assertIn("-e ai-pace-rust", text)
        self.assertNotIn("-e ai-pace\n", text)
        self.assertIn('i3-msg \'[class="ai-pace-dashboard"] focus\'', text)

    def test_launcher_scales_the_new_window_immediately(self):
        text = LAUNCHER.read_text()
        launch = text.index("kitty --class ai-pace-dashboard -o font_size=27 -e ai-pace-rust &")
        scale = text.index("/home/kevin/scripts/kitty-monitor-font once")
        self.assertLess(launch, scale)


if __name__ == "__main__":
    unittest.main()
