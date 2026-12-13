# Night manual interventions

Make unattended runs identify human-only dependencies early, continue independent
work, and preserve every manual action for morning in the existing private note.
Update night, its morning consumer, and documentation; verify with a frozen
simulated scenario, catalog checks, and installed-source comparison.

## Context and scope

Authoritative sources: `dot_agents/skills/night/SKILL.md` and sibling
`morning/SKILL.md`; installed copies matched before editing. No nested policy.
Keep existing explicit invocation, authorization, retry cap, branch/push rules,
private-note treatment, and proof bar. No scheduler, new skill, actual overnight
run, commit, push, or permission expansion is requested. Descriptions unchanged.

Scope: those skills, catalog usage prose, README, smoke tests, admission cost
records, trim comparison/progress notes, and this plan. Existing dirty README and
smoke-test content is protected; add only isolated sections. All other initial
modifications and untracked files remain unrelated. Initial `git status --short`
was captured before edits.

## Decisions

- `NIGHT_NOTE.md` is the single durable list, avoiding a second handoff file.
- Stable IDs, dependencies, evidence, action/location, success check and resume
  step make each manual action usable after context loss.
- Human-only dependencies skip retries. Safe alternatives are allowed; hard
  safety rules and unverified integration/acceptance checks stay intact.
- Every open manual action appears in morning, separately from five decision
  questions. Resolved and suspected items remain distinguishable.
- Once independent scoped work is exhausted, checkpoint and report blocked.
- Use Default mode per active developer instruction; this file supplies the
  decision-complete plan without a separate approval pause.

## Checklist

- [x] Capture dirty state; read source, consumer, policy and related records.
- [x] Freeze lexical and size baselines and behavioral pressure scenario.
- [x] Observe baseline gap: no complete manual checklist, morning five-question
  cap can hide actions; local progress and retry rules already work.
- [x] Record refreshed PASS costs, implement skill and morning contract.
- [x] Update public usage and reusable Action/Expected smoke checks.
- [x] Run fresh skill scenarios, admissions/privacy checks, routing and size diff.
- [x] Attempt required refresh; activate only owned skills and compare source/live
  bytes after the existing MIME collision blocks full refresh.
- [x] Reconcile evidence, limits, final diff and handoff.

## Verification

Frozen scenario: overnight billing export with hosted MFA and human UI acceptance;
local work/fixtures remain possible; remote push auth blocked; same check reaches
three failures; morning has eight manual actions and six decisions. Require early
persistent intervention records, independent progress, safe caps, no fixture as
real proof, complete morning actions and explicit stop when fully dependent.
Also check no-manual-actions and resolved-workaround branches in GREEN.

Automated commands: `python3 -m unittest discover -s tests -p test_skill_admissions.py`;
`python3 -m unittest discover -s tests -p test_privacy_gate_sanitize.py`;
`scripts/trigger-eval --baseline /tmp/night-trigger-before.json --check`;
`scripts/sync-vetted-skills --check`; `scripts/trim-benchmark --check`.
Manual: apply the smoke scenarios in `docs/smoke-tests.md`; compare installed
night/morning bytes after activation. No actual MFA or paid/live service calls.

## Baseline evidence

- Source/installed night and morning identical (read-only mapping).
- Admission suite: 7 passed, exit 0. Logs `/tmp/night-baseline-checks-unittest.log`.
- Intentional pre-change catalog audit: exit 1, installed agents/claude
  `no-mistakes` entries absent from calibration (2 existing findings).
- Intentional pre-change size audit: exit 1, canonical AGENTS bytes/lines and
  total loaded bytes exceed existing caps (3 existing findings).
- Snapshots: `/tmp/night-trigger-before.json`, `/tmp/night-trim-before.json`.
  These expected baseline audit failures are not introduced by this task.

## Risks and rollback

Instruction compliance is probabilistic; simulated scenarios do not prove a full
unattended session. Do not claim deployment, authentication or UI acceptance from
fixtures. Keep private notes out of Git. Preserve unrelated dirty source and live
configuration during refresh; investigate the installed helper before running it.
Rollback only this session's hunks; never reset shared dirty files. No commits
requested; suggested subject: `feat(skills): preserve night manual actions`.

## Review and delivery

GREEN simulation and targeted activation completed. Keep this plan with the related change
if committed later. No model/context-cost savings claimed: descriptions remain
unchanged and the checklist adds on-demand instruction bytes.

## Admission review — PASS (2026-11-10)

Existing night and morning gain the requested complete manual-action contract;
no additional skill. Closest precedents: existing:morning, existing:night,
existing:context-handoff; generic continuity does not own unattended dependency
handling and morning presentation. Value2/uniqueness2 unchanged. Night:
description148B/37tokens, body12,643B/3,160.75tokens, weighted353.075,
score1.699356. Morning: description257B/64.25tokens, body1,600B/400tokens,
weighted104.25, score5.755396. UTF-8 bytes/4 estimates with unmeasured10%
body-loading assumption; neither measured usage nor savings. Both under300lines
and400description bytes. No private source/secret imports. Frozen intake-night
and intake-morning descriptions and invocation metadata unchanged. Global
pre-existing budget/catalog warnings do not change this scoped PASS.

## Final evidence and review

- Fresh-context GREEN scenario plus a fresh-source follow-up: PASS for preflight
  intervention capture, independent work, unchanged-auth retry suppression,
  same-check cap, all eight morning actions, evidence-based resolution, retained
  workaround validation, restart continuity, explicit None, and exhausted-work
  blocked handoff. Simulation only; no real overnight run or external services.
- `python3 -m unittest discover -s tests -p test_privacy_gate_sanitize.py`:
  8 tests passed, exit0; `/tmp/night-final-checks-privacy-gate-sanitize.log`.
- `scripts/trigger-eval --baseline /tmp/night-trigger-before.json --check`:
  46/51 unchanged, exit0; lexical proxy, not model routing accuracy.
- Final admission rerun:7/7 passed, exit0; complete output in
  `/tmp/night-final-checks-skill-admissions.log`. Interim stale costs from five
  concurrently edited skills were reconciled by their owner. Our initial added
  evidence exceeded the20,000B ledger budget; compacting only our entries and
  rounding our scores to6digits restored19,966B without weakening assertions.
  Night/morning costs match final source.
- Vetted inventory remains243entries with the same two missing no-mistakes
  records; trim retains the same three pre-existing AGENTS/loaded-budget findings.
  Descriptions unchanged; combined body growth3,678B/919.5 estimated tokens.
- `bash scripts/executable_readme-recruiter-sync`: exit0, pass_no_change, before
  concurrent changes to that helper's skill. README usage and smoke checks added.
- `git diff --check` for owned/shared documentation paths: exit0. Final manual
  review retains authorization, private note, evidence bar and retry limits.
- `fish --no-config -c 'set -p fish_function_path /home/kevin/linux-config/dot_config/fish/functions; refresh-config'`:
  exit1 from existing duplicate MIME targets. Exact-target chezmoi dry-run also
  stops on that collision. No source collision was removed or overwritten.
- Approved `python3 /tmp/activate-night-skills.py`: exit0; guarded direct copy
  of just the two installed skill files, refusing symlinks or local edits.
  Fresh byte comparisons pass; night244lines/morning35lines. No full-refresh
  success claim. Incident records and tracked learning accompany this change.

No commit or push performed. Active conversations may retain previously loaded
skill text; invoke the updated skills in a fresh turn/session. Remaining limits:
real overnight compliance is untested, full refresh needs separate MIME source
reconciliation, and repository-wide gates include unrelated findings.
