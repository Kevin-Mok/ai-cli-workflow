# Codex resume handoff

Prevent another read-only handoff by checking the exact Linux thread lock before suggesting resume. Record the live recovery and provide a bounded repair for the same symptom.

- [x] Confirm root cause from the running owner's descriptors, the matching resume and the terminal after retry. Record the [incident](../docs/postmortem/2026-12-30-codex-resume-writer-lock.md).
- [x] Reproduce with disposable processes holding real file locks. Protect the shared server, different threads, stale PIDs and newer owners.
- [x] Add a read-only check with an explicit, scoped release option. Link the report, reviewed finding and repair registry.
- [x] Run the focused suite, registry and smoke tests. Apply just the managed files, compare live bytes and verify the installed check.

Only the postmortem skill, its install paths, focused tests and related documentation change. Preserve existing postmortem ledger edits, Blood upgrade allowlist entry, and unrelated Jarvis, OpenCode, upgrade and handoff work. Leave the active application and its worktrees alone. No CLI interception or automatic termination. A handoff interrupts work and cannot recover unsaved model output. Roll back by reverting the scoped commit and archiving only the matching deployed script after verifying its contents.

## Verification and review

- The five initial lock tests failed with exit 127 for the absent script. The registry test then failed for the unknown fix. The deployment test identified an existing omission of `references/blood-ui-input.md`. Adding just that missing tracked reference to sync-paths restored the installed helper.
- `python3 -B tests/test_codex_resume_lock.py -v` passed all seven cases (exit 0). Real disposable Linux locks exercised ownership and approval checks. The tests never target a real Codex thread. The automated release was tested on disposable processes only.
- `python3 -B scripts/smoke_postmortem_memory.py` passed (exit 0). Before and after, `python3 -B tests/test_postmortem_memory.py` passed 61/62 (exit 1). Exactly the same 484 coverage errors refer to missing default roots and historical sources under /home/example. Changing the global coverage contract is out of scope.
- The scoped fish refresh installed five managed files. All five match the source. On source and installed copies, `check --postmortem` for this report exited 0 with zero errors. The reviewed digest starts with `c09ebb1bc4f1`. Search and fix-list returned `local-codex-resume-writer-lock` with the destructive flag set. A live read-only check protected the shared app server. The original terminal recovery was manual.
- The helper requires an explicit thread and owner for release. No automatic process takeover. Recheck ownership at the time of use. See the report for how to verify the new terminal and the limits of a point-in-time check.

Delivery milestone `fix(codex): guard interactive handoffs by thread lock owner`. No changes to tracker code. No further activation step required for the installed helper.

### Delivery follow-up

The remote matched ff188567 after verification in a clean clone. The first clone attempted cross-device hardlinks. A fresh copy with `--no-hardlinks` passed rebase, seven tests, the targeted ledger check and the push gate. [Delivery note](../docs/postmortem/2026-12-30-resume-check-clone.md) records the scope. Follow-up milestone `docs: record cross-device verification recovery` changes only the note, plan and its reviewed hash.
