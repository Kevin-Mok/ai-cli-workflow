#!/usr/bin/env python3
"""Exercise the private personal-context sync script with synthetic repositories."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "dot_local/bin/executable_personal-context-sync"
)


def git(cwd, *args):
    return subprocess.run(
        ["git", "-C", str(cwd), *args],
        capture_output=True,
        text=True,
        check=True,
    )


class PersonalContextSyncTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="personal-context-sync-")
        self.addCleanup(self.temp.cleanup)
        base = Path(self.temp.name)
        self.remote = base / "remote.git"
        self.work = base / "work"
        git(base, "init", "--bare", "--quiet", str(self.remote))
        git(base, "clone", "--quiet", str(self.remote), str(self.work))
        git(self.work, "config", "user.name", "Synthetic User")
        git(self.work, "config", "user.email", "user@example.invalid")
        self.write("README.md", "synthetic private context\n")
        self.write(".gitignore", "ai-context/.context.lock\nai-context/cache/\n")
        git(self.work, "add", "README.md", ".gitignore")
        git(self.work, "commit", "--quiet", "-m", "init")
        git(self.work, "push", "--quiet", "-u", "origin", "HEAD")

    def write(self, relative, content):
        path = self.work / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def run_sync(self, *args):
        return subprocess.run(
            [str(SCRIPT), "--root", str(self.work), *args],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_help_and_invalid_flags(self):
        help_result = subprocess.run([str(SCRIPT), "--help"], capture_output=True, text=True)
        self.assertEqual(help_result.returncode, 0)
        self.assertIn("--dry-run", help_result.stdout)
        bad = self.run_sync("--bogus")
        self.assertEqual(bad.returncode, 2)
        self.assertIn("unknown argument", bad.stderr)

    def test_sync_commits_pushes_and_excludes_runtime_files(self):
        self.write("ai-context/context.json", '{"revision": 1}\n')
        self.write("ai-context/.context.lock", "")
        self.write("ai-context/cache/topic-briefs.json", "{}\n")
        dry = self.run_sync("--dry-run", "--json")
        self.assertEqual(dry.returncode, 0, dry.stderr)
        self.assertEqual(json.loads(dry.stdout)["dirty"], True)
        self.assertIn("ai-context/context.json", git(self.work, "status", "--porcelain", "-uall").stdout)
        result = self.run_sync("--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertTrue(payload["committed"])
        self.assertTrue(payload["pushed"])
        tracked = git(self.work, "ls-files").stdout.splitlines()
        self.assertIn("ai-context/context.json", tracked)
        self.assertNotIn("ai-context/.context.lock", tracked)
        self.assertNotIn("ai-context/cache/topic-briefs.json", tracked)
        remote_log = git(self.remote, "log", "--oneline", "-1").stdout.strip()
        self.assertIn("sync private memory", remote_log)
        again = self.run_sync("--json")
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertFalse(json.loads(again.stdout)["committed"])
        self.assertFalse(json.loads(again.stdout)["pushed"])

    def test_no_push_keeps_commit_local(self):
        self.write("ai-context/context.json", '{"revision": 2}\n')
        result = self.run_sync("--no-push", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertTrue(payload["committed"])
        self.assertFalse(payload["pushed"])
        self.assertEqual(payload["ahead"], 1)


if __name__ == "__main__":
    unittest.main()
