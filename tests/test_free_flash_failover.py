"""Pure helpers of the free-flash-failover OpenCode server plugin."""

import json
import shutil
import subprocess
import unittest
from pathlib import Path

NODE = shutil.which("node")
ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "dot_config/opencode/plugins/free-flash-failover.js"


def run_js(body: str):
    script = f"""
import plugin from "{PLUGIN.as_uri()}"
const t = plugin._test
{body}
console.log(JSON.stringify(result))
"""
    out = subprocess.run([NODE, "--no-warnings", "--input-type=module", "-e", script],
                         capture_output=True, text=True, check=True)
    return json.loads(out.stdout.strip().splitlines()[-1])


FREE_ERR = {"type": "provider.quota", "message": "Free usage limit reached. org_X",
            "response": {"body": "{\"error\":{\"type\":\"FreeLimitGoActiveError\"}}"}}
GO_ERR = {"type": "provider.quota", "message": "Go usage limit reached",
          "response": {"body": "{\"error\":{\"type\":\"GoUsageLimitError\"}}"}}


def idle(id_, created, outcome, error=None):
    item = {"id": id_, "type": "idle", "time": {"created": created}, "outcome": outcome}
    if error:
        item["error"] = error
    return item


@unittest.skipIf(NODE is None, "node not installed")
class FreeFlashFailoverTest(unittest.TestCase):
    def pick(self, items):
        return run_js("const result = t.pickFreeLimitFailure(%s)?.id ?? null" % json.dumps(items))

    def test_newest_failed_free_limit_idle_is_picked(self):
        items = [idle("a", 1, "succeeded"), idle("b", 3, "failed", FREE_ERR),
                 {"id": "m", "type": "assistant", "time": {"created": 2}}]
        self.assertEqual(self.pick(items), "b")

    def test_later_success_wins(self):
        self.assertIsNone(self.pick([idle("b", 3, "failed", FREE_ERR), idle("c", 4, "succeeded")]))

    def test_go_quota_and_interrupt_are_ignored(self):
        self.assertIsNone(self.pick([idle("g", 5, "failed", GO_ERR)]))
        self.assertIsNone(self.pick([idle("i", 5, "interrupted", FREE_ERR)]))
        self.assertIsNone(self.pick([]))

    def test_plugin_shape(self):
        result = run_js("const result = {id: plugin.id, setup: typeof plugin.setup}")
        self.assertEqual(result, {"id": "free-flash-failover", "setup": "function"})


if __name__ == "__main__":
    unittest.main()
