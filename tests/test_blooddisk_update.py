"""Regression tests for dot_local/bin/executable_blooddisk-update.

The release fixture is built locally, so these tests never touch the network.
"""

from __future__ import annotations

import hashlib
import importlib.machinery
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "dot_local/bin/executable_blooddisk-update"
ARCHIVE_NAME = "blooddisk-linux-x86_64.tar.gz"
RELEASE_ROOT = "blooddisk-linux-x86_64"
GLYPHS = ("\U0001F300", "\u2705", "\u274c", "\u26a0", "\U0001F510", "\U0001F4E6",
          "\U0001F680", "\U0001F9B8", "\u2b07")


def load_module():
    spec = importlib.util.spec_from_loader(
        "blooddisk_update",
        importlib.machinery.SourceFileLoader("blooddisk_update", str(SCRIPT)),
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_cli(args, env=None):
    clean = dict(os.environ)
    for name in ("BLOODDISK_RELEASE_DIR", "BLOODDISK_REPO"):
        clean.pop(name, None)
    clean.update(env or {})
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True,
                          text=True, env=clean, check=False)


def build_release(directory: Path, *, version: str = "0.3.0", archive_name: str = ARCHIVE_NAME,
                  root: str = RELEASE_ROOT, app_script: str | None = None,
                  checksum: str | None = None, desktop_script: str | None = None):
    """Create a release archive plus SHA-256 file that mirrors tools/package-linux."""
    stage = directory / "stage"
    if stage.exists():
        shutil.rmtree(stage)
    root_dir = stage / root
    (root_dir / "assets" / "marks").mkdir(parents=True)
    (root_dir / "tools").mkdir()
    (root_dir / "README.txt").write_text(
        f"BloodDisk {version} for x86-64 Linux\n\nRun ./blooddisk in this folder.\n")
    (root_dir / "assets" / "marks" / "stack.svg").write_text("<svg></svg>\n")
    binary = root_dir / "blooddisk"
    binary.write_text(app_script or '#!/usr/bin/env bash\necho "launch: $*"\n')
    binary.chmod(0o755)
    desktop = root_dir / "tools" / "desktop"
    desktop.write_text(desktop_script or "#!/usr/bin/env bash\ntouch desktop-installed\n")
    desktop.chmod(0o755)
    archive = directory / archive_name
    with tarfile.open(archive, "w:gz") as tar:
        tar.add(root_dir, arcname=root)
    digest = checksum or hashlib.sha256(archive.read_bytes()).hexdigest()
    (directory / f"{archive_name}.sha256").write_text(f"{digest}  {archive_name}\n")
    return archive, digest


