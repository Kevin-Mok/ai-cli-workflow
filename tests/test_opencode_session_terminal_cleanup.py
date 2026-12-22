"""Helpers for the OpenCode session-tab terminal cleanup TUI plugin.

Node 22 strips types itself, so these tests import src/cleanup.ts directly.
"""

import json
import shutil
import subprocess
import unittest
from pathlib import Path

NODE = shutil.which("node")
ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "dot_config/opencode/plugins/session-terminal-cleanup"
CLEANUP = PLUGIN / "src/cleanup.ts"


def run_js(body: str) -> dict:
    script = f"""
import * as c from "{CLEANUP.as_uri()}"
{body}
console.log(JSON.stringify(result))
"""
    out = subprocess.run(
        [NODE, "--no-warnings", "--experimental-strip-types", "--input-type=module", "-e", script],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(out.stdout.strip().splitlines()[-1])


@unittest.skipIf(NODE is None, "node not installed")
class SessionTerminalCleanupTest(unittest.TestCase):
    def test_removed_session_ids_only_returns_closed_tabs(self):
        result = run_js("""
const result = c.removedSessionIDs(new Set(["a", "b"]), ["b", "c"]);
""")
        self.assertEqual(result, ["a"])

    def test_closed_last_tab_only_when_tabs_become_empty(self):
        result = run_js("""
const result = {
  last: c.closedLastTab(new Set(["a"]), []),
  stillOpen: c.closedLastTab(new Set(["a", "b"]), ["b"]),
  alreadyEmpty: c.closedLastTab(new Set(), []),
  openedFromEmpty: c.closedLastTab(new Set(), ["a"]),
};
""")
        self.assertEqual(
            result,
            {"last": True, "stillOpen": False, "alreadyEmpty": False, "openedFromEmpty": False},
        )

    def test_remove_session_terminals_removes_every_terminal_for_session(self):
        result = run_js("""
const listed = [];
const removed = [];
const client = {
  experimental: {
    persistentPty: {
      async list(input) {
        listed.push(input);
        return [{ id: "pty-1" }, { id: "pty-2" }];
      },
      async remove(input) {
        removed.push(input);
      },
    },
  },
};
const count = await c.removeSessionTerminals(client, "ses-1");
const result = { listed, removed, count };
""")
        self.assertEqual(result["listed"], [{"sessionID": "ses-1"}])
        self.assertEqual(result["removed"], [{"ptyID": "pty-1"}, {"ptyID": "pty-2"}])
        self.assertEqual(result["count"], 2)

    def test_remove_session_terminals_continues_after_individual_failure(self):
        result = run_js("""
const removed = [];
const logs = [];
const client = {
  experimental: {
    persistentPty: {
      async list() {
        return [{ id: "pty-1" }, { id: "pty-2" }];
      },
      async remove(input) {
        removed.push(input);
        if (input.ptyID === "pty-1") throw new Error("gone");
      },
    },
  },
};
const count = await c.removeSessionTerminals(client, "ses-1", (message) => logs.push(message));
const result = { removed, count, logCount: logs.length };
""")
        self.assertEqual(result["removed"], [{"ptyID": "pty-1"}, {"ptyID": "pty-2"}])
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["logCount"], 1)

    def test_remove_session_terminals_swallows_list_failure(self):
        result = run_js("""
const logs = [];
const client = {
  experimental: {
    persistentPty: {
      async list() {
        throw new Error("offline");
      },
      async remove() {
        throw new Error("should not be called");
      },
    },
  },
};
const count = await c.removeSessionTerminals(client, "ses-1", (message) => logs.push(message));
const result = { count, logCount: logs.length };
""")
        self.assertEqual(result["count"], 0)
        self.assertEqual(result["logCount"], 1)

    def test_plugin_package_and_cli_config_are_wired(self):
        package = json.loads((PLUGIN / "package.json").read_text())
        cli = json.loads((ROOT / "dot_config/opencode/cli.json").read_text())
        self.assertEqual(package["exports"]["./tui"], "./src/tui.ts")
        self.assertIn("./plugins/session-terminal-cleanup", cli["plugins"])


if __name__ == "__main__":
    unittest.main()
