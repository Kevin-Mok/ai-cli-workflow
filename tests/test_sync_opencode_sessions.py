import json
import os
import shutil
import sqlite3
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "executable_sync-opencode-sessions"

FAKE_OPENCODE = """#!/usr/bin/env bash
set -eu
printf '%s\\n' "$*" >> "$FAKE_LOG"
if [ "$1 $2" = "session export" ]; then
  if [ "${FAKE_EXPORT_FAIL:-}" = "$3" ]; then
    echo "export blew up" >&2
    exit 1
  fi
  printf '{"info":{"id":"%s"},"messages":[]}\\n' "$3"
  exit 0
fi
echo "unexpected opencode call: $*" >&2
exit 9
"""

FAKE_SSH = """#!/usr/bin/env bash
set -eu
printf 'ssh %s\\n' "$*" >> "$FAKE_LOG"
if [ "${FAKE_SSH_FAIL:-0}" = 1 ]; then
  echo "ssh unreachable" >&2
  exit 255
fi
exit 0
"""

FAKE_SCP = """#!/usr/bin/env bash
set -eu
printf 'scp %s\\n' "$*" >> "$FAKE_LOG"
if [ "${FAKE_SCP_FAIL:-0}" = 1 ]; then
  echo "scp broke" >&2
  exit 1
fi
dest="${!#}"
for src in "${@:1:$#-1}"; do
  [ "$src" = "-q" ] && continue
  [ "${src#-}" != "$src" ] && continue
  :
done
exit 0
"""


class SyncOpencodeSessionsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.home = self.root / "home"
        self.home.mkdir()
        self.bin = self.root / "bin"
        self.bin.mkdir()
        for name, body in (("opencode", FAKE_OPENCODE), ("ssh", FAKE_SSH),
                           ("scp", FAKE_SCP)):
            path = self.bin / name
            path.write_text(body)
            path.chmod(0o755)
        self.log = self.root / "calls.log"
        self.log.write_text("")
        self.db = self.root / "opencode.db"
        self.state = self.home / ".local/state/opencode/lc-synced-ids"
        self.env = dict(os.environ)
        self.env.update({
            "HOME": str(self.home),
            "PATH": "%s:%s" % (self.bin, os.environ["PATH"]),
            "FAKE_LOG": str(self.log),
            "OPENCODE_DB": str(self.db),
            "XDG_STATE_HOME": str(self.home / ".local/state"),
        })

    def make_db(self, sessions):
        conn = sqlite3.connect(self.db)
        conn.execute("CREATE TABLE session_v2 (id TEXT PRIMARY KEY, "
                     "parent_id TEXT, time_updated INTEGER)")
        conn.executemany("INSERT INTO session_v2 VALUES (?, ?, ?)", sessions)
        conn.commit()
        conn.close()

    def run_script(self, *args, **env_overrides):
        env = dict(self.env)
        env.update(env_overrides)
        return subprocess.run(["bash", str(SCRIPT), *args],
                              capture_output=True, text=True, env=env)

    def test_exports_and_pushes_only_top_level_unsynced_sessions(self):
        self.make_db([("ses_new", None, 300), ("ses_old", None, 100),
                      ("ses_child", "ses_new", 400)])
        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stderr)
        calls = self.log.read_text()
        self.assertIn("session export ses_new", calls)
        self.assertIn("session export ses_old", calls)
        self.assertNotIn("ses_child", calls)
        self.assertIn("import-phone-sessions --quiet", calls)
        self.assertEqual(sorted(self.state.read_text().split()), ["ses_new", "ses_old"])

    def test_second_run_is_a_no_op(self):
        self.make_db([("ses_new", None, 300)])
        self.assertEqual(self.run_script().returncode, 0)
        self.log.write_text("")
        again = self.run_script()
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertIn("Nothing new to sync", again.stdout)
        self.assertEqual(self.log.read_text(), "")

    def test_partial_export_failure_advances_only_successful_ids(self):
        self.make_db([("ses_good", None, 200), ("ses_bad", None, 100)])
        result = self.run_script(FAKE_EXPORT_FAIL="ses_bad")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("export failed for ses_bad", result.stderr)
        self.assertEqual(self.state.read_text().split(), ["ses_good"])

    def test_unreachable_remote_leaves_the_ledger_untouched(self):
        self.make_db([("ses_new", None, 300)])
        result = self.run_script(FAKE_SSH_FAIL="1")
        self.assertEqual(result.returncode, 1)
        self.assertIn("cannot create inbox", result.stderr)
        self.assertEqual(self.state.read_text().strip(), "")

    def test_failed_scp_leaves_the_ledger_untouched(self):
        self.make_db([("ses_new", None, 300)])
        result = self.run_script(FAKE_SCP_FAIL="1")
        self.assertEqual(result.returncode, 1)
        self.assertIn("copy to", result.stderr)
        self.assertEqual(self.state.read_text().strip(), "")

    def test_dry_run_touches_nothing(self):
        self.make_db([("ses_new", None, 300)])
        result = self.run_script("--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("export ses_new", result.stdout)
        self.assertIn("scp ->", result.stdout)
        calls = self.log.read_text()
        self.assertNotIn("session export", calls)
        self.assertNotIn("scp", calls)
        self.assertEqual(self.state.read_text().strip(), "")

    def test_limit_keeps_only_the_newest_sessions(self):
        self.make_db([("ses_a", None, 500), ("ses_b", None, 400),
                      ("ses_c", None, 300)])
        result = self.run_script("--limit", "1", "--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("ses_a", result.stdout)
        self.assertNotIn("ses_b", result.stdout)

    def test_missing_database_is_a_clean_no_op(self):
        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("No OpenCode database", result.stdout)

    def test_unknown_option_is_rejected(self):
        result = self.run_script("--nope")
        self.assertEqual(result.returncode, 2)
        self.assertIn("unknown option", result.stderr)

    def test_help_mentions_the_alias_default_and_no_forced_port(self):
        result = self.run_script("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("--port", result.stdout)
        self.assertIn("pc-remote", result.stdout)

    def test_ssh_uses_the_configured_port(self):
        self.make_db([("ses_new", None, 300)])
        result = self.run_script("--port", "2200")
        self.assertEqual(result.returncode, 0, result.stderr)
        calls = self.log.read_text()
        self.assertIn("ssh -p 2200 pc-remote", calls)
        self.assertIn("scp -q -P 2200", calls)

    def test_ssh_config_port_is_used_when_no_port_is_given(self):
        self.make_db([("ses_new", None, 300)])
        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stderr)
        calls = self.log.read_text()
        self.assertIn("ssh pc-remote", calls)
        self.assertNotIn("ssh -p", calls)
        self.assertNotIn("-P ", calls)


if __name__ == "__main__":
    unittest.main()
