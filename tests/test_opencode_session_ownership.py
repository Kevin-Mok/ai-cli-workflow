"""Helpers for the OpenCode active-session ownership TUI plugin.

Node 22 strips types itself, so these tests import src/ownership.ts directly.
"""

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

NODE = shutil.which("node")
ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "dot_config/opencode/plugins/session-ownership"
OWNERSHIP = PLUGIN / "src/ownership.ts"


def run_js(body: str, extra_env: dict | None = None) -> dict:
    script = f"""
import * as fs from "node:fs"
import * as path from "node:path"
import * as o from "{OWNERSHIP.as_uri()}"
{body}
console.log(JSON.stringify(result))
"""
    env = os.environ.copy()
    if extra_env:
        env.update(extra_env)
    out = subprocess.run(
        [NODE, "--no-warnings", "--experimental-strip-types", "--input-type=module", "-e", script],
        capture_output=True,
        text=True,
        check=True,
        env=env,
    )
    return json.loads(out.stdout.strip().splitlines()[-1])


def run_js_with_dir(body: str) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        return run_js(f'const dir = {json.dumps(tmp)};\n{body}')


@unittest.skipIf(NODE is None, "node not installed")
class SessionOwnershipTest(unittest.TestCase):
    def test_owner_path_sanitizes_session_ids(self):
        result = run_js("""
const p = o.ownerFilePath("/state", "../../etc/passwd");
const result = { p, base: p.split("/").pop() };
""")
        self.assertTrue(result["p"].startswith("/state/"))
        self.assertNotIn("/", result["base"])
        self.assertNotIn("..", result["base"])

    def test_claim_free_session_then_newest_steals_from_live_owner(self):
        result = run_js_with_dir("""
const first = o.claimSession({ dir, sessionID: "ses-1", pid: process.pid, token: "token-1", kitty: { listenOn: "unix:/tmp/kitty-a", windowID: "1" } });
const record = JSON.parse(fs.readFileSync(o.ownerFilePath(dir, "ses-1"), "utf8"));
const second = o.claimSession({ dir, sessionID: "ses-1", pid: 999999999, token: "token-2", isAlive: () => true, kitty: { listenOn: "unix:/tmp/kitty-b", windowID: "2" } });
const after = JSON.parse(fs.readFileSync(o.ownerFilePath(dir, "ses-1"), "utf8"));
const result = { first, second, record, after };
""")
        self.assertEqual(result["first"]["state"], "claimed")
        self.assertEqual(result["second"]["state"], "stolen")
        self.assertEqual(result["second"]["previous"]["pid"], result["record"]["pid"])
        self.assertEqual(result["second"]["previous"]["token"], "token-1")
        self.assertEqual(result["second"]["previous"]["kitty"], {"listenOn": "unix:/tmp/kitty-a", "windowID": "1"})
        self.assertEqual(result["record"]["kitty"], {"listenOn": "unix:/tmp/kitty-a", "windowID": "1"})
        self.assertEqual(result["after"]["pid"], 999999999)
        self.assertEqual(result["after"]["token"], "token-2")
        self.assertEqual(result["after"]["kitty"], {"listenOn": "unix:/tmp/kitty-b", "windowID": "2"})
        self.assertEqual(result["after"]["sessionID"], "ses-1")

    def test_claim_reclaims_dead_owner(self):
        result = run_js_with_dir("""
fs.writeFileSync(
  o.ownerFilePath(dir, "ses-dead"),
  JSON.stringify({ version: 1, sessionID: "ses-dead", pid: 999999999, token: "old" }),
);
const state = o.claimSession({ dir, sessionID: "ses-dead", pid: process.pid, token: "new", isAlive: () => false });
const record = JSON.parse(fs.readFileSync(o.ownerFilePath(dir, "ses-dead"), "utf8"));
const result = { state, record, pid: process.pid };
""")
        self.assertEqual(result["state"]["state"], "claimed")
        self.assertEqual(result["record"]["pid"], result["pid"])
        self.assertEqual(result["record"]["token"], "new")

    def test_claim_reclaims_corrupt_owner_file(self):
        result = run_js_with_dir("""
fs.writeFileSync(o.ownerFilePath(dir, "ses-bad"), "not json");
const state = o.claimSession({ dir, sessionID: "ses-bad", pid: process.pid, token: "new" });
const record = JSON.parse(fs.readFileSync(o.ownerFilePath(dir, "ses-bad"), "utf8"));
const result = { state, record };
""")
        self.assertEqual(result["state"]["state"], "claimed")
        self.assertEqual(result["record"]["token"], "new")

    def test_claim_reclaims_same_pid_after_plugin_reload(self):
        result = run_js_with_dir("""
fs.writeFileSync(
  o.ownerFilePath(dir, "ses-self"),
  JSON.stringify({ version: 1, sessionID: "ses-self", pid: process.pid, token: "old" }),
);
const state = o.claimSession({ dir, sessionID: "ses-self", pid: process.pid, token: "new" });
const record = JSON.parse(fs.readFileSync(o.ownerFilePath(dir, "ses-self"), "utf8"));
const result = { state, record };
""")
        self.assertEqual(result["state"]["state"], "claimed")
        self.assertEqual(result["record"]["token"], "new")

    def test_release_only_removes_matching_token(self):
        result = run_js_with_dir("""
o.claimSession({ dir, sessionID: "ses-1", pid: process.pid, token: "mine" });
const wrong = o.releaseSession({ dir, sessionID: "ses-1", token: "other" });
const stillThere = fs.existsSync(o.ownerFilePath(dir, "ses-1"));
const right = o.releaseSession({ dir, sessionID: "ses-1", token: "mine" });
const gone = !fs.existsSync(o.ownerFilePath(dir, "ses-1"));
const missing = o.releaseSession({ dir, sessionID: "ses-1", token: "mine" });
const result = { wrong, stillThere, right, gone, missing };
""")
        self.assertEqual(result["wrong"], False)
        self.assertTrue(result["stillThere"])
        self.assertEqual(result["right"], True)
        self.assertTrue(result["gone"])
        self.assertEqual(result["missing"], False)

    def test_kitty_close_args_prefers_current_socket_and_window(self):
        result = run_js("""
const socketDir = fs.mkdtempSync(path.join(process.env.TMPDIR || "/tmp", "kitty-test-"));
const socket = path.join(socketDir, "sock");
fs.writeFileSync(socket, "");
const args = o.kittyCloseArgs({
  KITTY_LISTEN_ON: `unix:${socket}`,
  KITTY_WINDOW_ID: "42",
}, { socketExists: (p) => fs.existsSync(p) });
const missing = o.kittyCloseArgs({ KITTY_LISTEN_ON: `unix:${socket}` }, { socketExists: (p) => fs.existsSync(p) });
const stale = o.kittyCloseArgs({ KITTY_LISTEN_ON: "unix:/no/such/socket", KITTY_WINDOW_ID: "42" }, { socketExists: () => false });
const result = { args, missing, stale };
""")
        args = result["args"]
        self.assertEqual(len(args), 6)
        self.assertEqual(args[:2], ["@", "--to"])
        self.assertTrue(args[2].startswith("unix:"))
        self.assertEqual(args[3:], ["close-window", "--match", "id:42"])
        self.assertIsNone(result.get("missing"))
        self.assertIsNone(result.get("stale"))

    def test_tracker_claims_navigation_releases_previous_and_takes_over_duplicates(self):
        result = run_js_with_dir("""
const taken = [];
const tracker = o.createOwnershipTracker({
  dir,
  pid: process.pid,
  token: "token-1",
  isAlive: () => true,
  onTakeover: (previous) => taken.push(previous),
});
tracker.visit("ses-a");
const claimedA = fs.existsSync(o.ownerFilePath(dir, "ses-a"));
tracker.visit("ses-b");
const claimedB = fs.existsSync(o.ownerFilePath(dir, "ses-b"));
const releasedA = !fs.existsSync(o.ownerFilePath(dir, "ses-a"));
// Simulate another live owner showing ses-c.
fs.writeFileSync(
  o.ownerFilePath(dir, "ses-c"),
  JSON.stringify({ version: 1, sessionID: "ses-c", pid: 123, token: "other" }),
);
tracker.visit("ses-c");
const cRecord = JSON.parse(fs.readFileSync(o.ownerFilePath(dir, "ses-c"), "utf8"));
const claimedC = cRecord.token === "token-1";
tracker.visit("ses-d");
const claimedAfterTakeover = fs.existsSync(o.ownerFilePath(dir, "ses-d"));
tracker.dispose();
const releasedB = !fs.existsSync(o.ownerFilePath(dir, "ses-b"));
const result = { taken, claimedA, claimedB, releasedA, claimedC, cRecord, claimedAfterTakeover, releasedB };
""")
        self.assertEqual([item["token"] for item in result["taken"]], ["other"])
        self.assertEqual(result["taken"][0]["pid"], 123)
        self.assertTrue(result["claimedA"])
        self.assertTrue(result["claimedB"])
        self.assertTrue(result["releasedA"])
        self.assertTrue(result["claimedC"])
        self.assertEqual(result["cRecord"]["token"], "token-1")
        self.assertTrue(result["claimedAfterTakeover"])
        self.assertTrue(result["releasedB"])

    def test_tracker_takes_over_when_closing_tab_lands_on_other_terminal(self):
        result = run_js_with_dir("""
const taken = [];
const tracker = o.createOwnershipTracker({
  dir,
  pid: process.pid,
  token: "token-1",
  isAlive: () => true,
  onTakeover: (previous) => taken.push(previous),
});
fs.writeFileSync(
  o.ownerFilePath(dir, "ses-b"),
  JSON.stringify({ version: 1, sessionID: "ses-b", pid: 123, token: "other" }),
);
tracker.visit("ses-a");
tracker.visit("ses-b");
const releasedA = !fs.existsSync(o.ownerFilePath(dir, "ses-a"));
const result = { taken, releasedA, claimedB: JSON.parse(fs.readFileSync(o.ownerFilePath(dir, "ses-b"), "utf8")) };
""")
        self.assertEqual([item["token"] for item in result["taken"]], ["other"])
        self.assertTrue(result["releasedA"])
        self.assertEqual(result["claimedB"]["token"], "token-1")

    def test_owner_termination_targets_previous_kitty_window_or_pid(self):
        result = run_js("""
const socketDir = fs.mkdtempSync(path.join(process.env.TMPDIR || "/tmp", "kitty-owner-"));
const socket = path.join(socketDir, "sock");
fs.writeFileSync(socket, "");
const previousKitty = {
  version: 1,
  sessionID: "ses-1",
  pid: 123,
  token: "old",
  kitty: { listenOn: `unix:${socket}`, windowID: "7" },
};
const current = { dir: "/state", pid: 456, token: "new", kitty: { listenOn: `unix:${socket}`, windowID: "8" } };
const kitty = o.ownerTerminationAction(previousKitty, current, { socketExists: (p) => fs.existsSync(p) });
const previousPlain = { version: 1, sessionID: "ses-1", pid: 123, token: "old" };
const signal = o.ownerTerminationAction(previousPlain, current);
const sameWindow = o.ownerTerminationAction(previousKitty, { ...current, kitty: previousKitty.kitty }, { socketExists: (p) => fs.existsSync(p) });
const self = o.ownerTerminationAction({ ...previousPlain, pid: 456 }, current);
const staleSocket = o.ownerTerminationAction(previousKitty, current, { socketExists: () => false });
const result = { kitty, signal, sameWindow, self, staleSocket };
""")
        self.assertEqual(result["kitty"]["kind"], "kitty")
        self.assertEqual(result["kitty"]["args"][-3:], ["close-window", "--match", "id:7"])
        self.assertEqual(result["signal"], {"kind": "signal", "pid": 123, "signal": "SIGTERM"})
        self.assertEqual(result["sameWindow"], {"kind": "signal", "pid": 123, "signal": "SIGTERM"})
        self.assertEqual(result["self"], {"kind": "none"})
        self.assertEqual(result["staleSocket"], {"kind": "signal", "pid": 123, "signal": "SIGTERM"})

    def test_plugin_package_and_cli_config_are_wired(self):
        package = json.loads((PLUGIN / "package.json").read_text())
        cli = json.loads((ROOT / "dot_config/opencode/cli.json").read_text())
        self.assertEqual(package["exports"]["./tui"], "./src/tui.ts")
        self.assertIn("./plugins/session-ownership", cli["plugins"])


if __name__ == "__main__":
    unittest.main()
