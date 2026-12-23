#!/usr/bin/env python3
"""End-to-end latency budget for a fish shortcut: prompt enter to pushed.

Runs the real helper, render, sync-shortcuts and abbreviation checker inside a
disposable HOME and a disposable git repository that carries this repository's
real privacy-gate hooks, then pushes to a local bare remote. The alias never
touches the live catalog or the real repository, so the check is repeatable.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BUDGET_SECONDS = 30.0
ALIAS = "zlat"
TARGET = "~/Pictures"
EXPECTED = f"cd {TARGET}"


def run(command, cwd, env, stdin=None, check=True):
    result = subprocess.run(
        command,
        cwd=str(cwd),
        env=env,
        input=stdin,
        text=True,
        capture_output=True,
    )
    if check and result.returncode != 0:
        raise AssertionError(
            f"command failed ({result.returncode}): {' '.join(command)}\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )
    return result


class FishAliasLatency(unittest.TestCase):
    def test_prompt_enter_to_pushed_under_budget(self):
        stages = {}
        with tempfile.TemporaryDirectory(prefix="fish-alias-latency-") as temporary:
            root = Path(temporary)
            home = root / "home"
            repo = root / "repo"
            remote = root / "remote.git"
            for directory in (home / "aliases", home / ".config/fish", home / ".config/ranger", repo):
                directory.mkdir(parents=True, exist_ok=True)
            for name in ("key_files", "key_aliases"):
                (home / "aliases" / name).touch()
            env = {
                **os.environ,
                "HOME": str(home),
                "GIT_CONFIG_GLOBAL": os.devnull,
                "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_AUTHOR_NAME": "latency test",
                "GIT_AUTHOR_EMAIL": "latency@example.invalid",
                "GIT_COMMITTER_NAME": "latency test",
                "GIT_COMMITTER_EMAIL": "latency@example.invalid",
            }

            shutil.copytree(REPO / "aliases", repo / "aliases")
            shutil.copytree(REPO / "scripts", repo / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
            run(["git", "init", "-q", "-b", "main"], repo, env)
            run(["git", "add", "-A"], repo, env)
            run(["git", "commit", "-q", "-m", "test fixture baseline"], repo, env)
            run(["git", "init", "-q", "--bare", "-b", "main", str(remote)], root, env)
            run(["git", "remote", "add", "origin", str(remote)], repo, env)

            # Real privacy-gate hooks, installed after the fixture baseline so
            # only the measured commit pays for them.
            hook_target = repo / ".git" / "hooks"
            for name in ("pre-commit", "pre-push"):
                shutil.copy2(REPO / ".git" / "hooks" / name, hook_target / name)
                (hook_target / name).chmod(0o755)
            shutil.copytree(
                REPO / ".git" / "hooks" / "privacy-gate.d",
                hook_target / "privacy-gate.d",
                ignore=shutil.ignore_patterns("__pycache__"),
            )

            started = time.monotonic()

            def stage(name, function):
                mark = time.monotonic()
                function()
                stages[name] = round(time.monotonic() - mark, 2)

            stage("helper", lambda: run(
                [
                    sys.executable,
                    str(REPO / "dot_agents/skills/fish-alias/scripts/fish_alias.py"),
                    "--repo", str(repo),
                    "--apply",
                    "--plain",
                ],
                repo,
                os.environ,
                stdin=json.dumps({"input": f"{ALIAS} {TARGET}", "kind": "dirs"}),
            ))

            def deploy():
                # Chezmoi data lives in the real HOME, so render there and
                # write the result only into the sandbox catalog.
                rendered = run(
                    ["chezmoi", "execute-template"],
                    repo,
                    os.environ,
                    stdin=(repo / "aliases/key_dirs.tmpl").read_text(),
                ).stdout
                (home / "aliases/key_dirs").write_text(rendered)
                run(["bash", str(repo / "scripts/executable_sync-shortcuts")], repo, env)

            stage("deploy", deploy)

            catalog = home / ".config/fish/key_abbr.fish"
            self.assertIn(f"abbr {ALIAS} '{EXPECTED}'", catalog.read_text())

            stage("check", lambda: run(
                [
                    sys.executable,
                    str(REPO / "scripts/executable_check-fish-abbr"),
                    ALIAS,
                    EXPECTED,
                ],
                repo,
                env,
            ))

            stage("commit", lambda: run(
                ["git", "commit", "-q", "-am", f"feat(aliases): add {ALIAS} latency probe"],
                repo,
                env,
            ))

            def push():
                run(["git", "push", "-q", "origin", "main"], repo, env)

            stage("push", push)

            # The sandbox repository is too small to price the real commit hook,
            # so time the real privacy gate's index scan read-only in REPO.
            stage("real_gate", lambda: run(
                [sys.executable, str(REPO / "scripts/executable_privacy-gate"), "check", "--plain"],
                REPO,
                os.environ,
            ))
            elapsed = time.monotonic() - started

            pushed = run(["git", "rev-parse", "main"], remote, env).stdout.strip()
            head = run(["git", "rev-parse", "HEAD"], repo, env).stdout.strip()
            self.assertEqual(pushed, head, "remote did not receive the alias commit")

        print(json.dumps({"seconds": round(elapsed, 2), "budget": BUDGET_SECONDS, "stages": stages}))
        self.assertLess(elapsed, BUDGET_SECONDS, f"prompt-enter to pushed took {elapsed:.2f}s")


if __name__ == "__main__":
    unittest.main()
