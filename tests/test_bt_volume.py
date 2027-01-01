"""Regression tests for scripts/executable_bt-volume.

Covers the CLI surface and the render path against fake pactl/bluetoothctl
fixtures, so the tests never touch the real audio server. Live PipeWire state is
covered by the smoke transcript instead.
"""

from __future__ import annotations

import json
import os
import stat
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "executable_bt-volume"

SINK = {
    "index": 211,
    "name": "bluez_output.5C_D1_9C_AE_8D_E6.1",
    "description": "soundcore Boom 2",
    "state": "RUNNING",
    "mute": False,
    "volume": {
        "front-left": {"value": 44564, "value_percent": "68%", "db": "-10.05 dB"},
        "front-right": {"value": 44564, "value_percent": "68%", "db": "-10.05 dB"},
    },
    "properties": {
        "api.bluez5.address": "5C:D1:9C:AE:8D:E6",
        "api.bluez5.codec": "sbc",
        "api.bluez5.profile": "a2dp-sink",
        "device.description": "soundcore Boom 2",
    },
}

SPEAKERS = {
    "index": 46,
    "name": "alc897_dual_output",
    "description": "Front_and_Rear_Analog",
    "state": "IDLE",
    "mute": False,
    "volume": {
        "front-left": {"value": 58982, "value_percent": "90%", "db": "-0.92 dB"},
        "front-right": {"value": 58982, "value_percent": "90%", "db": "-0.92 dB"},
    },
    "properties": {"media.class": "Audio/Sink"},
}


