"""Regression tests for scripts/executable_bt-pair.

Covers the pure surface: argument validation, name/MAC matching, --plain
glyph-freedom, --json parsing and the documented exit codes. Live BlueZ work is
exercised by the smoke transcript, not here.
"""

from __future__ import annotations

import importlib.machinery
import importlib.util
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "executable_bt-pair"
ENV = {**os.environ, "NO_COLOR": "1"}


def load_module():
    spec = importlib.util.spec_from_loader(
        "bt_pair",
        importlib.machinery.SourceFileLoader("bt_pair", str(SCRIPT)),
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules["bt_pair"] = module
    spec.loader.exec_module(module)
    return module


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        env=ENV,
        timeout=30,
        check=False,
    )


class ArgSurfaceTests(unittest.TestCase):
    def test_help_exits_zero_and_names_typed_program(self) -> None:
        result = run("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("usage: bt-pair", result.stdout)
        self.assertIn("--dry-run", result.stdout)

    def test_unknown_flag_exits_two_and_names_flag(self) -> None:
        result = run("--bogus")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--bogus", result.stderr)

    def test_bad_mac_exits_two_and_names_value(self) -> None:
        result = run("--mac", "nope")
        self.assertEqual(result.returncode, 2)
        self.assertIn("'nope'", result.stderr)

    def test_zero_scan_timeout_exits_two(self) -> None:
        result = run("--scan-timeout", "0", "--dry-run")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--scan-timeout", result.stderr)

    def test_negative_sink_wait_exits_two(self) -> None:
        result = run("--sink-wait", "-1", "--dry-run")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--sink-wait", result.stderr)


class OutputShapeTests(unittest.TestCase):
    def test_dry_run_plain_is_ascii_only(self) -> None:
        result = run("--dry-run", "--plain", "--name", "Boom 2")
        self.assertEqual(result.returncode, 0)
        self.assertTrue(result.stdout.isascii(), result.stdout)
        self.assertIn("[info]", result.stdout)

    def test_dry_run_json_parses(self) -> None:
        result = run("--dry-run", "--json", "--name", "Boom 2")
        self.assertEqual(result.returncode, 0)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["action"], "plan")
        self.assertEqual(payload["name"], "Boom 2")
        self.assertTrue(payload["trust"])
        self.assertTrue(payload["connect"])

    def test_no_connect_changes_plan(self) -> None:
        result = run("--dry-run", "--json", "--no-connect")
        payload = json.loads(result.stdout)
        self.assertFalse(payload["connect"])

    def test_quiet_still_prints_json(self) -> None:
        result = run("--dry-run", "--json", "--quiet")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout)["action"], "plan")

    def test_quiet_without_json_is_silent(self) -> None:
        result = run("--dry-run", "--quiet")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.strip(), "")


class HelperTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.module = load_module()

    def test_mac_positional_beats_name(self) -> None:
        ns = self.module.parse_args(["5C:D1:9C:B0:FD:68"])
        self.assertEqual(self.module.requested_mac(ns), "5C:D1:9C:B0:FD:68")
        self.assertTrue(self.module.matches(
            {"mac": "5C:D1:9C:B0:FD:68", "name": "soundcore Boom 2"},
            "5c:d1:9c:b0:fd:68", "",
        ))

    def test_name_match_is_case_insensitive_substring(self) -> None:
        self.assertTrue(self.module.matches({"name": "soundcore Boom 2"}, None, "boom"))
        self.assertFalse(self.module.matches({"name": "soundcore Boom 2"}, None, "jbl"))

    def test_mac_wrong_value_never_matches_by_name(self) -> None:
        self.assertFalse(self.module.matches(
            {"mac": "AA:BB:CC:DD:EE:FF", "name": "soundcore Boom 2"},
            "5C:D1:9C:B0:FD:68", "boom",
        ))

    def test_plain_render_has_no_glyphs(self) -> None:
        result = {
            "action": "pair", "mac": "5C:D1:9C:B0:FD:68",
            "name": "soundcore Boom 2", "paired": True,
            "trusted": True, "connected": True, "sink": None,
        }
        text = self.module.render(result, True, False, False)
        self.assertTrue(text.isascii(), text)
        self.assertIn("[ok]", text)

    def test_classic_audio_candidate_beats_le_twin(self) -> None:
        le_twin = {"mac": "5C:D1:9C:B0:FD:68", "name": "soundcore Boom 2",
                   "paired": True, "class": 0, "icon": "", "uuids": []}
        classic = {"mac": "5C:D1:9C:AE:8D:E6", "name": "soundcore Boom 2",
                   "paired": False, "class": 0x240404, "icon": "audio-card",
                   "uuids": ["0000110b-0000-1000-8000-00805f9b34fb"]}
        self.assertGreater(self.module.score_device(classic), self.module.score_device(le_twin))
        best, all_matches = self.module.pick_device([le_twin, classic])
        self.assertEqual(len(all_matches), 2)
        self.assertEqual(best["mac"], "5C:D1:9C:AE:8D:E6")

    def test_pick_device_empty(self) -> None:
        best, all_matches = self.module.pick_device([])
        self.assertIsNone(best)
        self.assertEqual(all_matches, [])

    def test_list_render_shows_transport(self) -> None:
        result = {"action": "list", "devices": [
            {"mac": "5C:D1:9C:AE:8D:E6", "name": "soundcore Boom 2",
             "paired": True, "connected": True, "class": 0x240404},
            {"mac": "5C:D1:9C:B0:FD:68", "name": "soundcore Boom 2",
             "paired": True, "connected": False, "class": 0},
        ]}
        text = self.module.render(result, True, False, False)
        self.assertIn("classic]", text)
        self.assertIn(", le]", text)
        self.assertTrue(text.isascii(), text)

    def test_error_render_plain_has_no_glyphs(self) -> None:
        text = self.module.render({"error": "no device", "hint": "press pair"}, True, False, False)
        self.assertTrue(text.isascii(), text)
        self.assertIn("[error]", text)


if __name__ == "__main__":
    unittest.main()
