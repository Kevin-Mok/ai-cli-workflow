#!/usr/bin/env python3
"""Tests for scripts/executable_blood-build (the local Blood compile command).

The real Blood compiler is not required: a fake compiler writes a small
executable, so the tests prove the argument handling, discovery, output shapes
and exit codes without compiling anything.
"""

import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
BUILD = REPO_ROOT / "scripts" / "executable_blood-build"

EMOJI = re.compile(r"[\u2600-\u27BF\U0001F000-\U0001FAFF]")


FAKE_BLOOD = """#!/usr/bin/env bash
set -u
out=
while [ $# -gt 0 ]; do
    case $1 in
        -o) out=$2; shift ;;
    esac
    shift
done
[ -n "$out" ] || { echo 'fake blood: no -o' >&2; exit 9; }
printf '#!/bin/sh\\nexit 0\\n' > "$out"
chmod +x "$out"
exit 0
"""


def write_project(root: Path, name: str = "proj", entry: str = "demo.main") -> Path:
    """A minimal Blood checkout: workspace.blood + package.blood with an entry."""
    proj = root / name
    (proj / "app").mkdir(parents=True)
    (proj / "workspace.blood").write_text(
        'Workspace {\n    toolchain: "0.0.22"\n    members: ["app"]\n}\n',
        encoding="utf-8",
    )
    (proj / "package.blood").write_text(
        f'Package {{\n    name: "{name}"\n    src: "app"\n    entry: "{entry}"\n}}\n',
        encoding="utf-8",
    )
    return proj


class BloodBuildTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="blood-build-test-"))
        self.root = self.tmp / "coding"
        self.root.mkdir()
        self.blood = self.tmp / "fake-blood"
        self.blood.write_text(FAKE_BLOOD, encoding="utf-8")
        self.blood.chmod(0o755)
        self.logs = self.tmp / "logs"
        self.proj = write_project(self.root)
        self.env = dict(os.environ)
        self.env.update(
            BLOOD=str(self.blood),
            BLOOD_PROJECTS_ROOT=str(self.root),
            BLOOD_BUILD_LOG_DIR=str(self.logs),
            BLOOD_CC="sh",
            BLOOD_TOOLCHAIN="0.0.22",
        )

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_script(self, *args, cwd=None):
        return subprocess.run(
            [str(BUILD), *args],
            cwd=str(cwd or self.tmp),
            env=self.env,
            text=True,
            capture_output=True,
            timeout=60,
        )

    # -- usage -------------------------------------------------------------

    def test_help_exits_zero_and_names_the_typed_command(self):
        result = self.run_script("--help")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Usage:", result.stdout)
        self.assertIn("blood-build", result.stdout)

    def test_unknown_flag_exits_2_and_names_it(self):
        result = self.run_script("--nope")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--nope", result.stderr)

    def test_missing_project_exits_2_and_names_it(self):
        result = self.run_script("ghost")
        self.assertEqual(result.returncode, 2)
        self.assertIn("ghost", result.stderr)

    def test_outside_a_project_exits_2(self):
        result = self.run_script()
        self.assertEqual(result.returncode, 2)

    def test_list_prints_catalog(self):
        result = self.run_script("--list")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("bmoi", result.stdout)
        self.assertIn("skipped:", result.stdout + result.stderr)

    # -- building ----------------------------------------------------------

    def test_builds_named_project_locally(self):
        result = self.run_script("proj")
        self.assertEqual(result.returncode, 0, result.stderr)
        out = self.root / "proj" / "build" / "proj"
        self.assertTrue(out.is_file())
        self.assertTrue(os.access(out, os.X_OK))

    def test_detects_project_from_inside_it(self):
        result = self.run_script(cwd=self.proj / "app")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.proj / "build" / "proj").is_file())

    def test_exported_toolchain_pin(self):
        self.env["BLOOD_TOOLCHAIN"] = "9.9.9"
        result = self.run_script("proj")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("blood 9.9.9", result.stderr)

    def test_output_override(self):
        out = self.tmp / "custom" / "demo"
        result = self.run_script("-o", str(out), "proj")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(out.is_file())

    def test_check_runs_the_binary(self):
        result = self.run_script("--check", "proj")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_dry_run_changes_nothing(self):
        result = self.run_script("--dry-run", "proj")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("would build", result.stderr)
        self.assertFalse((self.proj / "build").exists())

    def test_all_builds_discovered_projects(self):
        write_project(self.root, "other")
        result = self.run_script("--all")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.root / "proj" / "build" / "proj").is_file())
        self.assertTrue((self.root / "other" / "build" / "other").is_file())

    def test_build_failure_exits_3(self):
        failing = self.tmp / "fail-blood"
        failing.write_text("#!/usr/bin/env bash\nexit 1\n", encoding="utf-8")
        failing.chmod(0o755)
        self.env["BLOOD"] = str(failing)
        result = self.run_script("proj")
        self.assertEqual(result.returncode, 3)
        self.assertIn("failed", result.stderr)

    def test_all_keeps_going_after_a_failure(self):
        write_project(self.root, "other")
        failing = self.tmp / "fail-blood"
        failing.write_text(
            "#!/usr/bin/env bash\n"
            'case "$PWD" in */proj) exit 1 ;; esac\n'
            'out=""; while [ $# -gt 0 ]; do case $1 in -o) out=$2; shift ;; esac; shift; done\n'
            'printf "#!/bin/sh\\nexit 0\\n" > "$out"; chmod +x "$out"\n',
            encoding="utf-8",
        )
        failing.chmod(0o755)
        self.env["BLOOD"] = str(failing)
        result = self.run_script("--all")
        self.assertEqual(result.returncode, 3)
        self.assertTrue((self.root / "other" / "build" / "other").is_file())

    # -- output shapes -----------------------------------------------------

    def test_plain_has_no_emoji(self):
        result = self.run_script("--plain", "--dry-run", "proj")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIsNone(EMOJI.search(result.stdout + result.stderr))

    def test_json_parses(self):
        result = self.run_script("--json", "proj")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["tool"], "blood-build")
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["built"][0]["name"], "proj")

    def test_json_reports_failure(self):
        failing = self.tmp / "fail-blood"
        failing.write_text("#!/usr/bin/env bash\nexit 1\n", encoding="utf-8")
        failing.chmod(0o755)
        self.env["BLOOD"] = str(failing)
        result = self.run_script("--json", "proj")
        self.assertEqual(result.returncode, 3)
        payload = json.loads(result.stdout)
        self.assertFalse(payload["ok"])
        self.assertEqual(payload["failed"][0]["name"], "proj")


if __name__ == "__main__":
    unittest.main()
