#!/usr/bin/env python3
"""Disposable-repository checks for the staged privacy gate and Git hook.

All synthetic sensitive bytes stay in temporary directories. Captured subprocess
output is never attached to assertions, including deliberately refused commits.
"""

import json
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import uuid


ROOT = Path(__file__).resolve().parents[1]
GATE = ROOT / "scripts" / "executable_privacy-gate"


class PrivacyGateTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.base = Path(self.directory.name)
        self.repo = self.base / "repo"
        self.repo.mkdir()
        home = self.base / "home"
        home.mkdir()
        self.env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        self.env.update(HOME=str(home), XDG_CONFIG_HOME=str(home / ".config"), GIT_CONFIG_NOSYSTEM="1", GIT_TERMINAL_PROMPT="0")
        self.git("init", "-q")
        self.git("config", "user.name", "Example Maintainer")
        self.git("config", "user.email", "maintainer@example.invalid")
        self.git("config", "commit.gpgsign", "false")
        self.git("config", "core.autocrlf", "false")

    def invoke(self, command, *, input=None):
        return subprocess.run(command, cwd=self.repo, env=self.env, input=input, capture_output=True)

    def git(self, *arguments, input=None, expected=0):
        result = self.invoke(["git", *arguments], input=input)
        if expected is not None:
            self.assertEqual(result.returncode, expected, "Git fixture operation failed (output suppressed)")
        return result

    def gate(self, *arguments):
        return self.invoke([sys.executable, str(GATE), "--repo", str(self.repo), *arguments])

    def write(self, name, content):
        target = self.repo / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return target

    def stage(self, name, content):
        target = self.write(name, content)
        self.git("add", "--", name)
        return target

    def install(self):
        self.assertEqual(self.gate("install").returncode, 0, "gate installation failed (output suppressed)")

    def commit(self, expected=0):
        return self.git("commit", "-qm", "fixture update", expected=expected)

    def baseline(self):
        self.stage("safe.txt", "public example\n")
        self.commit()

    def no_leak(self, result, *values):
        output = result.stdout + result.stderr
        for value in values:
            self.assertTrue(value.encode() not in output, "sensitive fixture leaked into captured output")

    def blocked(self, *values):
        before_head = self.git("rev-parse", "--verify", "HEAD", expected=None).stdout
        before_index = self.git("ls-files", "--stage", "-z").stdout
        result = self.commit(expected=1)
        self.no_leak(result, *values)
        self.assertEqual(self.git("rev-parse", "--verify", "HEAD", expected=None).stdout, before_head)
        self.assertEqual(self.git("ls-files", "--stage", "-z").stdout, before_index)
        return result

    def test_show_values_reads_index_with_exact_location_and_context(self):
        value = "ghp_" + "aB7C9dE2" * 5
        target = self.stage("candidate.txt", "safe heading\n" + value + "\n")
        target.write_text("unstaged replacement\n")
        result = self.gate("check", "--show-values", "--json", "--plain")
        self.assertEqual(result.returncode, 1, "review must preserve refusal")
        rows = json.loads(result.stdout)["matches"]
        self.assertTrue(any(r["file"] == "candidate.txt" and r["line"] == 2
                            and r["category"] == "provider_token" and r["value"] == value
                            and r["context"] == value for r in rows), "indexed exact value/location absent")
        self.no_leak(self.gate("check", "--details"), value)

    def test_show_values_reports_each_occurrence_and_escapes_terminal_controls(self):
        address = "fixture" + "@private.example"
        self.stage("odd\x1b[31m.txt", address + "\n" + address + "\n")
        result = self.gate("check", "--show-values", "--json")
        self.assertEqual(result.returncode, 1)
        rows = json.loads(result.stdout)["matches"]
        self.assertEqual([r["line"] for r in rows if r["category"] == "email"], [1, 2])
        self.assertNotIn(b"\x1b", result.stdout, "terminal control must be escaped")

    def test_show_values_reads_frozen_tree_and_private_literals(self):
        value = "Private Fixture Person"
        rules = self.base / "rules.json"
        rules.write_text(json.dumps({"forbidden_literals": [{"category": "personal_name", "value": value}], "forbidden_path_globs": []}))
        rules.chmod(0o600)
        self.git("config", "privacyGate.rules", str(rules))
        self.stage("profile.txt", "heading\n" + value + "\n")
        tree = self.git("write-tree").stdout.decode().strip()
        self.stage("profile.txt", "safe newer index\n")
        result = self.gate("check", "--tree", tree, "--show-values", "--json")
        self.assertEqual(result.returncode, 1)
        rows = json.loads(result.stdout)["matches"]
        self.assertTrue(any(r["value"] == value and r["line"] == 2 and r["source"] == "tree" for r in rows))

    def test_show_values_reads_lfs_payload(self):
        value = "ghp_" + "aB7C9dE2" * 5
        self.lfs_pointer(("heading\n" + value).encode())
        result = self.gate("check", "--show-values", "--json")
        self.assertEqual(result.returncode, 1)
        rows = json.loads(result.stdout)["matches"]
        self.assertTrue(any(r["value"] == value and r["line"] == 2 and r["source"] == "lfs" for r in rows))

    def test_show_values_installed_chezmoi_layout(self):
        installed = self.base / "installed"
        installed.mkdir()
        for name in ("executable_privacy-gate", "privacy_gate.py", "executable_audit-public-history", "privacy_gate_approvals.json"):
            shutil.copyfile(ROOT / "scripts" / name, installed / name.removeprefix("executable_"))
        value = "ghp_" + "aB7C9dE2" * 5
        self.stage("candidate.txt", value)
        result = self.invoke([sys.executable, str(installed / "privacy-gate"), "check", "--show-values", "--json"])
        self.assertEqual(result.returncode, 1, "installed layout must load scanner")
        rows = json.loads(result.stdout)["matches"]
        self.assertTrue(any(r["value"] == value for r in rows))
        result = self.invoke([sys.executable, str(installed / "privacy-gate"), "install"])
        self.assertEqual(result.returncode, 0, "installed layout must preserve bundle installation")

    def test_show_values_human_output_fits_narrow_terminal_without_losing_values(self):
        value = "fixture" + "@private.example"
        self.stage("long-directory-name/" * 4 + "candidate.txt", value + "\n" + value)
        self.env["COLUMNS"] = "48"
        result = self.gate("check", "--show-values", "--plain")
        self.assertEqual(result.returncode, 1)
        text = result.stdout.decode()
        self.assertIn("Value:", text)
        self.assertIn(value, text)
        self.assertNotIn('"context":', text)
        self.assertTrue(all(len(line) <= 48 for line in text.splitlines()), "human output exceeds terminal width")

    def test_show_values_json_is_one_pretty_document(self):
        self.stage("candidate.txt", "test-only api_key=test-only")
        result = self.gate("check", "--show-values", "--json")
        self.assertEqual(result.returncode, 1)
        doc = json.loads(result.stdout)
        self.assertEqual(doc["status"], "blocked")
        self.assertEqual(doc["finding_count"], 1)
        self.assertIn(b'\n  "matches": [', result.stdout)
        self.assertEqual(doc["matches"][0]["value"], "test-only")

    def test_show_values_json_safe_candidate(self):
        self.stage("candidate.txt", "safe public text")
        result = self.gate("check", "--show-values", "--json")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout)["matches"], [])

    def test_show_values_is_check_only(self):
        result = self.gate("install", "--show-values")
        self.assertEqual(result.returncode, 2)
        self.assertFalse((self.repo / ".git/hooks/pre-commit").exists())

    def test_gate_entry_point_exists(self):
        self.assertTrue(GATE.is_file(), "privacy gate entry point is absent")

    def test_initial_safe_commit_and_repair_succeed(self):
        self.install()
        self.stage("safe.txt", "email=user@example.com\nsession_id=00000000-0000-0000-0000-000000000000\n")
        self.commit()
        secret = "sk-proj-" + "aB7C9dE2" * 8
        self.stage("safe.txt", secret)
        self.blocked(secret)
        self.stage("safe.txt", "repaired public example\n")
        self.commit()
        self.assertEqual(self.gate().returncode, 0)

    def test_provider_tokens_block_actual_commit_without_leaking_filename(self):
        self.install()
        for prefix, body in (("sk-proj-", "aB7C9dE2" * 8), ("ghp_", "aB7C9dE2" * 5), ("AKIA", "A7B8C9D0E1F2G3H4")):
            secret = prefix + body
            name = "private-" + secret + ".txt"
            self.stage(name, "value=" + secret + "\n")
            details = self.gate("check", "--details")
            self.assertEqual(details.returncode, 1, "details scan failed to refuse token")
            self.no_leak(details, secret, name)
            self.blocked(secret, name)
            self.git("rm", "--cached", "--", name)
            (self.repo / name).unlink()

    def test_quoted_json_credential_blocks(self):
        self.install()
        secret = "credential-" + "8eAf4bCD" * 5
        self.stage("settings.json", json.dumps({"api_" + "key": secret}))
        self.blocked(secret)

    def test_private_key_blocks(self):
        self.install()
        marker = "-----BEGIN " + "PRIVATE KEY-----"
        self.stage("key.txt", marker + "\n" + "ZmFrZWtleWJ5dGVz" * 8 + "\n")
        self.blocked(marker)

    def test_nested_runtime_json_blocks(self):
        self.install()
        for depth in range(3):
            identifier = str(uuid.uuid4())
            payload = json.dumps({"thread_id": identifier})
            for _ in range(depth):
                payload = json.dumps({"response": payload})
            self.stage("runtime.json", payload)
            self.blocked(identifier)

    def test_private_paths_block_even_safe_bytes_and_force_add(self):
        self.install()
        for name in ("benchmarks/metaprompt/runs/one/raw.json", "benchmarks/metaprompt-selection/runs/one/raw.json", ".env", "recovery/snapshot.json", "recoveries/snapshot.json"):
            self.write(name, "public placeholder\n")
            self.git("add", "-f", "--", name)
            self.blocked(name)
            self.git("rm", "--cached", "--", name)
            (self.repo / name).unlink()

    def test_indexed_home_paths_and_recovery_named_sources_commit(self):
        self.install()
        self.stage("setup.md", "Project: /home/private-fixture/coding/project\nMac: /Users/private-fixture/project\n")
        self.stage("restart_recovery.py", "def recover():\n    return True\n")
        self.stage("tests/test_restart_recovery.py", "assert True\n")
        self.stage("docs/restart-recovery.md", "Restart history recovery instructions.\n")
        self.commit()
        self.stage("docs/restart-recovery.md", "Updated restart history recovery instructions.\n")
        self.commit()

    def test_token_in_recovery_named_source_is_refused(self):
        self.install()
        secret = "ghp_" + "aB7C9dE2" * 5
        self.stage("restart_recovery.py", secret)
        self.blocked(secret)

    def test_identity_email_in_content_is_not_globally_exempt(self):
        self.install()
        address = "person" + "@private.example"
        self.git("config", "user.email", address)
        self.stage("contact.txt", "email=" + address + "\n")
        self.blocked(address)

    def test_staged_secret_blocks_when_worktree_repaired(self):
        self.install()
        secret = "ghp_" + "aB7C9dE2" * 5
        target = self.stage("candidate.txt", secret)
        target.write_text("safe public bytes\n")
        self.blocked(secret)

    def test_safe_stage_passes_with_unstaged_secret(self):
        self.install()
        target = self.stage("candidate.txt", "safe public bytes\n")
        target.write_text("ghp_" + "aB7C9dE2" * 5)
        self.commit()
        self.assertEqual(self.git("show", "HEAD:candidate.txt").stdout, b"safe public bytes\n")

    def test_safe_rename_and_deletion_pass(self):
        self.baseline()
        self.install()
        self.git("mv", "safe.txt", "renamed.txt")
        self.commit()
        self.git("rm", "renamed.txt")
        self.commit()

    def test_rename_into_private_path_blocks(self):
        self.baseline()
        self.install()
        self.git("mv", "safe.txt", ".env")
        self.blocked(".env")

    def test_whitespace_newline_unicode_and_optionlike_names(self):
        self.install()
        for name in ("name with spaces.txt", "line\nbreak.txt", "caf\u00e9.txt", "--option.txt"):
            self.stage(name, "safe public bytes\n")
        self.commit()
        identifier = str(uuid.uuid4())
        name = "private\nfile-" + identifier + ".txt"
        self.stage(name, json.dumps({"session_id": identifier}))
        self.blocked(name, identifier)

    def test_private_literal_rules_are_local_and_redacted(self):
        literal = "Private Fixture Person"
        rules = self.base / "private-rules.json"
        rules.write_text(json.dumps({"forbidden_literals": [{"label": "NAME_001", "category": "personal_name", "value": literal}], "forbidden_path_globs": []}))
        rules.chmod(0o600)
        self.git("config", "privacyGate.rules", str(rules))
        self.install()
        self.stage("profile.txt", literal)
        self.blocked(literal, str(rules))

    def test_unreadable_rules_fail_closed_without_echoing_path(self):
        private_path = str(self.base / "private-sensitive-name.json")
        self.git("config", "privacyGate.rules", private_path)
        self.stage("safe.txt", "public example\n")
        result = self.gate("check", "--details")
        self.assertEqual(result.returncode, 2, "missing rules must fail closed")
        self.no_leak(result, private_path, "private-sensitive-name.json")

    def test_malformed_rules_fail_closed_without_echoing_contents(self):
        rules = self.base / "private-rules.json"
        secret = "ghp_" + "aB7C9dE2" * 5
        rules.write_text("not-json:" + secret)
        rules.chmod(0o600)
        self.git("config", "privacyGate.rules", str(rules))
        self.stage("safe.txt", "public example\n")
        result = self.gate("check", "--details")
        self.assertEqual(result.returncode, 2, "malformed rules must fail closed")
        self.no_leak(result, secret, str(rules))

    def test_unresolved_index_conflict_fails_closed(self):
        self.stage("safe.txt", "public example\n")
        oid = self.git("rev-parse", ":safe.txt").stdout.strip()
        self.git("update-index", "--force-remove", "safe.txt")
        records = b"".join(b"100644 " + oid + b" " + str(stage).encode() + b"\tsafe.txt\n" for stage in (1, 2, 3))
        self.git("update-index", "--index-info", input=records)
        result = self.gate("check", "--details")
        self.assertEqual(result.returncode, 2, "unresolved index must fail closed")
        self.no_leak(result, "safe.txt")

    def test_missing_staged_object_fails_closed(self):
        name = "sensitive-filename.txt"
        fake_oid = "a" * 40
        self.git("update-index", "--add", "--cacheinfo", "100644," + fake_oid + "," + name)
        result = self.gate("check", "--details")
        self.assertEqual(result.returncode, 2, "unreadable blob must fail closed")
        self.no_leak(result, name)

    def test_existing_hook_runs_and_is_restored_on_uninstall(self):
        hooks = Path(self.git("rev-parse", "--git-path", "hooks").stdout.decode().strip())
        if not hooks.is_absolute():
            hooks = self.repo / hooks
        hooks.mkdir(exist_ok=True)
        hook = hooks / "pre-commit"
        original = b"#!/bin/sh\nprintf ran >> hook-ran\n"
        hook.write_bytes(original)
        hook.chmod(0o755)
        self.install()
        self.install()
        self.stage("safe.txt", "public example\n")
        self.commit()
        self.assertEqual((self.repo / "hook-ran").read_text(), "ran")
        self.assertEqual(self.gate("uninstall").returncode, 0)
        self.assertEqual(hook.read_bytes(), original)
        self.assertEqual(self.git("config", "--get", "core.hooksPath", expected=None).returncode, 1)

    def test_existing_rejecting_hook_remains_enforced(self):
        hooks = self.repo / ".git" / "hooks"
        hook = hooks / "pre-commit"
        hook.write_text("#!/bin/sh\nexit 1\n")
        hook.chmod(0o755)
        self.install()
        self.stage("safe.txt", "public example\n")
        self.blocked()

    def test_configured_hookspath_is_preserved_and_enforced(self):
        hooks = self.base / "custom-hooks"
        hooks.mkdir()
        self.git("config", "core.hooksPath", str(hooks))
        self.install()
        self.assertTrue((hooks / "pre-commit").is_file())
        self.assertEqual(self.git("config", "--get", "core.hooksPath").stdout.decode().strip(), str(hooks))
        self.stage("safe.txt", "public example\n")
        self.commit()
        self.stage("bad.txt", "ghp_" + "aB7C9dE2" * 5)
        self.blocked()

    def test_linked_worktree_install_and_actual_commit(self):
        self.baseline()
        linked = self.base / "linked"
        self.git("worktree", "add", "-qb", "fixture-branch", str(linked))
        self.repo = linked
        self.install()
        self.stage("safe.txt", "safe linked change\n")
        self.commit()
        self.stage("bad.txt", "ghp_" + "aB7C9dE2" * 5)
        self.blocked()

    def pre_push(self, records):
        return self.invoke([sys.executable, str(self.installed_bundle() / "executable_privacy-gate"), "pre-push", "--hook-args", "origin", "https://example.invalid/repo.git"], input=records)

    def push_record(self, oid, remote_oid=b"0" * 40):
        return b"refs/heads/fixture " + oid + b" refs/heads/fixture " + remote_oid + b"\n"

    def test_installed_pre_push_protocol_accepts_safe_outgoing_commit(self):
        self.baseline()
        self.install()
        oid = self.git("rev-parse", "HEAD").stdout.strip()
        result = self.pre_push(self.push_record(oid))
        self.assertEqual(result.returncode, 0, "safe outgoing commit must pass the installed pre-push protocol")

    def test_pre_push_checks_outgoing_commit_even_when_index_is_safe(self):
        secret = "ghp_" + "aB7C9dE2" * 5
        self.stage("candidate.txt", secret)
        self.commit()
        oid = self.git("rev-parse", "HEAD").stdout.strip()
        self.install()
        self.stage("candidate.txt", "safe current index\n")
        self.assertEqual(self.gate("check").returncode, 0, "fixture index must be safe")
        result = self.pre_push(self.push_record(oid))
        self.assertEqual(result.returncode, 1, "unsafe outgoing commit must be refused despite a safe index")
        self.no_leak(result, secret)

    def test_pre_push_checks_non_tip_outgoing_commit(self):
        secret = "ghp_" + "aB7C9dE2" * 5
        self.stage("candidate.txt", secret)
        self.commit()
        self.stage("candidate.txt", "safe latest commit\n")
        self.commit()
        self.install()
        self.assertEqual(self.gate("check").returncode, 0, "fixture index must be safe")
        oid = self.git("rev-parse", "HEAD").stdout.strip()
        result = self.pre_push(self.push_record(oid))
        self.assertEqual(result.returncode, 1, "a repaired tip must not hide an unsafe outgoing ancestor")
        self.no_leak(result, secret)

    def test_new_branch_pre_push_skips_history_already_on_remote(self):
        secret = "ghp_" + "aB7C9dE2" * 5
        self.stage("candidate.txt", secret)
        self.commit()
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.stage("candidate.txt", "safe new branch commit\n")
        self.commit()
        self.install()
        oid = self.git("rev-parse", "HEAD").stdout.strip()
        result = self.pre_push(self.push_record(oid))
        self.assertEqual(result.returncode, 0, "a new branch must only scan commits not already on the remote")
        self.no_leak(result, secret)

    def test_pre_push_checks_actual_commit_message_and_identity(self):
        self.baseline()
        secret = "ghp_" + "aB7C9dE2" * 5
        for location in ("message", "identity"):
            with self.subTest(location=location):
                remote_oid = self.git("rev-parse", "HEAD").stdout.strip()
                self.stage("safe.txt", "safe update for " + location + "\n")
                if location == "identity":
                    self.git("config", "user.name", secret)
                self.git("commit", "-qm", secret if location == "message" else "fixture update")
                self.git("config", "user.name", "Example Maintainer")
                self.install()
                self.assertEqual(self.gate("check").returncode, 0, "fixture index and current identity must be safe")
                oid = self.git("rev-parse", "HEAD").stdout.strip()
                result = self.pre_push(self.push_record(oid, remote_oid))
                self.assertEqual(result.returncode, 1, "unsafe stored commit metadata must be refused")
                self.no_leak(result, secret)
                self.assertEqual(self.gate("uninstall").returncode, 0)

    def test_preserved_pre_push_receives_protocol_and_failure_propagates(self):
        self.baseline()
        safe_oid = self.git("rev-parse", "HEAD").stdout.strip()
        secret = "ghp_" + "aB7C9dE2" * 5
        self.stage("candidate.txt", secret)
        self.commit()
        unsafe_oid = self.git("rev-parse", "HEAD").stdout.strip()
        self.stage("candidate.txt", "safe current index\n")
        self.install()
        hooks = self.repo / ".git" / "hooks"
        previous = hooks / "pre-push.privacy-gate-previous"
        previous.write_text("#!/bin/sh\nprintf '%s\\n' \"$@\" > previous-push-args\ncat > previous-push-input\nexit 17\n")
        previous.chmod(0o755)
        hook = hooks / "pre-push"
        hook.write_text('''#!/bin/sh
hookdir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd) || exit 2
exec python3 "$hookdir/privacy-gate.d/executable_privacy-gate" pre-push --hook-args "$@"
''')
        hook.chmod(0o755)
        records = self.push_record(safe_oid)
        remote = "https://example.invalid/repo.git"
        result = self.invoke([str(hook), "origin", remote], input=records)
        self.assertEqual((self.repo / "previous-push-args").read_bytes(), b"origin\n" + remote.encode() + b"\n")
        self.assertEqual((self.repo / "previous-push-input").read_bytes(), records)
        self.assertEqual(result.returncode, 17, "the preserved pre-push hook must retain its veto")
        (self.repo / "previous-push-input").unlink()
        result = self.invoke([str(hook), "origin", remote], input=self.push_record(unsafe_oid))
        self.assertEqual(result.returncode, 1, "installed pre-push must scan before invoking the preserved hook")
        self.assertFalse((self.repo / "previous-push-input").exists(), "unsafe outgoing history must not reach the preserved hook")
        self.no_leak(result, secret)

    def test_pre_push_malformed_ref_records_fail_closed(self):
        self.baseline()
        self.install()
        for record in (b"refs/heads/private-fixture missing-fields\n", self.push_record(b"HEAD")):
            result = self.pre_push(record)
            self.assertEqual(result.returncode, 2, "malformed push input must fail closed")
            self.assertIn(b"Privacy gate ERROR:", result.stdout + result.stderr, "malformed input must reach the fail-closed protocol handler")
            self.no_leak(result, "private-fixture")

    def test_status_plain_and_reactivation(self):
        self.install()
        status = self.gate("status", "--plain")
        self.assertEqual(status.returncode, 0)
        self.assertTrue((status.stdout + status.stderr).isascii(), "--plain output must be ASCII")
        self.assertEqual(self.gate("uninstall").returncode, 0)
        self.install()
        self.stage("bad.txt", "ghp_" + "aB7C9dE2" * 5)
        self.blocked()

    def test_binary_raw_token_is_refused(self):
        self.install()
        secret = "ghp_" + "aB7C9dE2" * 5
        (self.repo / "payload.bin").write_bytes(b"\x00binary\xff" + secret.encode() + b"\x00")
        self.git("add", "--", "payload.bin")
        self.blocked(secret)

    def lfs_pointer(self, content, *, store=True):
        oid = hashlib.sha256(content).hexdigest()
        if store:
            environment = self.git("lfs", "env").stdout.splitlines()
            media = [line.split(b"=", 1)[1] for line in environment if line.startswith(b"LocalMediaDir=")]
            self.assertEqual(len(media), 1, "LFS media storage was not discoverable")
            payload = Path(os.fsdecode(media[0])) / oid[:2] / oid[2:4] / oid
            payload.parent.mkdir(parents=True, exist_ok=True)
            payload.write_bytes(content)
        pointer = "version https://git-lfs.github.com/spec/v1\noid sha256:" + oid + "\nsize " + str(len(content)) + "\n"
        self.stage("asset.txt", pointer)

    def test_lfs_local_safe_payload_commits(self):
        self.install()
        self.lfs_pointer(b"safe public LFS payload: /home/private-fixture/project\n")
        self.commit()

    def test_lfs_local_token_payload_is_refused(self):
        self.install()
        secret = "ghp_" + "aB7C9dE2" * 5
        self.lfs_pointer(secret.encode())
        self.blocked(secret)

    def test_missing_lfs_payload_fails_closed(self):
        self.lfs_pointer(b"missing local LFS payload\n", store=False)
        result = self.gate("check", "--details")
        self.assertEqual(result.returncode, 2, "missing LFS bytes must fail closed without download")
        self.no_leak(result, "asset.txt", str(self.repo))

    def test_identity_approval_is_optional_and_metadata_only(self):
        name = "Example Public Maintainer"
        address = "public" + "@private.example"
        rules = self.base / "identity-rules.json"
        rules.write_text(json.dumps({"forbidden_literals": [], "forbidden_path_globs": [], "approved_public_identities": [{"name": name, "email": address}]}))
        rules.chmod(0o600)
        self.git("config", "privacyGate.rules", str(rules))
        self.git("config", "user.name", name)
        self.git("config", "user.email", address)
        self.install()
        self.stage("safe.txt", "public example\n")
        self.commit()
        self.stage("contact.txt", "email=" + address)
        self.blocked(address)
        self.git("rm", "--cached", "--", "contact.txt")
        self.stage("safe.txt", "updated public example\n")
        self.git("config", "user.name", "Different Public Maintainer")
        self.commit()

    def test_installed_missing_scanner_fails_closed_without_traceback(self):
        self.install()
        hookdir = Path(os.fsdecode(self.git("rev-parse", "--path-format=absolute", "--git-path", "hooks").stdout.strip()))
        (hookdir / "privacy-gate.d" / "executable_audit-public-history").unlink()
        self.stage("safe.txt", "public example\n")
        result = self.git("commit", "-qm", "fixture update", expected=1)
        self.no_leak(result, "Traceback", str(self.repo), "FileNotFoundError")
        self.assertEqual(self.git("rev-parse", "--verify", "HEAD", expected=None).returncode, 128)

    def test_preserved_hook_cannot_add_unsafe_candidate_after_scan(self):
        secret = "ghp_" + "aB7C9dE2" * 5
        self.write("hook-payload.txt", secret)
        hook = self.repo / ".git" / "hooks" / "pre-commit"
        hook.write_text("#!/bin/sh\ngit add -- hook-payload.txt\n")
        hook.chmod(0o755)
        self.install()
        self.stage("safe.txt", "public example\n")
        result = self.commit(expected=1)
        self.no_leak(result, secret)
        self.assertEqual(self.git("rev-parse", "--verify", "HEAD", expected=None).returncode, 128)

    def test_inherited_git_index_file_is_the_candidate(self):
        self.baseline()
        self.install()
        default_index = self.repo / ".git" / "index"
        original = default_index.read_bytes()
        alternate = self.base / "alternate-index"
        shutil.copyfile(default_index, alternate)
        self.env["GIT_INDEX_FILE"] = str(alternate)
        secret = "ghp_" + "aB7C9dE2" * 5
        self.stage("candidate.txt", secret)
        self.blocked(secret)
        self.assertEqual(default_index.read_bytes(), original)
        self.stage("candidate.txt", "safe alternate bytes\n")
        self.commit()

    def test_example_substring_does_not_exempt_real_credential(self):
        self.install()
        secret = "prefix" + "example" + "8eAf4bCD" * 5
        self.stage("settings.json", json.dumps({"api_" + "key": secret}))
        self.blocked(secret)

    def test_submodule_candidate_mode_fails_closed(self):
        self.baseline()
        oid = self.git("rev-parse", "HEAD").stdout.decode().strip()
        name = "private-module-name"
        self.git("update-index", "--add", "--cacheinfo", "160000," + oid + "," + name)
        result = self.gate("check", "--details")
        self.assertEqual(result.returncode, 2, "unreviewed submodule content must fail closed")
        self.no_leak(result, name)

    def test_replace_ref_cannot_hide_unsafe_index_or_tree_blob(self):
        self.baseline()
        self.install()
        secret = "ghp_" + "aB7C9dE2" * 5
        self.stage("candidate.txt", secret)
        unsafe_oid = self.git("rev-parse", ":candidate.txt").stdout.decode().strip()
        safe_oid = self.git("hash-object", "-w", "--stdin", input=b"safe replacement bytes\n").stdout.decode().strip()
        tree = self.git("write-tree").stdout.decode().strip()
        self.git("replace", unsafe_oid, safe_oid)
        for arguments in (("check",), ("check", "--tree", tree)):
            result = self.gate(*arguments)
            self.assertEqual(result.returncode, 1, "replace refs must not hide original candidate bytes")
            self.no_leak(result, secret)
        self.blocked(secret)

    def test_crlf_lfs_pointer_is_refused(self):
        self.install()
        self.stage("asset.txt", "version https://git-lfs.github.com/spec/v1\r\noid sha256:" + "a" * 64 + "\r\nsize 10\r\n")
        result = self.gate("check", "--details")
        self.assertEqual(result.returncode, 2, "noncanonical LFS pointer must fail closed")
        self.no_leak(result, "asset.txt")

    def test_git_metadata_name_and_email_need_no_approval(self):
        self.install()
        self.git("config", "user.name", "/home/private-fixture/Public Maintainer")
        self.git("config", "user.email", "private-fixture@private-host")
        self.stage("safe.txt", "public example\n")
        self.commit()

    def test_commit_author_option_accepts_effective_metadata(self):
        self.baseline()
        self.install()
        self.stage("safe.txt", "safe public update\n")
        address = "private-author" + "@private.example"
        self.git("commit", "-qm", "fixture update", "--author", "Private Fixture <" + address + ">")
        self.assertEqual(self.git("log", "-1", "--format=%ae").stdout.strip(), address.encode())

    def test_commit_author_environment_accepts_effective_metadata(self):
        self.baseline()
        self.install()
        self.stage("safe.txt", "safe public update\n")
        address = "private-author" + "@private.example"
        self.env["GIT_AUTHOR_EMAIL"] = address
        self.commit()
        self.assertEqual(self.git("log", "-1", "--format=%ae").stdout.strip(), address.encode())

    def test_token_in_git_identity_is_refused(self):
        self.install()
        secret = "ghp_" + "aB7C9dE2" * 5
        self.git("config", "user.name", secret)
        self.stage("safe.txt", "public example\n")
        self.blocked(secret)
        self.git("config", "user.name", "Example Maintainer")
        self.env["GIT_AUTHOR_EMAIL"] = secret + "@example.invalid"
        self.blocked(secret)

    def test_private_home_path_rule_overrides_blob_and_lfs_allowance(self):
        literal = "/home/private-fixture/project"
        rules = self.base / "private-rules.json"
        rules.write_text(json.dumps({"forbidden_literals": [{"label": "PRIVATE_HOME", "category": "home_path", "value": literal}], "forbidden_path_globs": []}))
        rules.chmod(0o600)
        self.git("config", "privacyGate.rules", str(rules))
        self.install()
        self.stage("asset.txt", literal)
        self.blocked(literal)
        self.lfs_pointer(literal.encode())
        self.blocked(literal)

    def test_reviewed_legacy_blob_passes_and_modified_token_is_refused(self):
        name = "dot_agents/skills/last30days/scripts/lib/bluesky.py"
        target = self.repo / name
        target.parent.mkdir(parents=True)
        target.write_bytes((ROOT / name).read_bytes())
        self.git("add", "--", name)
        self.assertEqual(self.gate("check").returncode, 0, "exact reviewed public source must pass")
        self.install()
        self.commit()
        secret = "ghp_" + "aB7C9dE2" * 5
        target.write_bytes(target.read_bytes() + b"\n" + secret.encode() + b"\n")
        self.git("add", "--", name)
        self.blocked(secret, name)

    def installed_bundle(self):
        hooks = Path(os.fsdecode(self.git("rev-parse", "--path-format=absolute", "--git-path", "hooks").stdout.strip()))
        return hooks / "privacy-gate.d"

    def reviewed_recovery_fixture(self):
        manifest_path = ROOT / "scripts" / "privacy_gate_approvals.json"
        self.assertTrue(manifest_path.is_file(), "reviewed manifest is absent")
        manifest = json.loads(manifest_path.read_bytes())
        entry = next((item for item in manifest["entries"] if "sensitive_path" in item["categories"]), None)
        self.assertTrue(entry is not None, "reviewed public recovery document approval is absent")
        listing = subprocess.run(["git", "--no-replace-objects", "ls-files", "--stage", "-z"], cwd=ROOT, capture_output=True)
        self.assertEqual(listing.returncode, 0, "source fixture inventory failed")
        selected = None
        for record in listing.stdout.split(b"\0"):
            if not record:
                continue
            metadata, raw_name = record.split(b"\t", 1)
            if hashlib.sha256(raw_name).hexdigest()[:12] == entry["path_ref"]:
                selected = raw_name, metadata.split()[1]
                break
        self.assertTrue(selected is not None, "reviewed fixture source is unavailable")
        raw_name, oid = selected
        blob = subprocess.run(["git", "--no-replace-objects", "cat-file", "blob", oid.decode("ascii")], cwd=ROOT, capture_output=True)
        self.assertEqual(blob.returncode, 0, "source fixture read failed")
        self.assertTrue(hashlib.sha256(blob.stdout).hexdigest() == entry["content_sha256"], "reviewed fixture content changed")
        return os.fsdecode(raw_name), blob.stdout

    def test_reviewed_recovery_document_edits_allow_public_content_only(self):
        name, content = self.reviewed_recovery_fixture()
        target = self.repo / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
        self.git("add", "--", name)
        self.assertEqual(self.gate("check").returncode, 0, "exact reviewed recovery document must pass")
        self.install()
        self.commit()
        target.write_bytes(content + b"\nAdditional harmless public documentation.\n")
        self.git("add", "--", name)
        self.commit()
        secret = "ghp_" + "aB7C9dE2" * 5
        target.write_bytes(target.read_bytes() + secret.encode())
        self.git("add", "--", name)
        self.blocked(secret, name)

    def test_public_blob_approval_cannot_override_private_literal_rule(self):
        name = "dot_agents/skills/last30days/scripts/lib/bluesky.py"
        target = self.repo / name
        target.parent.mkdir(parents=True)
        target.write_bytes((ROOT / name).read_bytes())
        self.git("add", "--", name)
        rules = self.base / "private-rules.json"
        literal = "json_" + "data"
        rules.write_text(json.dumps({"forbidden_literals": [{"label": "LOCAL_001", "category": "credential", "value": literal}], "forbidden_path_globs": []}))
        rules.chmod(0o600)
        self.git("config", "privacyGate.rules", str(rules))
        result = self.gate("check", "--details")
        self.assertEqual(result.returncode, 1, "public approval must not override private literal policy")
        self.no_leak(result, literal, name)
        self.install()
        self.blocked(literal, name)

    def test_public_path_approval_cannot_override_private_path_rule(self):
        name, content = self.reviewed_recovery_fixture()
        target = self.repo / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
        self.git("add", "--", name)
        rules = self.base / "private-rules.json"
        rules.write_text(json.dumps({"forbidden_literals": [], "forbidden_path_globs": [name]}))
        rules.chmod(0o600)
        self.git("config", "privacyGate.rules", str(rules))
        result = self.gate("check", "--details")
        self.assertEqual(result.returncode, 1, "public approval must not override private path policy")
        self.no_leak(result, name)
        self.install()
        self.blocked(name)

    def test_public_identity_approval_cannot_override_private_literal_rule(self):
        name = "Example Public Maintainer"
        address = "approved-public" + "@private.example"
        rules = self.base / "private-rules.json"
        rules.write_text(json.dumps({"forbidden_literals": [{"label": "LOCAL_IDENTITY", "category": "email", "value": address}], "forbidden_path_globs": [], "approved_public_identities": [{"name": name, "email": address}]}))
        rules.chmod(0o600)
        self.git("config", "privacyGate.rules", str(rules))
        self.git("config", "user.name", name)
        self.git("config", "user.email", address)
        self.stage("safe.txt", "public example\n")
        result = self.gate("check", "--details")
        self.assertEqual(result.returncode, 1, "public identity approval must not override private literal policy")
        self.no_leak(result, address)
        self.install()
        self.blocked(address)

    def test_installer_copies_reviewed_manifest_and_missing_snapshot_fails_closed(self):
        self.install()
        bundle = self.installed_bundle()
        manifest = bundle / "privacy_gate_approvals.json"
        self.assertTrue(manifest.is_file(), "installed scanner must include reviewed manifest")
        self.assertTrue(manifest.read_bytes() == (ROOT / "scripts" / "privacy_gate_approvals.json").read_bytes(), "installed reviewed policy differs")
        manifest.unlink()
        self.stage("safe.txt", "public example\n")
        result = self.invoke([sys.executable, str(bundle / "executable_privacy-gate"), "--repo", str(self.repo), "check", "--details"])
        self.assertEqual(result.returncode, 2, "missing reviewed manifest must fail closed")
        self.no_leak(result, str(self.repo), "Traceback", "privacy_gate_approvals.json")
        refused = self.commit(expected=1)
        self.no_leak(refused, str(self.repo), "Traceback")

    def installed_check(self):
        return self.invoke([sys.executable, str(self.installed_bundle() / "executable_privacy-gate"), "--repo", str(self.repo), "check"])

    def approve_installed_blob(self, name, categories):
        manifest = self.installed_bundle() / "privacy_gate_approvals.json"
        payload = json.loads(manifest.read_bytes())
        payload["entries"].append({
            "path_ref": hashlib.sha256(os.fsencode(name)).hexdigest()[:12],
            "content_sha256": hashlib.sha256((self.repo / name).read_bytes()).hexdigest(),
            "categories": categories,
            "reason": "Reviewed synthetic public portfolio fixture.",
        })
        manifest.write_text(json.dumps(payload))

    def test_reviewed_portfolio_contact_and_ip_require_exact_blob(self):
        address = "portfolio" + "@public-fixture.test"
        public_ip = "203." + "1.2.3"
        name = "profile.txt"
        target = self.stage(name, "Contact: " + address + "\nHost: " + public_ip + "\n")
        self.install()
        self.approve_installed_blob(name, ["email", "ip_address"])
        self.assertEqual(self.installed_check().returncode, 0, "exact reviewed public contact/IP content must pass")
        self.commit()
        target.write_text(target.read_text() + "Updated public profile.\n")
        self.git("add", "--", name)
        self.assertEqual(self.installed_check().returncode, 1, "changed public bytes must require a fresh review")
        self.blocked(address, public_ip)

    def test_reviewed_portfolio_contact_cannot_override_private_literal(self):
        address = "portfolio" + "@public-fixture.test"
        name = "profile.txt"
        self.stage(name, "Contact: " + address + "\n")
        self.install()
        self.approve_installed_blob(name, ["email"])
        rules = self.base / "private-rules.json"
        rules.write_text(json.dumps({"forbidden_literals": [{"label": "LOCAL_CONTACT", "category": "email", "value": address}], "forbidden_path_globs": []}))
        rules.chmod(0o600)
        self.git("config", "privacyGate.rules", str(rules))
        self.assertEqual(self.installed_check().returncode, 1, "explicit private literal must override reviewed contact approval")
        self.blocked(address, name)

    def test_reviewed_portfolio_categories_do_not_approve_secrets(self):
        address = "portfolio" + "@public-fixture.test"
        public_ip = "203." + "1.2.3"
        name = "profile.txt"
        self.install()
        for secret in ("ghp_" + "aB7C9dE2" * 5, "api_key=" + "sensitive-" + "aB7C9dE2" * 5, "-----BEGIN " + "PRIVATE KEY-----"):
            with self.subTest(kind=secret.split("_")[0][:3]):
                self.stage(name, "Contact: " + address + "\nHost: " + public_ip + "\n" + secret + "\n")
                self.approve_installed_blob(name, ["email", "ip_address"])
                self.assertEqual(self.installed_check().returncode, 1, "public categories must not approve secrets")
                self.blocked(address, public_ip, secret)

    def test_reviewed_portfolio_contact_does_not_approve_private_path(self):
        address = "portfolio" + "@public-fixture.test"
        name = ".env"
        self.stage(name, "Contact: " + address + "\n")
        self.install()
        self.approve_installed_blob(name, ["email"])
        self.assertEqual(self.installed_check().returncode, 1, "public contact approval must not approve private paths")
        self.blocked(address, name)

    def test_malformed_installed_approval_snapshot_fails_closed(self):
        self.install()
        bundle = self.installed_bundle()
        manifest = bundle / "privacy_gate_approvals.json"
        self.assertTrue(manifest.is_file(), "installed scanner must include reviewed manifest")
        secret = "ghp_" + "aB7C9dE2" * 5
        self.stage("safe.txt", "public example\n")
        for content in ("invalid-json:" + secret, json.dumps({"schema_version": 1, "entries": [{"path_ref": secret, "content_sha256": "a" * 64, "categories": ["credential"], "reason": "invalid path reference"}]}), json.dumps({"schema_version": 1, "entries": [{"path_ref": "a" * 12, "content_sha256": "b" * 64, "categories": ["private_key"], "reason": "unapproved category"}]})):
            manifest.write_text(content)
            result = self.invoke([sys.executable, str(bundle / "executable_privacy-gate"), "--repo", str(self.repo), "check", "--details"])
            self.assertEqual(result.returncode, 2, "malformed reviewed manifest must fail closed")
            self.no_leak(result, secret, str(self.repo), "Traceback", "privacy_gate_approvals.json")



    def source_rules(self, source):
        rules = self.base / "private-rules.json"
        rules.write_text(json.dumps({"forbidden_literals": [], "forbidden_path_globs": [], "forbidden_literal_sources": [source]}))
        rules.chmod(0o600)
        self.git("config", "privacyGate.rules", str(rules))
        return rules

    def test_source_keys_block_private_ids_without_echoing(self):
        identifier = "918273645546372819"
        users = self.base / "private-state" / "users.json"
        users.parent.mkdir(mode=0o700)
        users.write_text(json.dumps({"users": {identifier: {"name": "Synthetic"}}}), encoding="utf-8")
        users.chmod(0o600)
        rules = self.source_rules({"label_prefix": "USER", "category": "private_user_info", "kind": "keys", "path": str(users), "pointer": "/users"})
        self.stage("profile.txt", "owner " + identifier + "\n")
        result = self.gate("check", "--details")
        self.assertEqual(result.returncode, 1, "private source keys must block")
        self.assertIn(b"Category: private_user_info", result.stdout, "--details must name the source category")
        self.no_leak(result, identifier, str(users), "users.json", str(rules))
        self.install()
        self.blocked(identifier, str(users), "users.json", "private-state")

    def test_source_fields_match_case_and_whitespace_and_respect_min_length(self):
        fact = "Synthetic fact for whitespace regression"
        thread = "Another long memory thread value"
        memory = self.base / "memory"
        memory.mkdir(mode=0o700)
        users = memory / "users"
        users.mkdir(mode=0o700)
        records = users / "user.json"
        records.write_text(json.dumps({"facts": [{"text": "tiny fact"}, {"text": fact}], "open_loops": [thread]}), encoding="utf-8")
        records.chmod(0o600)
        self.source_rules({"label_prefix": "MEMORY", "category": "private_user_info", "kind": "fields", "path": str(memory), "fields": ["text", "open_loops"], "min_length": 12})
        self.stage("short.txt", "tiny fact\n")
        self.assertEqual(self.gate("check").returncode, 0, "values under min_length must be ignored")
        self.stage("profile.txt", "SYNTHETIC   fact for\nwhitespace regression\n")
        result = self.gate("check", "--details")
        self.assertEqual(result.returncode, 1, "source fields must match case-insensitively after whitespace collapse")
        self.assertIn(b"Category: private_user_info", result.stdout)
        self.no_leak(result, fact, "SYNTHETIC", str(memory), "user.json")
        self.stage("profile.txt", "safe public text with " + thread + "\n")
        result = self.gate("check", "--details")
        self.assertEqual(result.returncode, 1, "source field arrays of strings must be scanned")
        self.no_leak(result, thread, str(memory), "user.json")
        self.install()
        self.blocked(thread, str(memory), "user.json")

    def test_source_keys_block_commit_message_on_pre_push(self):
        self.baseline()
        identifier = "918273645546372819"
        users = self.base / "private-state" / "users.json"
        users.parent.mkdir(mode=0o700)
        users.write_text(json.dumps({"users": {identifier: {"name": "Synthetic"}}}), encoding="utf-8")
        users.chmod(0o600)
        self.source_rules({"label_prefix": "USER", "category": "private_user_info", "kind": "keys", "path": str(users), "pointer": "/users"})
        remote_oid = self.git("rev-parse", "HEAD").stdout.strip()
        self.stage("safe.txt", "safe updated public text\n")
        self.git("commit", "-qm", "contact " + identifier)
        self.install()
        oid = self.git("rev-parse", "HEAD").stdout.strip()
        result = self.pre_push(self.push_record(oid, remote_oid))
        self.assertEqual(result.returncode, 1, "private source keys must block commit messages on push")
        self.no_leak(result, identifier, str(users), "users.json", str(self.base / "private-rules.json"))

    def test_literal_source_failures_exit_two_without_echoing(self):
        self.baseline()
        secret_value = "SyntheticValueShouldNotLeak"
        valid = self.base / "valid-source.json"
        valid.write_text(json.dumps({"users": {secret_value: {}}}), encoding="utf-8")
        valid.chmod(0o600)
        cases = []
        cases.append(("missing", {"label_prefix": "X", "category": "private_user_info", "kind": "keys", "path": str(self.base / "missing-source.json"), "pointer": "/users"}, None))
        loose = self.base / "loose-source.json"
        loose.write_text(json.dumps({"users": {secret_value: {}}}), encoding="utf-8")
        loose.chmod(0o640)
        cases.append(("mode", {"label_prefix": "X", "category": "private_user_info", "kind": "keys", "path": str(loose), "pointer": "/users"}, None))
        malformed = self.base / "malformed-source.json"
        malformed.write_text("not-json:" + secret_value, encoding="utf-8")
        malformed.chmod(0o600)
        cases.append(("malformed-json", {"label_prefix": "X", "category": "private_user_info", "kind": "keys", "path": str(malformed), "pointer": "/users"}, None))
        cases.append(("malformed-spec", {"label_prefix": "X", "category": "private_user_info", "kind": "keys", "path": str(valid), "pointer": 7}, None))
        inside = self.repo / "inside-source.json"
        inside.write_text(json.dumps({"users": {secret_value: {}}}), encoding="utf-8")
        inside.chmod(0o600)
        cases.append(("inside-repo", {"label_prefix": "X", "category": "private_user_info", "kind": "keys", "path": str(inside), "pointer": "/users"}, None))
        self.stage("safe.txt", "public example\n")
        for name, source, _ in cases:
            with self.subTest(case=name):
                rules = self.source_rules(source)
                result = self.gate("check", "--details")
                self.assertEqual(result.returncode, 2, "unsafe private source must fail closed")
                self.assertIn(b"Privacy gate ERROR:", result.stdout + result.stderr)
                self.no_leak(result, secret_value, str(valid), str(loose), str(malformed), str(inside), "inside-source", "private-rules", "Traceback")


if __name__ == "__main__":
    unittest.main()
