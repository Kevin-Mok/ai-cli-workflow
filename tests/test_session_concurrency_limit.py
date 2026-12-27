"""Filesystem slot helpers of the session-concurrency-limit OpenCode plugin."""

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

NODE = shutil.which("node")
ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "dot_config/opencode/plugins/session-concurrency-limit.js"


def run_js(body: str, env=None):
    script = f"""
import plugin from "{PLUGIN.as_uri()}"
const t = plugin._test
{body}
console.log(JSON.stringify(result))
"""
    full_env = dict(os.environ)
    if env:
        full_env.update(env)
    out = subprocess.run(
        [NODE, "--no-warnings", "--input-type=module", "-e", script],
        capture_output=True,
        text=True,
        check=True,
        env=full_env,
    )
    return json.loads(out.stdout.strip().splitlines()[-1])


@unittest.skipIf(NODE is None, "node not installed")
class SessionConcurrencyLimitTest(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="oc-limit-")

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def occupy(self, index, session="holder", pid=None):
        """Write a slot owned by a live PID so a child process sees it as held."""
        path = Path(self.root) / f"slot-{index}.lock"
        path.write_text(json.dumps({"pid": pid or os.getpid(), "sessionID": session, "time": 0}))

    def acquire(self, session, wait_ms=200, max_=2):
        return run_js(
            "const result = await t.acquireSlot(%s)"
            % json.dumps(
                {"root": self.root, "max": max_, "sessionID": session, "waitMs": wait_ms}
            )
        )

    def test_single_process_takes_distinct_slots(self):
        result = run_js(
            """
const first = await t.acquireSlot(%s)
const second = await t.acquireSlot(%s)
const result = { first, second }
"""
            % (
                json.dumps({"root": self.root, "max": 2, "sessionID": "a", "waitMs": 200}),
                json.dumps({"root": self.root, "max": 2, "sessionID": "b", "waitMs": 200}),
            )
        )
        self.assertFalse(result["first"]["failedOpen"])
        self.assertFalse(result["second"]["failedOpen"])
        self.assertNotEqual(result["first"]["index"], result["second"]["index"])

    def test_full_budget_fails_open_after_wait(self):
        self.occupy(0, "a")
        self.occupy(1, "b")
        third = self.acquire("c", wait_ms=150)
        self.assertTrue(third["failedOpen"])
        self.assertIsNone(third["index"])
        self.assertGreaterEqual(third["waitedMs"], 150)

    def test_release_frees_slot(self):
        self.occupy(0, "a")
        blocked = self.acquire("b", max_=1, wait_ms=150)
        self.assertTrue(blocked["failedOpen"])
        freed = run_js("const result = t.releaseSlot(%s, 0)" % json.dumps(self.root))
        self.assertTrue(freed)
        again = self.acquire("b", max_=1)
        self.assertEqual(again["index"], 0)
        self.assertFalse(again["failedOpen"])

    def test_dead_holder_is_reclaimed(self):
        self.occupy(0, "a", pid=999999)
        again = self.acquire("b", max_=1, wait_ms=150)
        self.assertEqual(again["index"], 0)
        self.assertFalse(again["failedOpen"])

    def test_parse_max_prefers_env_then_option(self):
        env = run_js(
            "const result = t.parseMax(7, {HOME: '/tmp', OPENCODE_MAX_CONCURRENT: '2'})"
        )
        self.assertEqual(env, 2)
        option = run_js("const result = t.parseMax(5, {HOME: '/tmp'})")
        self.assertEqual(option, 5)
        default = run_js("const result = t.parseMax(undefined, {HOME: '/tmp'})")
        self.assertEqual(default, 3)
        bogus = run_js("const result = t.parseMax(0, {HOME: '/tmp'})")
        self.assertEqual(bogus, 3)

    def test_missing_kind_counts_as_primary(self):
        result = run_js(
            """const result = ["primary", undefined, "title", "compaction", "generate"].map(
  (kind) => t.isPrimary(kind === undefined ? { sessionID: "s" } : { kind, sessionID: "s" })
)"""
        )
        self.assertEqual(result, [True, True, False, False, False])

    def test_plugin_shape(self):
        result = run_js(
            "const result = {id: plugin.id, setup: typeof plugin.setup}"
        )
        self.assertEqual(result, {"id": "session-concurrency-limit", "setup": "function"})


if __name__ == "__main__":
    unittest.main()
