"""Quota parsing for the OpenCode statusline plugin (src/quota.ts).

Node 22 strips types itself, so the test imports the TypeScript module directly.
"""

import json
import shutil
import subprocess
import unittest
from pathlib import Path

NODE = shutil.which("node")
ROOT = Path(__file__).resolve().parent.parent
QUOTA = ROOT / "dot_config/opencode/plugins/statusline/src/quota.ts"

LIVE_BODY = {
    "code": 200,
    "success": True,
    "data": {
        "level": "lite",
        "limits": [
            {"type": "CREDIT_LIMIT", "unit": 3, "number": 5, "percentage": 41.5, "nextResetTime": 1_700_000_000_000},
            {"type": "CREDIT_LIMIT", "unit": 6, "number": 1, "percentage": 72, "nextResetTime": 1_700_500_000_000},
        ],
    },
}


GO_BODY = {
    "usage": {
        "rolling": {"status": "ok", "percent": 0, "resetsAt": "2026-12-16T02:58:57.920Z"},
        "weekly": {"status": "ok", "percent": 45, "resetsAt": "2026-12-21T00:00:00.000Z"},
        "monthly": {"status": "ok", "percent": 41, "resetsAt": "2027-01-12T18:36:37.000Z"},
    },
}


def run_node(script: str) -> dict:
    out = subprocess.run(
        [NODE, "--no-warnings", "--experimental-strip-types", "--input-type=module", "-e", script],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(out.stdout.strip().splitlines()[-1])


def run_js(body: str) -> dict:
    script = f"""
import {{ parseQuota, fiveHourLabel }} from "{QUOTA.as_uri()}"
const body = {json.dumps(body)}
const snap = parseQuota(body, 123, "zai-coding-plan")
console.log(JSON.stringify({{ snap, label: fiveHourLabel(snap) }}))
"""
    return run_node(script)


def run_go_js(body: str) -> dict:
    script = f"""
import {{ parseGoUsage, quotaSource }} from "{QUOTA.as_uri()}"
const body = {json.dumps(body)}
const providers = ["zai-coding-plan", "opencode-go", "opencode", "unknown"]
console.log(JSON.stringify({{ snap: parseGoUsage(body, 321, "opencode-go"), sources: Object.fromEntries(providers.map((p) => [p, quotaSource(p)])) }}))
"""
    return run_node(script)


@unittest.skipIf(NODE is None, "node not installed")
class QuotaTest(unittest.TestCase):
    def test_go_usage_body_yields_rolling_and_weekly(self):
        result = run_go_js(GO_BODY)
        self.assertEqual(result["snap"]["fetchedAt"], 321)
        self.assertEqual(result["snap"]["providerID"], "opencode-go")
        self.assertEqual(result["snap"]["fiveHour"], {"percentage": 0, "resetAt": 1_797_389_937_920})
        self.assertEqual(result["snap"]["weekly"], {"percentage": 45, "resetAt": 1_797_811_200_000})
        self.assertNotIn("monthly", result["snap"])

    def test_quota_source_maps_providers(self):
        result = run_go_js(GO_BODY)
        self.assertEqual(
            result["sources"],
            {"zai-coding-plan": "zai", "opencode-go": "go", "opencode": None, "unknown": None},
        )

    def test_go_body_without_windows_throws(self):
        with self.assertRaises(subprocess.CalledProcessError):
            run_go_js({"usage": {"monthly": GO_BODY["usage"]["monthly"]}})

    def test_live_credit_limit_body_yields_both_windows(self):
        result = run_js(LIVE_BODY)
        self.assertEqual(result["snap"]["fetchedAt"], 123)
        self.assertEqual(result["snap"]["providerID"], "zai-coding-plan")
        self.assertEqual(result["snap"]["fiveHour"], {"percentage": 42, "resetAt": 1_700_000_000_000})
        self.assertEqual(result["snap"]["weekly"], {"percentage": 72, "resetAt": 1_700_500_000_000})
        self.assertEqual(result["label"], "5h 42% │ wk 72%")

    def test_snapshots_are_tagged_with_their_provider(self):
        # A snapshot must say which provider it describes, so the TUI can drop
        # stale events after a model switch.
        self.assertEqual(run_js(LIVE_BODY)["snap"]["providerID"], "zai-coding-plan")

    def test_missing_windows_are_omitted(self):
        body = {"success": True, "data": {"limits": [{"type": "CREDIT_LIMIT", "unit": 6, "number": 1, "percentage": 7}]}}
        snap = run_js(body)["snap"]
        self.assertNotIn("fiveHour", snap)
        self.assertEqual(snap["weekly"]["percentage"], 7)

    def test_unsuccessful_body_throws(self):
        with self.assertRaises(subprocess.CalledProcessError):
            run_js({"success": False})


if __name__ == "__main__":
    unittest.main()
