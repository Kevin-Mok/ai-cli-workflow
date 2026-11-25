import os
from pathlib import Path
import shutil
import subprocess
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/executable_check-q11-modifiers"


@unittest.skipUnless(
    all(shutil.which(tool) for tool in ("xvfb-run", "xauth", "xdotool")),
    "requires Xvfb, xauth, and xdotool",
)
class Q11ModifiersTest(unittest.TestCase):
    def assert_check(self, keys, status, message, alt_position=4):
        self.assertTrue(SCRIPT.is_file(), f"missing executable: {SCRIPT.name}")
        run = subprocess.run(
            ["xvfb-run", "-a", "bash", "-c", """
                "$1" --plain --alt-position "$2" &
                checker=$!
                trap 'kill "$checker" 2>/dev/null || true' EXIT
                window=$(timeout 5 xdotool search --sync --onlyvisible --name '^Q11 modifier check$') || exit 99
                xdotool windowfocus --sync "$window" || exit 98
                shift 2
                xdotool key "$@" || exit 97
                wait "$checker"
            """, "bash", str(SCRIPT), str(alt_position), *keys],
            capture_output=True, text=True, timeout=12,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        )
        self.assertEqual(run.returncode, status, run.stdout + run.stderr)
        self.assertIn(message, run.stdout + run.stderr)

    def test_win_order(self):
        self.assert_check(["Super_L", "Alt_L"], 0, "Positions 2 and 4: Windows then Alt")

    def test_adjacent_modifiers(self):
        self.assert_check(["Super_L", "Alt_L"], 0, "Positions 2 and 3: Windows then Alt", alt_position=3)

    def test_mac_order(self):
        self.assert_check(["Alt_L", "Super_L"], 1, "Alt then Windows detected")

    def test_other_order(self):
        self.assert_check(["Control_L", "Alt_L"], 1, "Unexpected keys: Control_L then Alt_L")

    def test_cancelled(self):
        self.assert_check(["Escape"], 2, "Cancelled")


if __name__ == "__main__":
    unittest.main()
