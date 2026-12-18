# Skill admissions append wrote invalid JSON and exceeded its size budget

## Symptom and impact

- Appending the `plan-artifact-save-rule` admission entry to
  `docs/skill-admissions.md` produced invalid JSON and 6 of 7
  `test_skill_admissions.py` tests errored on JSON parsing.
- After repairing the missing brace, the file was 20,607 bytes, over the
  20,000-byte ledger budget, so the same 6 tests failed on the size assertion.

## Lookup before remediation

- Query: `wrote invalid JSON before validating append`.
- Match: `ext-boundary-error-contracts` (score 3) — not directly applicable:
  it covers HTTP/CLI boundary error contracts and persisted configuration
  recovery, not an append script that serializes before validating.
- Applicability decision: no prior remedy applied; inspect the ledger JSON and
  rerun the focused tests before changing anything.

## Cause

The append helper wrote the edited file before validating the resulting JSON,
so a missing brace became a committed working-tree failure. The additions were
also appended without checking the existing ledger's 20,000-byte test budget,
and rule admissions are normally recorded in `skill-admissions-notes.md`
instead of the structured skill ledger.

## Remedy

- Removed the `plan-artifact-save-rule` structured entry from
  `docs/skill-admissions.md` and recorded the rule admission in
  `docs/skill-admissions-notes.md` beside the other dated rule admissions.
- Serialized and validated the JSON before writing the file.

## Verification

- `python3 -m unittest discover -s tests -p test_skill_admissions.py` passed.
- `wc -c docs/skill-admissions.md` reported 19,990 bytes, below the 20,000
  budget.
- `postmortem_memory.py check --postmortem` passed for this report.

## Current status

`verified_fix` at code scope; root-cause confidence `confirmed`.

## Remaining limits

Pre-existing calibration drift reported by `scripts/sync-vetted-skills --check`
is unrelated and unchanged.
