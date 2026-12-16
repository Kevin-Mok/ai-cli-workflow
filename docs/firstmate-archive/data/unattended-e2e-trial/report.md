# Unattended trial implementation

Initial isolation: physical working directory and Git top-level match the disposable task worktree.
Initial git status was empty.
Branch created: fm/unattended-e2e-trial.
Rebase onto origin/main bf05a4fc reported already up to date.
Defining public-interface RED: tests/fm-unattended-trial.test.sh exits 1 because the external committed-code oracle does not exist; complete output in red.log.
No paid live trial will run in this implementation session.

## Retrieval diagnostic

A guessed installed ponytail path was absent; read the catalog-declared plugin path instead.
Postmortem lookup `missing skill file cat no such file` returned `local-discover-paths-before-reads`; applicable to optional reads, no runtime defect.
Optional .codex/config.toml and steering-inbox absence are expected discovery outcomes.
No installed memory was edited.

Progress regression RED: timeout/action-needed fixture lacked elapsed updates during setup; preserved output in the first green-failures log at the time of the run.
Minimal GREEN added one owned Python progress process spanning setup, observation and shutdown; its PID is killed and waited before result delivery.
Both models now request --approve-for-me; no approval/sandbox bypass is requested by this runner or its lab-local worker config.

README gate inspected references/readme-contract.md, README.md and the new CLI help.
In-scope result: update_in_same_change (one concise trial/docs pointer).
Existing README lacks the dotfiles-oriented Tech Stack And Why Chosen hierarchy; left as an out-of-scope warning per steering message 002, without remodeling this public project's README.

## Final implementation evidence

- Current-status RED: current-status-red.log shows historical done incorrectly returning success before the status guard; GREEN requires current done before and after verification.
- Repeated-stop RED: stop-retention-red.log shows the old manifest hash replaced by an empty-list hash; GREEN preserves the identity list byte-for-byte.
- Pre-allocation fence RED: pane-isolation-red.log shows bare Treehouse receiving only `status`; GREEN receives `--root <run>/treehouse status` even after TREEHOUSE_ROOT is unset.
- Final focused runner: final-checks.log, exit 0, six deterministic checks passed, one explicitly gated paid-live skip.
- Relevant legacy lab runner: broad-checks.log, exit 0; readiness and up-mate skipped beside the live host default tmux server, three portable isolation checks passed, private-/tmp decoy subcase skipped.
- Required lint: final-lint.log, exit 0 with ShellCheck 0.11.0 and actionlint 1.7.12 from task-private tools; three workflows valid.
- Documentation audience check: 144 surfaces / 1196 local links; staged whitespace check clean.
- Public CLI help inspected with all model, effort, deadline, output and result-path information.
- No paid model call, publication, push, merge, host-pool mutation, or global configuration/auth/trust edit was performed during implementation.

## Primary-owned live trial

Run from the task worktree after the local commit exists, without steering the agents:

bash bin/fm-live-lab.sh trial --live --model gpt-6.1-sol --effort high --worker-model gpt-6.1-sol --worker-effort low --timeout 1200 /home/kevin/coding/firstmate/data/unattended-e2e-trial/live-first

The installed Codex catalog advertises gpt-6.1-sol with high and low efforts.
The live-first root has not been created by this worker.
The result will be /home/kevin/coding/firstmate/data/unattended-e2e-trial/live-first/result.json, with retained logs/, verification.json (if verification reached), home/, treehouse/, source-commit and seed-commit alongside it.
A nonzero or non-PASS outcome is an experiment failure to retain, not a reason to steer or repair the measured run.

## Canonical postmortem learning follow-up

