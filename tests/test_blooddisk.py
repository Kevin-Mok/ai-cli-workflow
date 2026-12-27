"""Regression tests for dot_local/bin/executable_blooddisk."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
import unittest.mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "dot_local/bin/executable_blooddisk"
EMOJI = ("\U0001F300", "\U0001F680", "\u2705", "\u274c", "\U0001F4E6")

FAKE_MAKE = """\
#!/usr/bin/env bash
set -euo pipefail
project='{project}'
target="${{@: -1}}"
case "$target" in
  blooddisk)
    printf '#!/usr/bin/env bash\\necho "launch: $*"\\n' > "$project/blooddisk"
    chmod +x "$project/blooddisk"
    echo "fake make: built"
    ;;
  desktop)
    : > "$project/desktop-installed"
    echo "fake make: desktop"
    ;;
esac
"""


def load_module():
    spec = importlib.util.spec_from_loader(
        "blooddisk", importlib.machinery.SourceFileLoader("blooddisk", str(SCRIPT))
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_cli(args, env=None):
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True,
                          text=True, env=env, check=False)


class Checkout:
    """Fake BloodDisk checkout with fake make, blood and built binary."""

    def __init__(self, root: Path, stale: bool):
        self.project = root / "blooddisk"
        self.bin_dir = root / "bin"
        self.bin_dir.mkdir(parents=True)
        (self.project / "app").mkdir(parents=True)
        (self.project / "tools").mkdir()
        (self.project / "Makefile").write_text("all: blooddisk\n")
        (self.project / "workspace.blood").write_text("# workspace\n")
        (self.project / "app" / "main.blood").write_text("# app\n")
        (self.bin_dir / "blood").write_text("#!/usr/bin/env bash\nexit 0\n")
        (self.bin_dir / "blood").chmod(0o755)
        (self.bin_dir / "make").write_text(FAKE_MAKE.format(project=self.project))
        (self.bin_dir / "make").chmod(0o755)
        self.blood = self.bin_dir / "blood"
        if not stale:
            subprocess.run(["make", "blooddisk"], cwd=self.project, env=self.env(),
                           check=True, capture_output=True)

    def env(self, extra=None):
        env = dict(os.environ, PATH=f"{self.bin_dir}:{os.environ['PATH']}",
                   BLOOD_CC=str(self.blood))
        for name in ("BLOOD", "BLOODDISK_DIR"):
            env.pop(name, None)
        env.update(extra or {})
        return env


class CliTests(unittest.TestCase):
    def test_default_checkout_after_move(self):
        with tempfile.TemporaryDirectory() as home:
            root = Path(home) / "coding/blood"
            folder = "/mnt/phone/Internal shared storage"
            for parent in (root / "official", root):
                checkout = Checkout(parent, stale=False)
                result = run_cli(["--dry-run", "--json", folder], checkout.env({"HOME": home}))
                self.assertEqual(result.returncode, 0, result.stderr)
                plan = json.loads(result.stdout)
                self.assertEqual(plan["dir"], str(checkout.project))
                self.assertEqual(plan["args"], [folder])


    def test_help_uses_typed_name_and_exits_zero(self):
        result = run_cli(["--help"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("usage: blooddisk", result.stdout)

    def test_unknown_flag_exits_usage(self):
        result = run_cli(["--nope"])
        self.assertEqual(result.returncode, 2)
        self.assertIn("unknown flag: --nope", result.stderr)

    def test_missing_checkout_exits_usage(self):
        result = run_cli(["--dir", "/nonexistent/blooddisk"])
        self.assertEqual(result.returncode, 2)
        self.assertIn("/nonexistent/blooddisk", result.stderr)

    def test_bad_blood_path_exits_usage(self):
        result = run_cli(["--blood", "/nonexistent/blood"])
        self.assertEqual(result.returncode, 2)
        self.assertIn("/nonexistent/blood", result.stderr)


class PlanTests(unittest.TestCase):
    def test_dry_run_json_parses_and_plain_has_no_glyphs(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake = Checkout(Path(tmp), stale=True)
            result = run_cli(["--dir", str(fake.project), "--blood", str(fake.blood),
                              "--dry-run", "--json"])
            self.assertEqual(result.returncode, 0, result.stderr)
            plan = json.loads(result.stdout)
            self.assertTrue(plan["build"])
            self.assertEqual(plan["state"], "missing")
            plain = run_cli(["--dir", str(fake.project), "--blood", str(fake.blood),
                             "--dry-run", "--plain"])
            self.assertEqual(plain.returncode, 0, plain.stderr)
            for glyph in EMOJI:
                self.assertNotIn(glyph, plain.stdout)


class LaunchTests(unittest.TestCase):
    def test_builds_when_stale_then_forwards_app_args(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake = Checkout(Path(tmp), stale=True)
            result = run_cli(["--dir", str(fake.project), "--blood", str(fake.blood),
                              "--json", "--", "--scan", "/usr/share/icons"], env=fake.env())
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("launch: --scan /usr/share/icons", result.stdout)
            self.assertIn("built", result.stderr)

    def test_current_binary_skips_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake = Checkout(Path(tmp), stale=False)
            result = run_cli(["--dir", str(fake.project), "--blood", str(fake.blood),
                              "~/Downloads"], env=fake.env())
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("launch: ~/Downloads", result.stdout)
            self.assertNotIn("fake make: built", result.stdout)

    def test_desktop_refreshes_launcher(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake = Checkout(Path(tmp), stale=False)
            result = run_cli(["--dir", str(fake.project), "--blood", str(fake.blood),
                              "--desktop"], env=fake.env())
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((fake.project / "desktop-installed").is_file())

    def test_stale_detection_prefers_newer_sources(self):
        module = load_module()
        with tempfile.TemporaryDirectory() as tmp:
            fake = Checkout(Path(tmp), stale=False)
            self.assertFalse(module.is_stale(fake.project))
            binary = fake.project / "blooddisk"
            source = fake.project / "app" / "main.blood"
            newer = binary.stat().st_mtime + 5
            os.utime(source, (newer, newer))
            self.assertTrue(module.is_stale(fake.project))

    def test_missing_clang_names_the_install_command(self):
        module = load_module()
        with tempfile.TemporaryDirectory() as tmp, \
                unittest.mock.patch.dict(os.environ, {"PATH": tmp}, clear=False), \
                unittest.mock.patch.object(module, "LLVM_GLOB", f"{tmp}/*/clang"):
            os.environ.pop("BLOOD_CC", None)
            with self.assertRaises(RuntimeError) as caught:
                module.find_compiler()
            self.assertIn("apt install clang-20 lld-20", str(caught.exception))

    def test_build_failure_exits_runtime(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake = Checkout(Path(tmp), stale=True)
            (fake.bin_dir / "make").write_text("#!/usr/bin/env bash\nexit 1\n")
            result = run_cli(["--dir", str(fake.project), "--blood", str(fake.blood)],
                             env=fake.env())
            self.assertEqual(result.returncode, 3)
            self.assertIn("failed with exit 1", result.stderr)


if __name__ == "__main__":
    unittest.main()
