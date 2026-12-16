"""Pure helpers of the free-flash-failover OpenCode server plugin."""

import json
import os
import shutil
import subprocess
import tempfile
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

    def run_setup_event(self, event, fail_session=False):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            opencode = home / ".opencode/bin/opencode"
            opencode.parent.mkdir(parents=True)
            opencode.write_text(
                "#!/usr/bin/env bash\n"
                "printf '%s\\n' \"$*\" >> \"$CALL_LOG\"\n"
                "if [ \"$FAIL_SESSION\" = 1 ] && [ \"$3\" = \"/api/session/ses_test\" ]; then exit 1; fi\n"
                "case \"$2 $3\" in\n"
                "  'GET /api/session/ses_test') printf '%s\\n' \"$SESSION_JSON\" ;;\n"
                "  'GET /api/session/ses_test/message') printf '%s\\n' \"$MESSAGE_JSON\" ;;\n"
                "  *) printf '{}\\n' ;;\n"
                "esac\n")
            opencode.chmod(0o755)
            ai_pace = home / ".local/bin/ai-pace"
            ai_pace.parent.mkdir(parents=True)
            ai_pace.write_text(
                "#!/usr/bin/env bash\n"
                "printf 'ai-pace %s\\n' \"$*\" >> \"$CALL_LOG\"\n")
            ai_pace.chmod(0o755)
            call_log = home / "calls.log"
            message = json.dumps({"data": [
                idle("fail-1", 10, "failed", FREE_ERR),
            ]})
            session = json.dumps({"data": {
                "id": "ses_test",
                "model": {"id": "deepseek-v4.1-flash-free", "providerID": "opencode"},
            }})
            script = f"""
import plugin from "{PLUGIN.as_uri()}"
import {{ readFileSync }} from "node:fs"
const callLog = {json.dumps(str(call_log))}
const wait = (ms) => new Promise((r) => setTimeout(r, ms))
let subscribed = null
let dispose
await plugin.setup({{
  event: {{
    subscribe: ({{ types }}) => {{
      subscribed = types
      return (async function* () {{
        yield {json.dumps(event)}
      }})()
    }},
  }},
}}).then((fn) => {{ dispose = fn }})
for (let i = 0; i < 100; i++) {{
  let text = ""
  try {{ text = readFileSync(callLog, "utf8") }} catch {{}}
  if (text.includes("ai-pace") || (Number({json.dumps(fail_session)}) && text.includes("/api/session/ses_test"))) break
  await wait(50)
}}
if (typeof dispose === "function") dispose()
console.log(JSON.stringify({{ subscribed }}))
"""
            env = dict(os.environ, HOME=str(home), CALL_LOG=str(call_log),
                       FAIL_SESSION="1" if fail_session else "0",
                       SESSION_JSON=session, MESSAGE_JSON=message)
            out = subprocess.run(
                [NODE, "--no-warnings", "--input-type=module", "-e", script],
                env=env, capture_output=True, text=True, timeout=15)
            self.assertEqual(out.returncode, 0, out.stderr)
            result = json.loads(out.stdout.strip().splitlines()[-1])
            calls = call_log.read_text().splitlines() if call_log.exists() else []
            return result, calls, out.stderr

    def test_execution_failed_event_switches_session_and_routes(self):
        event = {"type": "session.execution.failed",
                 "data": {"sessionID": "ses_test"}}
        result, calls, stderr = self.run_setup_event(event)
        self.assertIn("session.execution.failed", result["subscribed"])
        self.assertIn("session.idle", result["subscribed"])
        joined = "\n".join(calls)
        self.assertIn("api GET /api/session/ses_test", joined)
        self.assertIn("api GET /api/session/ses_test/message", joined)
        self.assertIn("api POST /api/session/ses_test/model", joined)
        self.assertIn("opencode-go", joined)
        self.assertIn("api POST /api/session/ses_test/prompt", joined)
        self.assertIn("ai-pace --route-opencode", joined)
        self.assertIn("free-flash-failover:", stderr)

    def test_failed_session_lookup_is_logged_not_silent(self):
        event = {"type": "session.execution.failed",
                 "data": {"sessionID": "ses_test"}}
        result, calls, stderr = self.run_setup_event(event, fail_session=True)
        self.assertIn("session.execution.failed", result["subscribed"])
        self.assertTrue(any("session lookup failed" in line for line in stderr.splitlines()),
                        stderr)
        self.assertFalse(any(line.startswith("ai-pace ") for line in calls))


if __name__ == "__main__":
    unittest.main()