Task-private incident: docs/postmortem/2026-11-06-trial-validation-tools.md.
Read-only targeted check recorded SHA-256 e281f37ed232dabe874a8a7a287a4ebd3efa4ececbce11a6d7d59c538c9834b2 and exit 1 solely for a new, unregistered report.
No new engineering lesson is proposed: the existing pinned installers resolved the documented missing-tool prerequisite.
The canonical ledger/hash review at /home/kevin/linux-config/dot_agents/skills/postmortem-memory/ remains for Firstmate; writing there exceeds this worker's exact scope.
Installed memory stayed read-only.

## Local delivery

Commit: 235b8b5546828e682137e139f55ecca037215326.
Subject: feat: add unattended Codex Firstmate trial.
Branch: fm/unattended-e2e-trial (shared local ref exactly matches HEAD).
Base / parent: bf05a4fcd69b8bb27f261177eac4abb57f98aa1b (origin/main).
Worktree: /home/kevin/coding/chartclutch/.worktrees/drawing-night-pool/.treehouse/firstmate-7bab20/1/firstmate.
Post-commit git status --short is empty.
The commit includes all eleven intended source/test/doc/plan files and no pre-existing root operator material.
No push, publication, merge, paid live invocation, or background task remains owned by this worker.

## Primary bootstrap follow-up

The first parent-owned live bootstrap against 235b8b5546828e682137e139f55ecca037215326 reached Codex 0.167.0's `Trust this folder?` screen before model execution.
The parent stopped that run after 261 seconds; retained result was FAIL, stopped=true, with no assignment/worker handoff.
This is interrupted startup evidence, not an autonomous arithmetic-task verdict.
This worker read only the named pane capture and the parent's existing living report; no live-first artifact was modified.
The parent-owned incident report is `/home/kevin/coding/firstmate/docs/postmortem/2026-11-06-trial-primary-folder-trust.md`.
Lookup query `Codex exec primary folder trust interactive bootstrap` returned no directly applicable folder-trust remedy; other launcher/exec-metadata findings do not establish this fix.
The causal separation is already established by the captured trust screen and absence of any model/worker turn; broad competing-cause investigation is unnecessary for the explicitly scoped bootstrap change.
Installed `codex exec --help` advertises noninteractive execution, --approve-for-me, --disable, --add-dir, -C, --model, and -c.
The primary will call the captured installed executable directly with exec, avoiding the TUI-only forwarding flags while preserving normal config, authentication, approval review, sandbox, and disabled hooks.
The worker's existing TUI forwarding wrapper remains unchanged.
No model prompt will be submitted by this worker.

### Bootstrap follow-up verification

- RED: bootstrap-red.log, runner exit 1, expected `exec` but observed `--no-alt-screen` as the primary's first argument.
- GREEN: bootstrap-checks.log, runner exit 0; six deterministic checks passed, including exact primary exec argv, normal review/hooks/directories/model/effort, and rejection of TUI/config/approval bypass flags.
- The same run covered the existing lab scripts: readiness and up-mate skipped beside the live default tmux server; portable isolation checks passed and the private-/tmp decoy subcase skipped.
- Pinned lint: bootstrap-lint.log, exit 0, ShellCheck 0.11.0 / actionlint 1.7.12; three workflow files valid.
- Documentation: bootstrap-audience.log, exit 0, 144 surfaces / 1196 local links; whitespace checks clean.
- README gate: existing trial/docs pointer and public CLI stay accurate; no follow-up README edit needed, and the pre-existing recruiter-layout warning remains outside the explicitly bounded scope.
- No new maintained prose surface was added, so the existing audience classifications remain sufficient.
- The parent reported canonical registration and targeted checks for the earlier validation-tools report complete; its previous pending-learning note is historical and resolved by that report.

Next parent-owned live command, from this task worktree after the new local commit:

bash bin/fm-live-lab.sh trial --live --model gpt-6.1-sol --effort high --worker-model gpt-6.1-sol --worker-effort low --timeout 1200 /home/kevin/coding/firstmate/data/unattended-e2e-trial/live-second

