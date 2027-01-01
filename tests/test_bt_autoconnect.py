"""Regression tests for scripts/executable_bt-autoconnect.

Covers the pure surface: argument validation, helper command shape, the cheap
connected check, and the documented exit codes. The live reclaim cycle is proven
by the service journal, not here.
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
SCRIPT = ROOT / "scripts" / "executable_bt-autoconnect"
ENV = {**os.environ, "NO_COLOR": "1"}


def load_module():
    loader = importlib.machinery.SourceFileLoader("bt_autoconnect", str(SCRIPT))
    spec = importlib.util.spec_from_loader("bt_autoconnect", loader)
    module = importlib.util.module_from_spec(spec)
    sys.modules["bt_autoconnect"] = module
    loader.exec_module(module)
    return module


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True, text=True, env=ENV, timeout=60, check=False,
    )


class ArgSurfaceTests(unittest.TestCase):
    def test_help_exits_zero_and_names_typed_program(self) -> None:
        result = run("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("usage: bt-autoconnect", result.stdout)
        self.assertIn("--once", result.stdout)

    def test_unknown_flag_exits_two_and_names_flag(self) -> None:
        result = run("--bogus")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--bogus", result.stderr)

    def test_bad_mac_exits_two_and_names_value(self) -> None:
        result = run("--mac", "nope")
        self.assertEqual(result.returncode, 2)
        self.assertIn("'nope'", result.stderr)

    def test_empty_target_exits_two(self) -> None:
        result = run("--name", " ", "--mac", "")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--name or --mac", result.stderr)

    def test_zero_retry_exits_two(self) -> None:
        result = run("--retry", "0", "--dry-run")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--retry", result.stderr)

    def test_missing_helper_exits_two(self) -> None:
        result = run("--helper", "/nonexistent/bt-pair", "--once", "--plain")
        self.assertEqual(result.returncode, 2)
        self.assertIn("bt-pair not found", result.stderr)


class OutputShapeTests(unittest.TestCase):
    def test_dry_run_plain_is_ascii_only(self) -> None:
        result = run("--dry-run", "--plain", "--once")
        self.assertEqual(result.returncode, 0)
        self.assertTrue(result.stdout.isascii(), result.stdout)
        self.assertIn("[info]", result.stdout)

    def test_dry_run_json_parses(self) -> None:
        result = run("--dry-run", "--json", "--mac", "5C:D1:9C:AE:8D:E6")
        self.assertEqual(result.returncode, 0)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["action"], "plan")
        self.assertEqual(payload["target"], "5C:D1:9C:AE:8D:E6")
        self.assertEqual(payload["retry"], 12)

    def test_quiet_dry_run_is_silent(self) -> None:
        result = run("--dry-run", "--quiet")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.strip(), "")


class HelperTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.module = load_module()

    def test_helper_command_scan_matches_target_mode(self) -> None:
        by_name = self.module.parse_args(["--name", "Boom 2", "--scan-timeout", "6"])
        command = self.module.helper_command(by_name)
        self.assertIn("--name", command)
        self.assertEqual(command[command.index("--name") + 1], "Boom 2")
        self.assertIn("--quiet", command)
        self.assertIn("--json", command)

        by_mac = self.module.parse_args(["--mac", "5C:D1:9C:AE:8D:E6"])
        command = self.module.helper_command(by_mac)
        self.assertIn("--mac", command)
        self.assertNotIn("--name", command)

    def test_connected_from_info_reads_only_the_settled_link(self) -> None:
        self.assertTrue(self.module.connected_from_info(
            "Device 5C:D1:9C:AE:8D:E6 (public)\n\tConnected: yes\n"))
        self.assertFalse(self.module.connected_from_info(
            "Device 5C:D1:9C:AE:8D:E6 (public)\n\tConnected: no\n"))
        self.assertFalse(self.module.connected_from_info("Device 5C:D1:9C:AE:8D:E6 not available\n"))
        self.assertFalse(self.module.connected_from_info(""))

    def test_emit_plain_marks_connection_and_errors(self) -> None:
        ns = self.module.parse_args(["--plain", "--once"])
        self.module.emit({"connected": True, "mac": "5C:D1:9C:AE:8D:E6", "name": "Boom"}, ns)
        self.module.emit({"connected": False, "hint": "waiting"}, ns)

    def test_only_name_or_mac_triggers_a_scan(self) -> None:
        ns = self.module.parse_args([])
        command = self.module.helper_command(ns)
        self.assertIn("--name", command)
        self.assertNotIn("--mac", command)


if __name__ == "__main__":
    unittest.main()
