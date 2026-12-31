"""Smoke contract for scripts/executable_setup-bloodshot."""

import os
import re
import subprocess
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "executable_setup-bloodshot"
NON_ASCII = re.compile(r"[^\x00-\x7f]")


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(SCRIPT), *args],
        capture_output=True,
        text=True,
        timeout=120,
        env={**os.environ, "CLI_PLAIN": "1"},
        check=False,
    )


class SetupBloodshotContractTest(unittest.TestCase):
    def test_script_is_executable(self) -> None:
        self.assertTrue(SCRIPT.is_file(), f"missing {SCRIPT}")
        self.assertTrue(os.access(SCRIPT, os.X_OK), "script is not executable")

    def test_help_exits_zero_and_names_the_typed_command(self) -> None:
        result = run("--help")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Usage: setup-bloodshot", result.stdout)
        self.assertIn("--no-smoke", result.stdout)

    def test_unknown_flag_exits_two_and_names_the_flag(self) -> None:
        result = run("--not-a-flag")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("--not-a-flag", result.stderr)

    def test_bad_repo_exits_two_and_names_the_path(self) -> None:
        result = run("--repo", "/nonexistent/bloodshot", "--plain")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("/nonexistent/bloodshot", result.stderr)

    def test_dry_run_is_glyph_free_and_changes_nothing(self) -> None:
        result = run("--dry-run", "--plain")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIsNone(NON_ASCII.search(result.stderr + result.stdout))
        self.assertIn("dry run complete", result.stderr)

    def test_no_smoke_flag_is_accepted_in_dry_run(self) -> None:
        result = run("--dry-run", "--plain", "--no-smoke")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("smoke build", result.stderr)


if __name__ == "__main__":
    unittest.main()
