"""Exercise volume click dispatch without touching the host mixer."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "dot_config/i3blocks/scripts/executable_volume"


class VolumeClicks(unittest.TestCase):
    def test_device_emoji_in_full_and_compact_formats(self):
        for name, icon in [("Master", "🔉"), ("Fiio", "🎧"), ("hdmi", "🖥️"), ("pci", "🔉")]:
            with self.subTest(name=name):
                result = subprocess.run(
                    ["bash", "-c", '''
amixer() {
    if [[ $* == *get* ]]; then printf '  Capabilities: pvolume pswitch\\n  Mono: Playback 44 [44%%] [on]\\n'; fi
    if [[ $* == *scontrols* ]]; then printf "Simple mixer control '%s',0\\n" "$TEST_DEVICE"; fi
}
source "$1"
''', "volume-test", str(SCRIPT)],
                    env={**os.environ, "HOME": "/nonexistent", "BLOCK_BUTTON": "", "SUBSCRIBE": "0", "TEST_DEVICE": name},
                    capture_output=True, text=True, check=True,
                )
                full, short, _color = result.stdout.splitlines()
                self.assertEqual(full, f"{icon}44%")
                self.assertEqual(short, f"{icon}44")

    def test_click_actions(self):
        for button, action in [(1, "unmute"), (3, "mute"), (4, "3%+"), (5, "3%-")]:
            with self.subTest(button=button):
                result = subprocess.run(
                    ["bash", "-c", '''
amixer() {
    if [[ $1 == -q ]]; then printf 'ACTION: %s\\n' "$*"; fi
    if [[ $* == *get* ]]; then printf '  Capabilities: pvolume pswitch\\n  Mono: Playback 50 [50%%] [on]\\n'; fi
    if [[ $* == *scontrols* ]]; then echo "Simple mixer control 'Master',0"; fi
}
pacmd() {
    if [[ $1 == list-sinks ]]; then printf '  * index: 0\\n    index: 1\\n'; fi
    echo "PACMD: $*"
}
source "$1"
''', "volume-test", str(SCRIPT)],
                    env={**os.environ, "HOME": "/nonexistent", "BLOCK_BUTTON": str(button), "SUBSCRIBE": "0", "AUDIO_DELTA": "3", "MIXER": "default", "SCONTROL": "Master"},
                    capture_output=True, text=True, check=True,
                )
                self.assertIn(f"ACTION: -q -D default sset Master {action}\n", result.stdout)
                self.assertNotIn("PACMD:", result.stdout)

    def run_block(self, button, output):
        with tempfile.TemporaryDirectory() as home:
            (Path(home) / "scripts").mkdir()
            helper = Path(home) / "scripts/set-dual-jack-audio"
            helper.write_text('#!/bin/sh\necho "$*" >> "$HOME/calls"\n[ "$1" = --output ] && echo "$TEST_OUTPUT"\n')
            helper.chmod(0o755)
            result = subprocess.run(
                ["bash", "-c", '''
amixer() {
    if [[ $1 == -q ]]; then printf 'ACTION: %s\\n' "$*"; fi
    if [[ $* == *get* ]]; then printf '  Capabilities: pvolume pswitch\\n  Mono: Playback 50 [50%%] [on]\\n'; fi
    if [[ $* == *scontrols* ]]; then echo "Simple mixer control 'Master',0"; fi
}
pkill() { :; }
source "$1"
''', "volume-test", str(SCRIPT)],
                env={**os.environ, "HOME": home, "BLOCK_BUTTON": button, "SUBSCRIBE": "0", "TEST_OUTPUT": output},
                capture_output=True, text=True, check=True,
            )
            calls = (Path(home) / "calls").read_text().splitlines()
            return result.stdout, calls

    def test_middle_click_toggles_jack(self):
        stdout, calls = self.run_block("2", "headphones")
        self.assertIn("--toggle-output", calls)
        self.assertNotIn("ACTION:", stdout)

    def test_icon_follows_jack(self):
        for output, icon in [("headphones", "🎧"), ("speakers", "🔊"), ("both", "🔉")]:
            with self.subTest(output=output):
                stdout, _ = self.run_block("", output)
                self.assertEqual(stdout.splitlines()[0], f"{icon}50%")


if __name__ == "__main__":
    unittest.main()
