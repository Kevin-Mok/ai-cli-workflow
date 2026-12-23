#!/usr/bin/env python3
"""Exact content-addressed cache for the privacy gate's index scan."""
import json
import os
import shutil
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
GATE = REPO / "scripts" / "executable_privacy-gate"


def run(repo, *extra):
    return subprocess.run(
        ["python3", str(GATE), "check", "--plain", "--repo", str(repo), *extra],
        cwd=str(repo),
        capture_output=True,
        text=True,
        env={**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"},
    )


class GateCache(unittest.TestCase):
    def test_second_scan_reuses_cache_and_new_content_still_fails(self):
        with tempfile.TemporaryDirectory(prefix="privacy-gate-cache-") as temporary:
            repo = Path(temporary) / "repo"
            repo.mkdir()
            env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
                   "GIT_AUTHOR_NAME": "cache test", "GIT_AUTHOR_EMAIL": "cache@example.invalid",
                   "GIT_COMMITTER_NAME": "cache test", "GIT_COMMITTER_EMAIL": "cache@example.invalid"}
            subprocess.run(["git", "init", "-q", "-b", "main"], cwd=repo, check=True, env=env, capture_output=True)
            rules = Path(temporary) / "rules.json"
            rules.write_text(json.dumps({"forbidden_literals": [{"category": "personal_name", "value": "LEAK_MARKER"}], "forbidden_path_globs": []}))
            rules.chmod(0o600)
            for key, value in (("privacyGate.rules", str(rules)), ("user.name", "cache test"), ("user.email", "cache@example.invalid")):
                subprocess.run(["git", "config", key, value], cwd=repo, check=True, env=env, capture_output=True)
            (repo / "README.md").write_text("clean content\n")
            subprocess.run(["git", "add", "README.md"], cwd=repo, check=True, env=env, capture_output=True)
            baseline = {**env}
            subprocess.run(["git", "-c", "user.name=cache test", "-c", "user.email=cache@example.invalid",
                            "commit", "-q", "-m", "baseline", "--no-verify"], cwd=repo, check=True, env=baseline, capture_output=True)

            first = run(repo)
            self.assertEqual(first.returncode, 0, first.stderr)
            cache = repo / ".git" / "privacy-gate-cache.json"
            self.assertTrue(cache.is_file(), "cold scan must populate the cache")
            self.assertEqual(stat.S_IMODE(cache.stat().st_mode), 0o600)
            payload = json.loads(cache.read_text())
            self.assertIn("fingerprint", payload)
            self.assertGreaterEqual(len(payload["entries"]), 1)

            second = run(repo)
            self.assertEqual(second.returncode, 0, second.stderr)
            self.assertEqual(cache.read_text(), json.dumps(payload, sort_keys=True), "a warm scan must not rewrite the cache")

            (repo / "leak.txt").write_text("LEAK_MARKER payload\n")
            subprocess.run(["git", "add", "leak.txt"], cwd=repo, check=True, env=env, capture_output=True)
            third = run(repo)
            self.assertEqual(third.returncode, 1, "new unsafe content must fail even with a warm cache")
            self.assertIn("BLOCKED", third.stdout + third.stderr)


if __name__ == "__main__":
    unittest.main()