The new expected result path is data/unattended-e2e-trial/live-second/result.json in the supervising home, with the complete fresh evidence beside it.
This worker has neither created live-second nor submitted a model prompt.
The parent-owned living folder-trust incident report remains the chronology/learning owner and can be updated with this follow-up commit and the fresh live outcome.

### Bootstrap follow-up local delivery

New commit: 23cbf3abfee405e4db8ca8db42840f4b89ae744e.
Subject: fix: start trial primary with codex exec.
Parent: 235b8b5546828e682137e139f55ecca037215326; prior commit was not amended.
Shared local branch fm/unattended-e2e-trial exactly matches the new HEAD.
Post-commit git status --short is empty; origin/main and current local main remain ancestors.
The four-file commit contains only the primary bootstrap change, public regression, operator guide, and matching plan update.
No model prompt, push, publication, merge, or live-first write was performed; live-second does not yet exist.

## Invocation-only trust and config preservation follow-up

The parent-owned live-second run completed without steering: the exec supervisor accepted its assignment, created the task/brief, and launched a distinct Codex worker under the private Treehouse root.
The worker stopped at the generated arithmetic repository's folder-trust gate; the supervisor refused to persist trust and exited blocked.
The runner returned FAIL after 87 seconds with stopped=true and no commit.
This worker has not changed either retained failed run.
The parent's exact reconstruction corrected the initial diagnosis: only the generated primary-home trust section was persisted to user config; medium effort already belonged to the baseline.
The parent restored only that section under an exact-baseline/concurrency guard and reported byte-identical baseline restoration.
This worker does not restore or edit user configuration.

Authorized correction: runtime inline TOML maps contain only the exact generated primary home (exec invocation) or exact original generated arithmetic repository (worker forwarding invocation).
Normal configuration/rules, review, sandbox and hook-disable settings remain in force.
A before/after hash-only guard must invalidate any otherwise accepted result if the selected user's Codex config bytes changed or cannot be checked; no auth or config contents enter artifacts.
The public regression uses a disposable fixture CODEX_HOME and run paths containing dots/spaces, never the operator's real config.
Lookup `Codex runtime projects trust config auto persist fingerprint` found benchmark host-context and MCP-override findings; host-context stripping is inapplicable, and the MCP finding supports preserving recursive-merge semantics rather than replacing normal configuration.
Neither finding establishes this trust remedy; the parent supplied exact installed 0.167.0 source/CLI validation and still requires a fresh live-third runtime check.

### Runtime trust/config guard verification

- RED: runtime-trust-red.log rejected absent primary/worker project maps.
- RED: config-guard-red.log showed simulated CLI persistence returning timeout (124) instead of a preservation failure.
- RED: config-unreadable-red.log pinned the previously empty unreadable fingerprint marker.
- GREEN: runtime-trust-checks.log, runner exit 0; six deterministic checks passed, one paid-live opt-in skip.
- Broader relevant checks: runtime-trust-broad-checks.log, runner exit 0; the existing readiness/up-mate default-socket skips and private-/tmp decoy limitation remain explicit.
- Pinned lint: runtime-trust-lint.log, exit 0, ShellCheck 0.11.0 and actionlint 1.7.12; all three workflows valid.
- Audience/links: runtime-trust-audience.log, exit 0, 144 surfaces / 1196 local links; whitespace checks clean.
- Captured public argv proves one exact quoted generated-path trust key per role, including dots/spaces, with normal approval review, disabled hooks, explicit model/effort, and lab add-dir preserved.
- The fixture calls the actual generated worker forwarding executable with a no-prompt --version request and disposable fake underlying CLI; it is not live PASS evidence.
- Config fixtures use an explicit disposable CODEX_HOME outside each lab run: existing, absent, mutated, and unreadable cases are covered; no operator config or authentication file is read/copied by these tests.
- Config evidence has exactly before_sha256 / after_sha256 / unchanged fields, containing only SHA-256 or absent/unreadable markers.
- A mutation or unreadable result overrides any prior outcome with FAIL/nonzero, preserves the changed fixture state without repair, and includes config_unchanged=false.
- README gate: the existing trial command and docs pointer remain accurate; no added README edit, and its previously reported recruiter-layout warning stays outside this focused scope.

