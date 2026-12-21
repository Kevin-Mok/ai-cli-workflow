"""Pure helpers and event wiring of the opendesign-failover OpenCode plugin."""

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

NODE = shutil.which("node")
ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "dot_config/opencode/plugins/opendesign-failover.js"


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


ERR_502 = {
    "type": "api",
    "status": 502,
    "message": "Provider request failed with HTTP 502 (POST https://amr-link.open-design.ai/v1/chat/completions)",
    "response": {"body": ""},
}
ERR_502_NO_STATUS = {
    "type": "api",
    "message": "Provider request failed with HTTP 502 (POST https://amr-link.open-design.ai/v1/chat/completions)",
}
ERR_503 = {
    "type": "api",
    "status": 503,
    "message": "Provider request failed with HTTP 503 (POST https://amr-link.open-design.ai/v1/chat/completions)",
}
ERR_429 = {
    "type": "provider.quota",
    "status": 429,
    "message": "Free usage limit reached. org_X",
}


def idle(id_, created, outcome, error=None):
    item = {"id": id_, "type": "idle", "time": {"created": created}, "outcome": outcome}
    if error:
        item["error"] = error
    return item


@unittest.skipIf(NODE is None, "node not installed")
class OpendesignFailoverTest(unittest.TestCase):
    def match(self, error, provider=None):
        args = [json.dumps(error)]
        if provider is not None:
            args.append(json.dumps(provider))
        return run_js("const result = t.isOpendesign502Error(%s)" % ", ".join(args))

    def pick(self, items):
        return run_js("const result = t.pickOpendesign502Failure(%s)?.id ?? null" % json.dumps(items))

    def test_http_502_matches_with_or_without_status(self):
        self.assertTrue(self.match(ERR_502))
        self.assertTrue(self.match(ERR_502_NO_STATUS))
        self.assertTrue(self.match(ERR_502, "opendesign"))
        self.assertFalse(self.match(ERR_502, "opencode-go"))

    def test_other_provider_errors_do_not_match(self):
        self.assertFalse(self.match(ERR_503))
        self.assertFalse(self.match(ERR_429))
        self.assertFalse(self.match({"type": "api", "status": 502, "message": "Gateway down"}))
        self.assertFalse(self.match(None))

    def test_newest_failed_opendesign_502_idle_is_picked(self):
        items = [idle("a", 1, "succeeded"), idle("b", 3, "failed", ERR_502),
                 {"id": "m", "type": "assistant", "time": {"created": 2}}]
        self.assertEqual(self.pick(items), "b")

    def test_later_success_wins(self):
        self.assertIsNone(self.pick([idle("b", 3, "failed", ERR_502), idle("c", 4, "succeeded")]))

    def test_other_errors_and_interrupt_are_ignored(self):
        self.assertIsNone(self.pick([idle("g", 5, "failed", ERR_503)]))
        self.assertIsNone(self.pick([idle("i", 5, "interrupted", ERR_502)]))
        self.assertIsNone(self.pick([]))

    def test_plugin_shape(self):
        result = run_js("const result = {id: plugin.id, setup: typeof plugin.setup}")
        self.assertEqual(result, {"id": "opendesign-failover", "setup": "function"})

    def run_setup_event(self, event, session=None, message=None, fail_session=False):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            opencode = home / ".opencode/bin/opencode"
            opencode.parent.mkdir(parents=True)
            opencode.write_text(
                "#!/usr/bin/env bash\n"
                "printf '%s\\n' \"$*\" >> \"$CALL_LOG\"\n"
                "if [ \"$FAIL_SESSION\" = 1 ] && [ \"$2 $3\" = \"GET /api/session/ses_test\" ]; then exit 1; fi\n"
                "case \"$2 $3\" in\n"
                "  'GET /api/session/ses_test') printf '%s\\n' \"$SESSION_JSON\" ;;\n"
                "  'GET /api/session/ses_test/message') printf '%s\\n' \"$MESSAGE_JSON\" ;;\n"
                "  *) printf '{}\\n' ;;\n"
                "esac\n")
            opencode.chmod(0o755)
            call_log = home / "calls.log"
            if message is None:
                message = {"data": [idle("fail-1", 10, "failed", ERR_502)]}
            if session is None:
                session = {"data": {
                    "id": "ses_test",
                    "model": {"id": "deepseek-v4.1-flash-eco", "providerID": "opendesign"},
                }}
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
for (let i = 0; i < 20; i++) {{
  let text = ""
  try {{ text = readFileSync(callLog, "utf8") }} catch {{}}
  if (text.includes("/api/session/ses_test/prompt") || Number({json.dumps(fail_session)})) break
  await wait(50)
}}
await wait(50)
if (typeof dispose === "function") dispose()
console.log(JSON.stringify({{ subscribed }}))
"""
            env = dict(os.environ, HOME=str(home), CALL_LOG=str(call_log),
                       FAIL_SESSION="1" if fail_session else "0",
                       SESSION_JSON=json.dumps(session), MESSAGE_JSON=json.dumps(message))
            out = subprocess.run(
                [NODE, "--no-warnings", "--input-type=module", "-e", script],
                env=env, capture_output=True, text=True, timeout=15)
            self.assertEqual(out.returncode, 0, out.stderr)
            result = json.loads(out.stdout.strip().splitlines()[-1])
            calls = call_log.read_text().splitlines() if call_log.exists() else []
            return result, calls, out.stderr

    def test_failed_event_switches_to_go_flash_low_and_continues(self):
        event = {"type": "session.execution.failed", "data": {"sessionID": "ses_test"}}
        result, calls, stderr = self.run_setup_event(event)
        self.assertIn("session.execution.failed", result["subscribed"])
        self.assertIn("session.idle", result["subscribed"])
        joined = "\n".join(calls)
        self.assertIn("api GET /api/session/ses_test", joined)
        self.assertIn("api GET /api/session/ses_test/message", joined)
        model_call = next((line for line in calls if "POST /api/session/ses_test/model" in line), "")
        self.assertIn("opencode-go", model_call)
        self.assertIn("deepseek-v4.1-flash", model_call)
        self.assertIn("low", model_call)
        prompt_call = next((line for line in calls if "POST /api/session/ses_test/prompt" in line), "")
        self.assertIn("continue", prompt_call.lower())
        self.assertNotIn("ai-pace", joined)
        self.assertIn("opendesign-failover:", stderr)

    def test_non_opendesign_session_is_ignored(self):
        event = {"type": "session.execution.failed", "data": {"sessionID": "ses_test"}}
        session = {"data": {
            "id": "ses_test",
            "model": {"id": "deepseek-v4.1-flash", "providerID": "opencode-go"},
        }}
        _result, calls, _stderr = self.run_setup_event(event, session=session)
        joined = "\n".join(calls)
        self.assertIn("api GET /api/session/ses_test", joined)
        self.assertNotIn("/api/session/ses_test/model", joined)
        self.assertNotIn("/api/session/ses_test/prompt", joined)

    def test_failed_session_lookup_is_logged_not_silent(self):
        event = {"type": "session.execution.failed", "data": {"sessionID": "ses_test"}}
        _result, calls, stderr = self.run_setup_event(event, fail_session=True)
        self.assertTrue(any("session lookup failed" in line for line in stderr.splitlines()),
                        stderr)
        self.assertFalse(any("/api/session/ses_test/model" in line for line in calls))

    def test_retry_hook_vetoes_opendesign_502_retries(self):
        script = f"""
