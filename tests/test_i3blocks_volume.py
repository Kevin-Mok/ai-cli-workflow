"""Exercise volume click dispatch without touching the host mixer."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "dot_config/i3blocks/scripts/executable_volume"
HW_SINK = "alsa_output.pci-0000_30_00.6.pro-output-0"

PACTL_MOCK = r'''
pactl() {
    case "$*" in
        "list short sinks")
            printf '306\t%s\tPipeWire\ts32le 4ch 48000Hz\tRUNNING\n' "${TEST_HW_SINK-__HW__}"
            printf '44\talc897_dual_output\tPipeWire\tfloat32le 2ch 48000Hz\tRUNNING\n'
            if [[ -n "${TEST_BT_SINK-}" ]]; then
                printf '2977\t%s\tPipeWire\ts16le 2ch 48000Hz\t%s\n' "$TEST_BT_SINK" "${TEST_BT_STATE-SUSPENDED}"
            fi
            ;;
        "get-default-sink") echo "${TEST_DEFAULT_SINK-alc897_dual_output}" ;;
        "get-sink-volume "*)
            printf 'Volume: aux0: 100 / %s / 0.00 dB\n' "${TEST_SINK_VOL:-100%%}"
            ;;
        "get-sink-mute "*) printf 'Mute: %s\n' "${TEST_SINK_MUTE:-no}" ;;
        set-*) printf 'PACTL: %s\n' "$*" ;;
    esac
}
'''.replace("__HW__", HW_SINK)

AMIXER_MOCK = r'''
amixer() {
    if [[ $* == *get* ]]; then printf '  Capabilities: pvolume pswitch\\n  Mono: Playback 50 [50%%] [on]\\n'; fi
    if [[ $* == *scontrols* ]]; then printf "Simple mixer control '%s',0\\n" "${TEST_DEVICE:-Master}"; fi
}
'''


class VolumeBlock(unittest.TestCase):
    def test_device_emoji_in_full_and_compact_formats(self):
        for name, icon in [("Master", "🔉"), ("Fiio", "🎧"), ("hdmi", "🖥️"), ("pci", "🔉")]:
            with self.subTest(name=name):
                result = subprocess.run(
                    ["bash", "-c", PACTL_MOCK + AMIXER_MOCK + 'source "$1"\n', "volume-test", str(SCRIPT)],
                    env={**os.environ, "HOME": "/nonexistent", "BLOCK_BUTTON": "", "SUBSCRIBE": "0",
                         "TEST_DEVICE": name, "TEST_SINK_VOL": "88%"},
                    capture_output=True, text=True, check=True,
                )
                full, short, _color = result.stdout.splitlines()
                self.assertEqual(full, f"{icon}44%")
                self.assertEqual(short, f"{icon}44")

    def test_master_matches_volmix_slider_mapping(self):
        for sink_volume, expected, mute in [("100%", "🔉50%", "no"), ("200%", "🔉75%", "no"),
                                            ("250%", "🔉87%", "no"), ("0%", "🔉0%", "no"),
                                            ("120%", "🔉55%", "yes")]:
            with self.subTest(sink_volume=sink_volume, mute=mute):
                result = subprocess.run(
                    ["bash", "-c", PACTL_MOCK + AMIXER_MOCK + 'source "$1"\n', "volume-test", str(SCRIPT)],
                    env={**os.environ, "HOME": "/nonexistent", "BLOCK_BUTTON": "", "SUBSCRIBE": "0",
                         "TEST_SINK_VOL": sink_volume, "TEST_SINK_MUTE": mute},
                    capture_output=True, text=True, check=True,
                )
                self.assertEqual(result.stdout.splitlines()[0], expected)

    def test_click_actions_use_hardware_sink_and_five_percent_steps(self):
        actions = {
            1: f"set-sink-mute {HW_SINK} 0",
            3: f"set-sink-mute {HW_SINK} 1",
            4: f"set-sink-volume {HW_SINK} 120%",
            5: f"set-sink-volume {HW_SINK} 90%",
        }
        for button, action in actions.items():
            with self.subTest(button=button):
                result = subprocess.run(
                    ["bash", "-c", PACTL_MOCK + AMIXER_MOCK + 'source "$1"\n', "volume-test", str(SCRIPT)],
                    env={**os.environ, "HOME": "/nonexistent", "BLOCK_BUTTON": str(button), "SUBSCRIBE": "0",
                         "TEST_SINK_VOL": "100%", "TEST_SINK_MUTE": "yes"},
                    capture_output=True, text=True, check=True,
                )
                self.assertIn(f"PACTL: {action}\n", result.stdout)

    def test_scroll_clamps_to_volmix_sink_range(self):
        for button, current, expected in [(4, "300%", "300%"), (5, "0%", "0%")]:
            with self.subTest(button=button, current=current):
                result = subprocess.run(
                    ["bash", "-c", PACTL_MOCK + AMIXER_MOCK + 'source "$1"\n', "volume-test", str(SCRIPT)],
                    env={**os.environ, "HOME": "/nonexistent", "BLOCK_BUTTON": str(button), "SUBSCRIBE": "0",
                         "TEST_SINK_VOL": current},
                    capture_output=True, text=True, check=True,
                )
                self.assertIn(f"PACTL: set-sink-volume {HW_SINK} {expected}\n", result.stdout)

    def test_falls_back_to_default_sink_when_hardware_sink_missing(self):
        result = subprocess.run(
            ["bash", "-c", PACTL_MOCK + AMIXER_MOCK + 'source "$1"\n', "volume-test", str(SCRIPT)],
            env={**os.environ, "HOME": "/nonexistent", "BLOCK_BUTTON": "4", "SUBSCRIBE": "0",
                 "TEST_HW_SINK": "alsa_output.other", "TEST_SINK_VOL": "100%"},
            capture_output=True, text=True, check=True,
        )
        self.assertIn("PACTL: set-sink-volume alc897_dual_output 120%\n", result.stdout)

    def test_bluetooth_sink_wins_while_it_runs(self):
        bt = "bluez_output.5C_D1_9C_AE_8D_E6.1"
        for state, icon, volume in [("RUNNING", "📶", "100%"), ("SUSPENDED", "🔉", "100%")]:
            with self.subTest(state=state):
                result = subprocess.run(
                    ["bash", "-c", PACTL_MOCK + AMIXER_MOCK + 'source "$1"\n', "volume-test", str(SCRIPT)],
                    env={**os.environ, "HOME": "/nonexistent", "BLOCK_BUTTON": "", "SUBSCRIBE": "0",
                         "TEST_BT_SINK": bt, "TEST_BT_STATE": state, "TEST_SINK_VOL": volume},
                    capture_output=True, text=True, check=True,
                )
                self.assertEqual(result.stdout.splitlines()[0], f"{icon}50%")

    def test_bluetooth_wins_when_it_is_the_default_sink(self):
        bt = "bluez_output.5C_D1_9C_AE_8D_E6.1"
        result = subprocess.run(
            ["bash", "-c", PACTL_MOCK + AMIXER_MOCK + 'source "$1"\n', "volume-test", str(SCRIPT)],
            env={**os.environ, "HOME": "/nonexistent", "BLOCK_BUTTON": "4", "SUBSCRIBE": "0",
                 "TEST_BT_SINK": bt, "TEST_BT_STATE": "IDLE", "TEST_DEFAULT_SINK": bt,
                 "TEST_SINK_VOL": "100%"},
            capture_output=True, text=True, check=True,
        )
        self.assertIn(f"PACTL: set-sink-volume {bt} 120%\n", result.stdout)
        self.assertIn("📶50%", result.stdout.splitlines())

    def run_block(self, button, output):
        with tempfile.TemporaryDirectory() as home:
            (Path(home) / "scripts").mkdir()
            helper = Path(home) / "scripts/set-dual-jack-audio"
            helper.write_text('#!/bin/sh\necho "$*" >> "$HOME/calls"\n[ "$1" = --output ] && echo "$TEST_OUTPUT"\n')
            helper.chmod(0o755)
            result = subprocess.run(
                ["bash", "-c", PACTL_MOCK + AMIXER_MOCK + 'pkill() { :; }\nsource "$1"\n',
                 "volume-test", str(SCRIPT)],
                env={**os.environ, "HOME": home, "BLOCK_BUTTON": button, "SUBSCRIBE": "0",
                     "TEST_OUTPUT": output, "TEST_SINK_VOL": "100%"},
                capture_output=True, text=True, check=True,
            )
            calls = (Path(home) / "calls").read_text().splitlines()
            return result.stdout, calls

    def test_middle_click_cycles_audio_output(self):
        stdout, calls = self.run_block("2", "headphones")
        self.assertIn("--cycle-output", calls)
        self.assertNotIn("PACTL: set-", stdout)

    def test_icon_follows_jack(self):
        for output, icon in [("headphones", "🎧"), ("speakers", "🔊"), ("both", "🔉")]:
            with self.subTest(output=output):
                stdout, _ = self.run_block("", output)
                self.assertEqual(stdout.splitlines()[0], f"{icon}50%")


if __name__ == "__main__":
    unittest.main()