Official OpenAI documentation fetched: https://learn.chatgpt.com/docs/config-file/config-advanced#one-off-overrides-from-the-cli establishes one-off CLI overrides and TOML value parsing; config path defaults are described on the same page.
The narrower trust-persistence counterfactual remains grounded in the parent's exact installed 0.167.0 source/CLI evidence and must be tested in the next real runtime.
The parent-owned living incident report remains the chronology/learning owner.

Next parent-owned run from this task worktree, once the new local commit exists:

bash bin/fm-live-lab.sh trial --live --model gpt-6.1-sol --effort high --worker-model gpt-6.1-sol --worker-effort low --timeout 1200 /home/kevin/coding/firstmate/data/unattended-e2e-trial/live-third

Expected result path: /home/kevin/coding/firstmate/data/unattended-e2e-trial/live-third/result.json.
Expected config evidence: /home/kevin/coding/firstmate/data/unattended-e2e-trial/live-third/config-fingerprints.json.
This worker has not created live-third, altered either failed run, written user config/trust/auth, or submitted a real Codex model prompt.

### Runtime trust/config guard local delivery

New commit: 82b11c48e86965c2bfd3419544ddd06d0361066b.
Subject: fix: scope trial trust and guard user config.
Parent: 23cbf3abfee405e4db8ca8db42840f4b89ae744e; both prior commits remain intact.
Shared local branch fm/unattended-e2e-trial exactly matches HEAD.
Post-commit git status --short is empty.
Independent main/origin-main ancestor checks each exited 0.
The five-file commit contains only runtime trust/config-guard source, public regressions, operator/smoke docs and matching plan.
No publication, merge, real model prompt, operator config/trust/auth write, or modification of failed live runs was performed.
The fresh live-third path does not yet exist; the supervising Firstmate owns that runtime verdict and final incident-learning update.

## Verified unattended completion record

Parent-reported run live-third at source 82b11c48e86965c2bfd3419544ddd06d0361066b exited 0 after 151 seconds, without steering or cancellation.
This worker read and cross-matched result.json, verification.json, config-fingerprints.json, trial.json, source-commit, seed-commit, supervisor handoff, worker metadata and final status.
Candidate 65f12533937707a69aee223b769f4d6e411ccfd4 and seed d653bc599b859aefbad34646b83f10ffeddd84d0 match the pinned verification and received handoff.
The actual saved settings are gpt-6.1-sol / medium for both primary and worker, and the public reproduction command records those settings.
The earlier high/low commands in this report were recommendations before the parent selected the actual live-run values, not the final run invocation.
Worker metadata reports codex, ship, local-only, yolo=off, gpt-6.1-sol, medium; its final status is done on the shared local worker branch.
The recorded primary PID 4153697 and worker PID 4183690 differ, and independent ps reads found both absent.
The result reports PASS, stopped=true, config_unchanged=true; the independent oracle reports verified=true and cases=10.
The recorded config hashes are equal; the parent additionally confirmed equality with the original pre-first-run baseline.
This worker did not rerun the oracle, code tests, model, or any lifecycle command during the docs-only completion record.

Public evidence belongs in docs/verification/runtime-backends.md#unattended-codex-delegation-trial, with a private-root placeholder rather than these local paths, hashes, process IDs, task IDs, or transcripts.
The operator guide gains only a concise evidence pointer and refresh instruction, and the plan records the matching completed milestone.
The supported evidence scope is instruction-driven codex exec supervision plus the real TUI worker on private tmux, with ordinary automatic approval review, exact generated-project runtime trust, and disabled hooks.
Native hook parking and other harness/backend combinations were not tested by this run.
The parent remains the canonical incident-learning owner and is finalizing that registration independently.