import plugin from "{PLUGIN.as_uri()}"
let hookName = null
let hookOptions = null
const callbacks = {{}}
await plugin.setup({{
  event: {{ subscribe: () => (async function* () {{}})() }},
  session: {{
    hook: async (name, callback, options) => {{
      hookName = name
      hookOptions = options
      callbacks[name] = callback
      return {{ dispose: async () => {{}} }}
    }},
  }},
}})
const decide = (event) => {{
  const e = {{ ...event, decision: event.decision ?? {{ retry: true, delay: 45000 }} }}
  callbacks.retry(e)
  return e.decision
}}
const result = {{
  hookName,
  hookOptions,
  od: decide({{
    providerID: "opendesign",
    model: {{ providerID: "opendesign", id: "deepseek-v4.1-flash-eco" }},
    error: {json.dumps(ERR_502)},
    attempt: 1,
  }}),
  otherProvider: decide({{
    model: {{ providerID: "opencode-go", id: "deepseek-v4.1-flash" }},
    error: {json.dumps(ERR_502)},
    attempt: 1,
  }}),
  otherError: decide({{
    model: {{ providerID: "opendesign", id: "deepseek-v4.1-flash-eco" }},
    error: {json.dumps(ERR_503)},
    attempt: 1,
  }}),
}}
console.log(JSON.stringify(result))
"""
        out = subprocess.run(
            [NODE, "--no-warnings", "--input-type=module", "-e", script],
            capture_output=True, text=True, timeout=15)
        self.assertEqual(out.returncode, 0, out.stderr)
        result = json.loads(out.stdout.strip().splitlines()[-1])
        self.assertEqual(result["hookName"], "retry")
        self.assertEqual(result["od"], {"retry": False})
        self.assertEqual(result["otherProvider"], {"retry": True, "delay": 45000})
        self.assertEqual(result["otherError"], {"retry": True, "delay": 45000})


if __name__ == "__main__":
    unittest.main()
