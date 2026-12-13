from contextlib import redirect_stdout
import io
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]


class FirmwareTest(unittest.TestCase):
    def test_launcher_apply_and_restore_only_position_three(self):
        cells = {(0, 3): 0x7F04, (2, 3): 0x00E2}

        class Keyboard:
            def request(self, command, *args):
                if command == 1:
                    return bytes((1, 0, 11))
                if command == 0x11:
                    return bytes((0x11, 4))
                layer, row, column, *value = args
                if row != 5 or (layer, column) not in cells:
                    raise AssertionError((layer, row, column))
                if command == 5:
                    cells[layer, column] = int.from_bytes(bytes(value), "big")
                return bytes((command, layer, row, column)) + cells[layer, column].to_bytes(2, "big")

            def close(self):
                pass

        main = runpy.run_path(str(ROOT / "scripts/executable_q11-pin-modifiers"))["main"]
        keyboard = object.__new__(type("ViaFixture", (Keyboard, main.__globals__["ViaKeyboard"]), {}))
        with tempfile.TemporaryDirectory() as state, (
            patch.dict(main.__globals__, {"ViaKeyboard": lambda: keyboard})
        ), patch.dict(os.environ, {"XDG_STATE_HOME": state}), redirect_stdout(io.StringIO()):
            for action, expected in (
                ("apply", {(0, 3): 0x0073, (2, 3): 0x0073}),
                ("status", {(0, 3): 0x0073, (2, 3): 0x0073}),
                ("restore", {(0, 3): 0x7F04, (2, 3): 0x00E2}),
            ):
                with patch("sys.argv", ["q11-pin-modifiers", "--launcher", action]):
                    self.assertEqual(main(), 0)
                self.assertEqual(cells, expected)


@unittest.skipUnless(
    all(shutil.which(tool) for tool in ("xvfb-run", "xauth", "i3", "i3-msg", "xmodmap", "xdotool")),
    "requires Xvfb, xauth, i3, xmodmap and xdotool",
)
class DesktopTest(unittest.TestCase):
    def test_new_chord_and_legacy_chord_open_same_directory(self):
        source = (ROOT / "dot_config/i3/config.tmpl").read_text().splitlines()
        mapping = (ROOT / "dot_Xmodmap").read_text().splitlines()
        with tempfile.TemporaryDirectory() as root:
            directory = Path(root)
            config = directory / "config"
            config.write_text("\n".join(
                [f"ipc-socket {directory / 'i3.sock'}"]
                + [line for line in source if line.startswith(("set $mod ", "set $launcher ", "set $ws4 ",
                                                               "set $screenshot_folder "))
                   or (line.startswith("bindsym ") and "exec kitty ranger" in line)]
            ).replace("{{ .chezmoi.homeDir }}", str(directory)) + "\n")
            xmap = directory / "Xmodmap"
            xmap.write_text("\n".join(line for line in mapping if line.startswith(("keycode 202 ", "add Mod3 "))) + "\n")
            kitty = directory / "kitty"
            kitty.write_text('#!/bin/sh\nprintf "%s\\n" "$@" >> "$Q11_TEST_DIR/launches"\n')
            kitty.chmod(0o700)
            result = subprocess.run(
                ["xvfb-run", "-a", "-s", "-screen 0 1280x720x24 -noreset", "bash", "-ec", '''
                    xmodmap "$Q11_TEST_DIR/Xmodmap"
                    xmodmap -pm | rg '^mod3.*F24' || { echo "F24 is missing from Mod3"; exit 1; }
                    i3 -c "$Q11_TEST_DIR/config" >"$Q11_TEST_DIR/i3.log" 2>&1 &
                    trap 'i3-msg exit >/dev/null 2>&1 || kill "$!" 2>/dev/null || true' EXIT
                    for attempt in {1..50}; do
                        [ ! -S "$I3SOCK" ] || break
                        sleep .05
                    done
                    xdotool key Super_L+F24+4
                    sleep .3
                    if [ -e "$Q11_TEST_DIR/launches" ]; then
                        echo "Number-row 4 still launches Ranger instead of F4"
                        exit 1
                    fi
                    for chord in Super_L+F24+F4 Super_L+Alt_L+F4; do
                        xdotool key "$chord"
                        sleep .3
                    done
                '''],
                env={**os.environ, "Q11_TEST_DIR": root, "PATH": f"{root}:{os.environ['PATH']}",
                     "I3SOCK": str(directory / "i3.sock"), "XDG_RUNTIME_DIR": root},
                capture_output=True, text=True, timeout=12,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            launches = directory / "launches"
            self.assertTrue(launches.is_file(), (directory / "i3.log").read_text())
            self.assertEqual(launches.read_text().splitlines(),
                             ["ranger", str(directory / "Pictures/screenshots/desktop/unsorted")] * 2)


if __name__ == "__main__":
    unittest.main()
