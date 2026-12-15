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


def run_js(body: str) -> dict:
    script = f"""
import {{ parseQuota, fiveHourLabel }} from "{QUOTA.as_uri()}"
const body = {json.dumps(body)}
const snap = parseQuota(body, 123)
console.log(JSON.stringify({{ snap, label: fiveHourLabel(snap) }}))
"""
    out = subprocess.run(
        [NODE, "--no-warnings", "--experimental-strip-types", "--input-type=module", "-e", script],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(out.stdout.strip().splitlines()[-1])


@unittest.skipIf(NODE is None, "node not installed")
class QuotaTest(unittest.TestCase):
    def test_live_credit_limit_body_yields_both_windows(self):
        result = run_js(LIVE_BODY)
        self.assertEqual(result["snap"]["fetchedAt"], 123)
        self.assertEqual(result["snap"]["fiveHour"], {"percentage": 42, "resetAt": 1_700_000_000_000})
        self.assertEqual(result["snap"]["weekly"], {"percentage": 72, "resetAt": 1_700_500_000_000})
        self.assertEqual(result["label"], "5h 42% │ wk 72%")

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
