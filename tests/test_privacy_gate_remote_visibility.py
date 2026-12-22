import subprocess
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import privacy_gate  # noqa: E402


def fake_run(stdout, returncode=0, calls=None):
    def run(argv, **kwargs):
        if calls is not None:
            calls.append(argv)
        return SimpleNamespace(returncode=returncode, stdout=stdout)
    return run


class RemoteIsPrivateTests(unittest.TestCase):
    def test_private_gitea_repo_skips_scan(self):
        calls = []
        self.assertTrue(privacy_gate.remote_is_private(
            "git.kevin-mok.com:Kevin-Mok/private-repo.git",
            run=fake_run('{"private": true}', calls=calls)))
        self.assertEqual(calls[0][:2], ["tea", "api"])

    def test_public_gitea_repo_keeps_scan(self):
        self.assertFalse(privacy_gate.remote_is_private(
            "git.kevin-mok.com:Kevin-Mok/open.git", run=fake_run('{"private": false}')))

    def test_private_github_repo_skips_scan(self):
        calls = []
        self.assertTrue(privacy_gate.remote_is_private(
            "github.com:Kevin-Mok/secret.git", run=fake_run("true\n", calls=calls)))
        self.assertEqual(calls[0][:3], ["gh", "repo", "view"])

    def test_public_github_repo_keeps_scan(self):
        self.assertFalse(privacy_gate.remote_is_private(
            "github.com:Kevin-Mok/ai-cli-workflow.git", run=fake_run("false\n")))

    def test_unknown_host_keeps_scan(self):
        self.assertFalse(privacy_gate.remote_is_private(
            "https://example.invalid/x/y.git", run=fake_run('{"private": true}')))

    def test_lookup_failure_keeps_scan(self):
        self.assertFalse(privacy_gate.remote_is_private(
            "github.com:Kevin-Mok/x.git", run=fake_run("", returncode=1)))

    def test_missing_cli_keeps_scan(self):
        def boom(argv, **kwargs):
            raise FileNotFoundError(argv[0])
        self.assertFalse(privacy_gate.remote_is_private("github.com:Kevin-Mok/x.git", run=boom))


if __name__ == "__main__":
    unittest.main()