def _write_exe(path: Path, body: str) -> None:
    path.write_text(body, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


class FakeAudio:
    """A temp bin dir standing in for pactl and bluetoothctl."""

    def __init__(
        self,
        tmp: Path,
        sinks: list[dict],
        connected: list[tuple[str, str]],
        default: str,
    ) -> None:
        self.tmp = tmp
        self.sinks = sinks
        self.default = default
        self.pactl = tmp / "pactl"
        self.bluetoothctl = tmp / "bluetoothctl"
        (tmp / "sinks.json").write_text(json.dumps(sinks), encoding="utf-8")
        (tmp / "connected.txt").write_text(
            "".join(f"Device {mac} {name}\n" for mac, name in connected),
            encoding="utf-8",
        )
        _write_exe(
            self.pactl,
            textwrap.dedent(
                """\
                #!/bin/bash
                dir="$(dirname "$0")"
                if [ "$1" = "--format" ] && [ "$2" = "json" ] && [ "$3" = "list" ] && [ "$4" = "sinks" ]; then
                  cat "$dir/sinks.json"
                elif [ "$1" = "get-default-sink" ]; then
                  cat "$dir/default.txt"
                else
                  echo "unexpected: $*" >&2
                  exit 9
                fi
                """
            ),
        )
        (tmp / "default.txt").write_text(default, encoding="utf-8")
        _write_exe(
            self.bluetoothctl,
            textwrap.dedent(
                """\
                #!/bin/bash
                if [ "$1 $2" = "devices Connected" ]; then
                  cat "$(dirname "$0")/connected.txt"
                else
                  echo "unexpected: $@" >&2; exit 9
                fi
                """
            ),
        )

    def env(self) -> dict[str, str]:
        return {
            **os.environ,
            "NO_COLOR": "1",
            "BT_VOLUME_PACTL": str(self.pactl),
            "BT_VOLUME_BLUETOOTHCTL": str(self.bluetoothctl),
        }


def run(*args: str, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        env=env or {**os.environ, "NO_COLOR": "1"},
        timeout=30,
        check=False,
    )


def glyph_free(text: str) -> bool:
    return all(ch.isascii() for ch in text)


class ArgSurfaceTests(unittest.TestCase):
    def test_help_exits_zero_and_names_typed_program(self) -> None:
        result = run("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("usage: bt-volume", result.stdout)
        self.assertIn("--list", result.stdout)

    def test_unknown_flag_exits_two_and_names_flag(self) -> None:
        result = run("--bogus")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--bogus", result.stderr)

    def test_bad_mac_flag_exits_two_and_names_value(self) -> None:
        result = run("--mac", "nope")
        self.assertEqual(result.returncode, 2)
        self.assertIn("nope", result.stderr)

    def test_malformed_mac_target_exits_two(self) -> None:
        result = run("5C-D1-9C-AE-8D")
        self.assertEqual(result.returncode, 2)
        self.assertIn("malformed", result.stderr)


class RenderTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="bt-volume-fake-", dir="/tmp/opencode"))
        self.audio = FakeAudio(
            self.tmp,
            sinks=[SINK, SPEAKERS],
            connected=[("5C:D1:9C:AE:8D:E6", "soundcore Boom 2")],
            default=SINK["name"],
        )

    def tearDown(self) -> None:
        for path in self.tmp.iterdir():
            path.unlink()
        self.tmp.rmdir()

    def test_default_target_reports_volume_and_connection(self) -> None:
        result = run(env=self.audio.env())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("68%", result.stdout)
        self.assertIn("soundcore Boom 2", result.stdout)
        self.assertIn("connected", result.stdout)
        self.assertIn("default sink", result.stdout)

    def test_plain_output_is_glyph_free(self) -> None:
        result = run("--plain", env=self.audio.env())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(glyph_free(result.stdout), result.stdout)
        self.assertIn("68%", result.stdout)

    def test_json_parses_and_carries_percent(self) -> None:
        result = run("--json", env=self.audio.env())
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["action"], "volume")
        self.assertEqual(payload["sink"]["percent"], "68%")
        self.assertEqual(payload["sink"]["codec"], "sbc")
        self.assertTrue(payload["connected"])

    def test_details_adds_codec_and_db(self) -> None:
        result = run("--details", env=self.audio.env())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("codec: sbc", result.stdout)
        self.assertIn("-10.05 dB", result.stdout)

    def test_quiet_prints_nothing_on_success(self) -> None:
        result = run("--quiet", env=self.audio.env())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "")

    def test_list_shows_every_bluetooth_sink(self) -> None:
        result = run("--list", env=self.audio.env())
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(run("--list", "--json", env=self.audio.env()).stdout)
        self.assertEqual(len(payload["sinks"]), 1)  # the ALSA sink is not Bluetooth
        self.assertIn("68%", payload["sinks"][0]["percent"])

    def test_mac_target_matches_by_address(self) -> None:
        result = run("5C:D1:9C:AE:8D:E6", env=self.audio.env())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("68%", result.stdout)

    def test_sink_target_requires_exact_name(self) -> None:
        result = run("--sink", "bluez_output.NOPE.1", env=self.audio.env())
        self.assertEqual(result.returncode, 3)
        self.assertIn("no sink named", result.stderr)

    def test_not_connected_exits_three_with_hint(self) -> None:
        FakeAudio(self.tmp, sinks=[SINK, SPEAKERS], connected=[], default="")
        result = run(env=self.audio.env())
        self.assertEqual(result.returncode, 3, result.stdout)
        self.assertIn("not connected", result.stdout)
        self.assertIn("bt-autoconnect", result.stdout)

    def test_unmatched_name_exits_three_with_candidates(self) -> None:
        result = run("--name", "Nonexistent", env=self.audio.env())
        self.assertEqual(result.returncode, 3)
        self.assertIn("no Bluetooth sink matched", result.stdout)
        self.assertIn(SINK["name"], result.stdout)


class MissingToolTests(unittest.TestCase):
    def test_missing_pactl_exits_three_with_install_hint(self) -> None:
        env = {**os.environ, "BT_VOLUME_PACTL": "/nonexistent/pactl"}
        result = run(env=env)
        self.assertEqual(result.returncode, 3)
        self.assertIn("/nonexistent/pactl", result.stderr)


if __name__ == "__main__":
    unittest.main()
