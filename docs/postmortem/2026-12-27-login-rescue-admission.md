# Login rescue admission started with a failing ledger

The admission suite failed before the new skill existed. Keep the existing decisions and frozen cases intact while bringing the ledger back within its contract.

## Evidence and impact

At `3e534a51`, all seven tests in `python3 -m unittest discover -s tests -p test_skill_admissions.py` failed. The Markdown ledger measured 21,699 bytes against a 20,000-byte cap. Two rebuild rules had been added as structured admissions. The validator recognizes only the lean admission rule there. The Blood rewrite skill had stale measurements and no active routing case. This prevented a verified login rescue admission.

## Lookup and action

Searching for `skill admissions ledger exceeds 20000 bytes missing precedents` returned a privacy approval case that does not apply. No registered permanent fix matched. The [earlier ledger incident](2026-12-18-skill-admissions-invalid-json.md) covers the same size limit and the rule notes convention.

Moved both decisions to the rule notes and two unchanged skill records to the existing companion ledger. Corrected the Blood rewrite measurements. Added the missing Blood case and the rescue case without changing any of the 81 original prompts, expectations or predictions.

## Activation preflight

The scoped refresh dry run checked the two existing files but reported the new skill as `not in the sync list` (exit 1). A search for `bmoi not in the sync list new skill refresh-config` suggested checking inventory. No matching automatic fix applies. bmoi requires an exact entry in `sync-paths`. Adding that entry let the same dry run find all three files.

## Verification

Verified at runtime. The focused suite passed all seven tests. The two ledgers measure 19,846 and 16,757 bytes. The routing proxy passed 75 of 83 cases, up from 73 of 81. The five pre-existing trim failures and 27 inventory discrepancies remain outside this change.

Scoped `refresh-config` exited 0. The installed skill matched the source byte for byte and the Claude link resolved. This verifies skill availability. The recovery command still needs a separate privileged install and host checks.
