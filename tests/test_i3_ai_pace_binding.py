"""Keep Windows+A bound to the zoomed ai-pace dashboard on the tools workspace."""
import pathlib
import unittest

CONFIG = pathlib.Path(__file__).resolve().parents[1] / "dot_config" / "i3" / "config.tmpl"


class AiPaceBindingTest(unittest.TestCase):
    def test_windows_a_opens_zoomed_ai_pace_on_tools_workspace(self):
        lines = CONFIG.read_text().splitlines()
        active = [line for line in lines if line.startswith("bindsym Mod4+a ")]
        self.assertEqual(
            active,
            ["bindsym Mod4+a workspace $ws4; exec $term -o font_size=27 -e ai-pace"],
        )

    def test_old_android_file_transfer_binding_is_commented_out(self):
        text = CONFIG.read_text()
        self.assertIn("# bindsym Mod4+a workspace $ws7; exec android-file-transfer", text)
        self.assertNotIn("\nbindsym Mod4+a workspace $ws7", text)


if __name__ == "__main__":
    unittest.main()
