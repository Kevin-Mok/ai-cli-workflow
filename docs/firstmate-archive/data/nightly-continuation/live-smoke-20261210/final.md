Kevin, both offline tasks passed with the same native worker. Run these from the [run directory](/home/kevin/coding/firstmate/data/nightly-continuation/live-smoke-20261210). No sudo needed.

cat A.classifications.txt

**Expected**
```text
RETIRED
OPEN
HOLD
```

cat B.smoke.log

**Expected**
```text
PASS — blank, three matched pairs, input mismatch, censored pair, unproved PDF, seed relabel, and quality errors, checked PDF, and documented discovery. Synthetic only.
```

python3 -B -c 'import json; print(json.load(open("duplicate-A.receipt.json"))["exit"], json.load(open("duplicate-A.output.json"))["action"])'

**Expected**
```text
3 already_claimed
```

**Verified.** Firstmate independently claimed B after A finished. Both nominations used fresh Codex quota readings at 100%. The ledger recorded two claims, two acknowledgments, and one duplicate refusal without a dispatch. The final check reported zero occupied slots at 18:18:28 UTC, ahead of the 18:27:17 UTC handoff and 18:30:12 UTC cutoff.

**Use.** Charlie can review the ordered assignments, UTC receipts, and test logs in the [handoff](/home/kevin/coding/firstmate/data/nightly-continuation/live-smoke-20261210/handoff.md).

**Implemented.** Saved both decision sequences in one SQLite ledger. A’s acknowledgment needed a timestamp-field correction, and its snapshot still showed A active after the test ended. Firstmate reconciled the completion before claiming B. Native Codex reported the worker completed and exposes no separate close action for a completed child.