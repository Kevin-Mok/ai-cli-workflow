import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "dot_local" / "bin" / "executable_import-phone-sessions"

FAKE_OPENCODE = """#!/usr/bin/env bash
set -eu
printf '%s\\n' "$*" >> "$FAKE_LOG"
if [ "$1 $2" = "session list" ]; then
  printf '['
  sep=''
  while IFS= read -r id; do
    [ -n "$id" ] || continue
    printf '%s{"id":"%s"}' "$sep" "$id"
    sep=','
  done < "$FAKE_SESSIONS"
  printf ']\\n'
  exit 0
fi
if [ "$1 $2" = "session import" ]; then
  if [ "${FAKE_FAIL:-0}" = 1 ]; then
    echo "import blew up" >&2
    exit 1
  fi
  if [ -n "${FAKE_ALREADY:-}" ]; then
    echo "Session already exists"
    exit 0
  fi
  if [ -n "${FAKE_SILENT:-}" ]; then
    exit 0
  fi
  id=$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["info"]["id"])' "${!#}")
  printf '%s\\n' "$id" >> "$FAKE_SESSIONS"
  exit 0
fi
echo "unexpected opencode call: $*" >&2
exit 9
"""


class ImportPhoneSessionsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.home = self.root / "home"
        self.home.mkdir()
        self.inbox = self.home / ".local/share/opencode/phone-inbox"
        self.inbox.mkdir(parents=True)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        fake = self.bin / "opencode"
        fake.write_text(FAKE_OPENCODE)
        fake.chmod(0o755)
        self.log = self.root / "calls.log"
        self.log.write_text("")
        self.sessions = self.root / "sessions"
        self.sessions.write_text("")
        self.env = dict(os.environ)
        self.env.update({
            "HOME": str(self.home),
            "PATH": "%s:%s" % (self.bin, os.environ["PATH"]),
            "FAKE_LOG": str(self.log),
            "FAKE_SESSIONS": str(self.sessions),
            "OPENCODE_SYNC_INBOX_DIR": str(self.inbox),
        })

    def write_session(self, name, directory, session_id="ses_phone1"):
        payload = {"info": {"id": session_id,
                            "location": {"directory": directory}},
                   "messages": []}
        path = self.inbox / ("%s.json" % name)
        path.write_text(json.dumps(payload))
        return path

    def run_script(self, *args, **env_overrides):
        env = dict(self.env)
        env.update(env_overrides)
        return subprocess.run(["bash", str(SCRIPT), *args],
                              capture_output=True, text=True, env=env)

    def test_termux_directory_maps_to_home_and_file_is_filed(self):
        target = self.home / "linux-config"
        target.mkdir()
        source = self.write_session("s1", str(target).replace(
            str(self.home), "/data/data/com.termux/files/home"))
        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--directory %s" % target, self.log.read_text())
        self.assertIn(str(source), self.log.read_text())
        self.assertFalse(source.exists())
        self.assertTrue((self.inbox / "imported" / "s1.json").exists())

    def test_missing_directory_falls_back_to_home(self):
        source = self.write_session("s2", "/data/data/com.termux/files/home/gone")
        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--directory %s" % self.home, self.log.read_text())
        self.assertTrue((self.inbox / "imported" / "s2.json").exists())
        self.assertIn("missing directory", result.stderr)
        self.assertTrue(source.exists() is False)

    def test_failed_import_moves_the_file_aside_and_fails_the_run(self):
        target = self.home / "proj"
        target.mkdir()
        self.write_session("s3", str(target))
        result = self.run_script(FAKE_FAIL="1")
        self.assertEqual(result.returncode, 1)
        self.assertTrue((self.inbox / "failed" / "s3.json").exists())
        self.assertIn("import failed", result.stderr)

    def test_silent_zero_exit_without_the_session_is_a_failure(self):
        target = self.home / "proj"
        target.mkdir()
        self.write_session("s5", str(target))
        result = self.run_script(FAKE_SILENT="1")
        self.assertEqual(result.returncode, 1)
        self.assertTrue((self.inbox / "failed" / "s5.json").exists())
        self.assertIn("is missing from", result.stderr)

    def test_already_exists_counts_as_imported(self):
        target = self.home / "proj"
        target.mkdir()
        self.write_session("s6", str(target))
        result = self.run_script(FAKE_ALREADY="1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.inbox / "imported" / "s6.json").exists())
        self.assertIn("already imported", result.stdout)

    def test_unparseable_json_is_quarantined(self):
        (self.inbox / "bad.json").write_text("{not json")
        result = self.run_script()
        self.assertEqual(result.returncode, 1)
        self.assertTrue((self.inbox / "failed" / "bad.json").exists())
        self.assertIn("cannot parse", result.stderr)

    def test_dry_run_reports_without_importing(self):
        target = self.home / "proj"
        target.mkdir()
        source = self.write_session("s4", str(target))
        result = self.run_script("--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("would import ses_phone1 into %s" % target, result.stdout)
        self.assertEqual(self.log.read_text(), "")
        self.assertTrue(source.exists())

    def test_empty_or_missing_inbox_is_a_no_op(self):
        empty = self.run_script("--inbox", str(self.root / "nope"))
        self.assertEqual(empty.returncode, 0)
        self.assertIn("nothing to import", empty.stdout)


if __name__ == "__main__":
    unittest.main()
