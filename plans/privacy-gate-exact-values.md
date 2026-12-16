# Exact privacy-gate review values

Add an explicit local review command that shows exact indexed values with paths, lines, categories and context, while preserving default hook redaction and refusal behavior.

## Scope and decisions

Change scripts/privacy_gate.py, its disposable-repository tests, README and smoke checks.
Preserve every pre-existing dirty edit, especially README and the reviewed-content policy.
Use check --show-values for width-bounded human fields and add --json for complete pretty-printed machine output; refuse disclosure on lifecycle and pre-push commands.
Read immutable index/tree blobs, including LFS payloads, rather than unstaged worktree content.
Do not change detection policy, approvals, hooks or commit authority.

## Work

- [x] Capture initial status and read scanner/test contracts.
- [x] Observe defining tests fail before implementation (unknown flag: exit 2 rather than refusal 1).
- [x] Implement exact-value review and update README and smoke checks.
- [x] Run privacy regressions and real Firstmate comparison.

## Verification and risks

Run python3 tests/test_pre_commit_privacy_gate.py, test_privacy_gate_sanitize.py, test_audit_public_history.py and test_checkpoint_privacy_gate.py.
Compare Firstmate check --show-values with its normal check: same 25 refusal flags, exact values only in explicit mode.
Review values remain private terminal output; do not attach real sensitive output to public logs.
Rollback removes the new review option and helper, leaving existing detection unchanged.
No global configuration change or blanket sanitation is planned.

## Final verification and review

- Six new tests pass: staged/worktree divergence, repeated values and terminal escaping, check-only restriction, frozen tree/private literals, LFS payloads, and installed chezmoi layout/bundle installation.
- Final gate suite: 66 tests, 64 pass and two existing fixture/hash failures.
- Original HEAD gate reproduces both failures with the pre-existing policy/index mismatch; see docs/postmortem/2026-11-11-privacy-review-baseline-fixture.md.
- Sanitizer: 8 tests pass; history scanner: 14 pass; checkpoint privacy: 1 passes using unittest discovery.
- Canonical incident-memory targeted check passes with no errors or stale/unregistered source aliases.
- Firstmate index and immutable tree each retain 25 flags while explicit mode produces 84 exact JSON records across 23 files; normal mode omits records.
- No detection rule, reviewed approval, hook, commit or push was changed by this task.
- Source command: python3 /home/kevin/linux-config/scripts/executable_privacy-gate check --show-values --repo /home/kevin/coding/firstmate.
- Installed module activation is verified: the pre-change module matched HEAD exactly and both scanner and policy dependencies matched source. Fixed the installed/source filename lookup mismatch after an observed RED installed-layout regression. The installed /home/kevin/scripts/privacy-gate now returns 84 exact records and refusal 1. Existing Git hook snapshots remain separate and redacted.

## Continuation prompt and commit boundary

Cursor prompt: Review scripts/privacy_gate.py exact-value mode and the six new tests in tests/test_pre_commit_privacy_gate.py; preserve default redaction, indexed/tree/LFS provenance, check-only behavior and all unrelated dirty work.
Run the four privacy test files listed above, retain the two independently reproduced baseline failures in the handoff, and review the matching README, smoke checks, plan and incident-learning record together.
Suggested subject: feat(privacy-gate): disclose exact matches for local review.
No commit or push was performed in this gate-code task.

Final local installed-module bytes equal scripts/privacy_gate.py; unrelated dirty edits remain preserved.

## Readable output follow-up

The raw JSON-lines review was difficult to read in a terminal.
Default exact-value review will use compact human-readable blocks bounded by terminal width, with exact values continued across explicit indented lines when necessary.
Long context is omitted unless --details is requested.
--json will emit one pretty-printed JSON document without mixed prose, preserving full records for parsing and jq.
Detection and refusal behavior remain unchanged.

- [x] Observe all three human-width/JSON-document tests RED.
- [x] Implement formatter, adapt parser tests and update usage documentation.
- [x] Verify narrow-terminal output, full JSON parity and installed command.

Follow-up evidence: three new tests passed after observed RED; final gate suite 69 tests, 67 pass and the same two independently reproduced baseline fixture/hash failures.
Real PTYs at 48 and 80 columns verified output widths of at most 48 and 59 respectively; no emitted line exceeded terminal width.
Installed pretty JSON parsed as one document with 25 flags and all 84 exact records; human reports saved privately at /tmp/privacy-readable-48.log and /tmp/privacy-readable-80.log.
Full context is available through --details or --json; long exact fields continue on explicitly indented lines rather than overflowing.
Installed source module equals the tracked source; no scanner policy, approval, hook, commit or push changed.