class CliTests(unittest.TestCase):
    def test_help_uses_typed_name_and_exits_zero(self):
        result = run_cli(["--help"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("usage: blooddisk-update", result.stdout)

    def test_unknown_flag_exits_usage(self):
        result = run_cli(["--nope"])
        self.assertEqual(result.returncode, 2)
        self.assertIn("--nope", result.stderr)

    def test_missing_archive_exits_usage_naming_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "blooddisk-linux-x86_64.tar.gz"
            result = run_cli(["--archive", str(missing), "--install", str(Path(tmp) / "app")])
            self.assertEqual(result.returncode, 2)
            self.assertIn(str(missing), result.stderr)

    def test_missing_checksum_exits_usage_naming_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive, _ = build_release(Path(tmp))
            (Path(tmp) / f"{ARCHIVE_NAME}.sha256").unlink()
            result = run_cli(["--archive", str(archive), "--install", str(Path(tmp) / "app")])
            self.assertEqual(result.returncode, 2)
            self.assertIn(f"{ARCHIVE_NAME}.sha256", result.stderr)

    def test_dry_run_json_parses_without_network(self):
        result = run_cli(["--dry-run", "--json"])
        self.assertEqual(result.returncode, 0, result.stderr)
        plan = json.loads(result.stdout)
        self.assertTrue(plan["dry_run"])
        self.assertEqual(plan["requested"], "latest")
        self.assertEqual(plan["install"], str(Path.home() / ".local" / "opt" / RELEASE_ROOT))

    def test_bad_version_exits_usage(self):
        result = run_cli(["--version", "latest-ish", "--dry-run"])
        self.assertEqual(result.returncode, 2)
        self.assertIn("--version", result.stderr)

    def test_bad_install_and_run_flags_conflict(self):
        result = run_cli(["--run", "--no-run"])
        self.assertEqual(result.returncode, 2)
        self.assertIn("cannot be used together", result.stderr)

    def test_install_inside_checkout_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            checkout = Path(tmp) / "blooddisk"
            (checkout / "app").mkdir(parents=True)
            (checkout / "Makefile").write_text("all: blooddisk\n")
            archive, _ = build_release(Path(tmp))
            result = run_cli(["--archive", str(archive), "--install", str(checkout)])
            self.assertEqual(result.returncode, 2)
            self.assertIn("checkout", result.stderr)


class ChecksumTests(unittest.TestCase):
    def test_parse_accepts_starred_binary_name(self):
        module = load_module()
        digest = "a" * 64
        self.assertEqual(module.parse_checksum(f"{digest}  *blooddisk.tar.gz\n")[0], digest)

    def test_parse_rejects_malformed_line(self):
        module = load_module()
        text = "not-a-digest  blooddisk-linux-x86_64.tar.gz\n"
        with self.assertRaises(module.UsageError) as caught:
            module.parse_checksum(text)
        self.assertIn("checksum", str(caught.exception))

    def test_checksum_mismatch_stops_before_extracting(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive, digest = build_release(Path(tmp), checksum="b" * 64)
            install = Path(tmp) / "install"
            result = run_cli(["--archive", str(archive), "--install", str(install),
                              "--no-run", "--json"])
            self.assertEqual(result.returncode, 3)
            self.assertIn("SHA-256 mismatch", result.stderr)
            self.assertIn(digest, result.stderr)
            self.assertFalse(install.exists())


class InstallTests(unittest.TestCase):
    def test_installs_release_and_reports_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive, digest = build_release(Path(tmp))
            install = Path(tmp) / "app"
            result = run_cli(["--archive", str(archive), "--install", str(install),
                              "--no-run", "--json"])
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertTrue(report["ok"])
            self.assertEqual(report["version"], "0.3.0")
            self.assertEqual(report["sha256"], digest)
            self.assertEqual(report["install"], str(install))
            self.assertFalse(report["launched"])
            binary = install / "blooddisk"
            self.assertTrue(binary.is_file())
            self.assertTrue(os.access(binary, os.X_OK))
            self.assertTrue((install / "assets" / "marks" / "stack.svg").is_file())

    def test_update_replaces_previous_version_and_reports_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            old_archive, _ = build_release(Path(tmp), version="0.2.0")
            install = Path(tmp) / "app"
            first = run_cli(["--archive", str(old_archive), "--install", str(install), "--no-run"])
            self.assertEqual(first.returncode, 0, first.stderr)
            new_archive, _ = build_release(Path(tmp), version="0.3.0")
            result = run_cli(["--archive", str(new_archive), "--install", str(install),
                              "--no-run", "--json"])
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report["previous"], "0.2.0")
            self.assertEqual(report["version"], "0.3.0")
            self.assertIn("BloodDisk 0.3.0", (install / "README.txt").read_text())
            leftovers = [p.name for p in install.parent.iterdir() if p.name.startswith(".")]
            self.assertEqual(leftovers, [])

    def test_plain_output_has_no_glyphs_and_default_has_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive, _ = build_release(Path(tmp))
            install = Path(tmp) / "app"
            base = ["--archive", str(archive), "--install", str(install), "--dry-run"]
            plain = run_cli([*base, "--plain"])
            self.assertEqual(plain.returncode, 0, plain.stderr)
            for glyph in GLYPHS:
                self.assertNotIn(glyph, plain.stdout)
                self.assertNotIn(glyph, plain.stderr)
            decorated = run_cli(base)
            self.assertEqual(decorated.returncode, 0, decorated.stderr)
            self.assertIn("\u2139", decorated.stdout)

    def test_desktop_flag_refreshes_menu_entry(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive, _ = build_release(Path(tmp))
            install = Path(tmp) / "app"
            result = run_cli(["--archive", str(archive), "--install", str(install),
                              "--desktop", "--no-run"])
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((install / "desktop-installed").is_file())

    def test_launch_forwards_app_arguments(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive, _ = build_release(Path(tmp))
            install = Path(tmp) / "app"
            result = run_cli(["--archive", str(archive), "--install", str(install),
                              "--run", "--", "--scan", "/usr/share/icons"])
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("launch: --scan /usr/share/icons", result.stdout)


class ArchiveSafetyTests(unittest.TestCase):
    def test_parent_traversal_member_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / ARCHIVE_NAME
            with tarfile.open(archive, "w:gz") as tar:
                info = tarfile.TarInfo(f"../escape-{Path(tmp).name}.txt")
                info.size = 3
                tar.addfile(info, io.BytesIO(b"bad"))
            digest = hashlib.sha256(archive.read_bytes()).hexdigest()
            (Path(tmp) / f"{ARCHIVE_NAME}.sha256").write_text(f"{digest}  {ARCHIVE_NAME}\n")
            install = Path(tmp) / "app"
            result = run_cli(["--archive", str(archive), "--install", str(install), "--no-run"])
            self.assertEqual(result.returncode, 3)
            self.assertIn("unsafe", result.stderr.lower())
            self.assertFalse(install.exists())
            self.assertFalse((Path(tmp) / f"escape-{Path(tmp).name}.txt").exists())

    def test_missing_release_root_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive, _ = build_release(Path(tmp), root="wrong-name")
            install = Path(tmp) / "app"
            result = run_cli(["--archive", str(archive), "--install", str(install), "--no-run"])
            self.assertEqual(result.returncode, 3)
            self.assertIn(RELEASE_ROOT, result.stderr)


if __name__ == "__main__":
    unittest.main()