### Final documentation verification

- Added the version-scoped successful bounded-run record to the existing runtime-backends maintainer-verification owner, with exact medium/medium model settings and a new-root placeholder.
- Public output is limited to PASS/stopped/config_unchanged/elapsed=151, the ten-case oracle summary, matched handoff, distinct stopped roles, and explicit scope limitations.
- Fingerprint language is restricted to selected CODEX_HOME/config.toml bytes; it does not attest every user/system configuration or authentication file.
- The operator guide links the owner, and smoke-test wording makes the same measured boundary clear.
- Added one repo-specific lesson pointer in tasks/lessons.md and registered its maintainer-verification audience; no AGENTS instruction was added and no full trust contract/incident chronology was duplicated.
- Documentation audience/link check passed: 145 surfaces / 1201 local links; staged whitespace check passed.
- README gate: the existing trial command and guide pointer remain accurate; no new README edit required, and the previously reported layout warning remains outside this explicitly bounded scope.
- No code or model flags changed; no code tests, model prompt, oracle, or lifecycle run was repeated during this documentation-only task.
- Parent direct tool records own the first attempt's operator-stop attribution; its pane alone establishes the trust screen, not the cause of interruption.
- The successful recorded run establishes only one bounded exec-supervisor/TUI-worker fixture, not native Stop-hook parking, other harnesses/backends, or overnight reliability.

### Final documentation delivery

New docs-only commit: 297f40f90efb845bad2ed5e7e218e4bd50e6bf8b.
Subject: docs: record unattended Codex trial pass.
Parent: 82b11c48e86965c2bfd3419544ddd06d0361066b; prior implementation/fix commits remain intact.
Shared local branch fm/unattended-e2e-trial exactly matches HEAD, and post-commit git status --short is empty.
The six-file commit includes the verification owner, operator/smoke scope clarifications, lesson pointer, audience inventory, and matching plan.
Post-commit source/test/agent/README diff check exited 0, confirming no source or model flag change.
Independent main/origin-main ancestor checks each exited 0.
No code tests, model prompts, oracle runs, lifecycle operations, publication, or merge were performed in this docs-only stage.
All retained live artifacts remain in place; the successful bounded-run result is now recorded without broadening its measured guarantees.

## Operator quick-check clarification

Added a near-top Quick check section in docs/unattended-firstmate-trial.md in response to the request to explain how to check that the delivered trial works.
The guide distinguishes reading an already completed run's saved artifacts (no model call) from starting a fresh trial through the existing procedure.
Its three generic jq commands run from the recorded run directory and have explicit observable successful values for result, committed-code verification, and selected-config fingerprint equality.
The fresh-run pointer states that both agents remain unsteered until the final PASS/nonzero verdict.
This worker executed exactly those three read-only jq examples against live-third and observed PASS/stopped=true/config_unchanged=true; verified=true/cases=10; unchanged=true/hashes_match=true.
No source, scripts, options, services, model flags, or live model invocation changed.
The matching plan checklist is included in the same docs-only milestone.
Audience/link check: quick-check-doc-audience.log, exit 0, 145 surfaces / 1202 local links.
Whitespace checks passed.
README gate: existing trial/guide pointer remains accurate; no new README edit required, and the previously reported layout warning remains outside scope.

### Quick-check clarification delivery

Commit: 831b9f55bc8b01ce5e4df64589d9740445eee6ff.
Subject: docs: clarify unattended trial checks.
Parent: 297f40f90efb845bad2ed5e7e218e4bd50e6bf8b; no prior commit amended.
Only docs/unattended-firstmate-trial.md and the matching plan changed.
Shared local branch fm/unattended-e2e-trial exactly matches HEAD, and post-commit git status --short is empty.
Source/test/agent/README/inventory diff check exited 0.
No source change, new script/option/service, model invocation, publication, or merge occurred.
