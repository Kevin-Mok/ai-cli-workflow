"""Regression tests for the fish startup stale-mount guard."""

import os
from pathlib import Path
import subprocess
import tempfile
import unittest


REPO = Path(__file__).resolve().parents[1]
GUARD = REPO / "scripts/executable_fish-startup-guard"


class FishStartupGuardTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.tmp = Path(directory.name)
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.mountpoint = self.tmp / "mnt" / "usb-8tb"
        self.mountpoint.mkdir(parents=True)
        self.mountinfo = self.tmp / "mountinfo"
        self.mountinfo.write_text(
            f"100 1 0:50 / {self.mountpoint} rw,relatime - autofs systemd-1 rw\n"
        )
        self.variables = self.home / ".config" / "fish" / "fish_variables"
        self.variables.parent.mkdir(parents=True)
        self.header = (
            "# This file contains fish universal variable definitions.\n"
            "# VERSION: 3.0\n"
        )
        self.variables.write_text(
            self.header + f"SETUVAR last_dir:{self.tmp / 'dead-dir'}\n"
        )
        self.env = os.environ | {
            "HOME": str(self.home),
            "XDG_CONFIG_HOME": str(self.home / ".config"),
            "XDG_RUNTIME_DIR": str(self.tmp / "run"),
        }

    def run_guard(self, *extra):
        return subprocess.run(
            [
                "python3", str(GUARD), "--apply", "--home", str(self.home),
                "--mountinfo", str(self.mountinfo), *extra,
            ],
            env=self.env, capture_output=True, text=True, timeout=8,
        )

    def test_unavailable_path_symlink_is_parked_and_restored(self):
        target = self.mountpoint / "Android"
        symlink = self.home / "Android"
        symlink.symlink_to(target)
        path = f"{symlink / 'Sdk' / 'platform-tools'}:/usr/bin:/bin"
        result = self.run_guard("--path", path)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(symlink.exists() or symlink.is_symlink())
        parked = self.home / "Android.symlink-parked"
        self.assertTrue(parked.is_symlink())
        self.assertEqual(os.readlink(parked), str(target))

        target.mkdir(parents=True)
        result = self.run_guard("--path", path)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(symlink.is_symlink())
        self.assertEqual(os.readlink(symlink), str(target))
        self.assertFalse(parked.exists() or parked.is_symlink())

    def test_dead_last_dir_is_reset_to_home(self):
        self.assertTrue(self.variables.exists())
        result = self.run_guard("--path", "/usr/bin:/bin")
        self.assertEqual(result.returncode, 0, result.stderr)
        value = subprocess.run(
            ["fish", "-c", "printf '%s' $last_dir"],
            env=self.env, capture_output=True, text=True, timeout=5,
        ).stdout
        self.assertEqual(value, str(self.home))

    def test_live_symlink_and_live_last_dir_are_preserved(self):
        live = self.tmp / "live"
        live.mkdir()
        symlink = self.home / "Live"
        symlink.symlink_to(live)
        env = self.env
        self.variables.write_text(self.header + f"SETUVAR last_dir:{live}\n")
        result = self.run_guard("--path", f"{symlink}:/usr/bin:/bin")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(symlink.is_symlink())
        value = subprocess.run(
            ["fish", "-c", "printf '%s' $last_dir"],
            env=env, capture_output=True, text=True, timeout=5,
        ).stdout
        self.assertEqual(value, str(live))


if __name__ == "__main__":
    unittest.main()
