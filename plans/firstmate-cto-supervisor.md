# Master CTO control session

> Superseded on 2026-11-11: Kevin chose native Firstmate with Codex. The wrapper,
> custom prompts and wrapper tests have been retired. This plan retains historical
> evidence, not current launch or recovery instructions. See
> [native usage](../docs/firstmate.md) and [retirement plan](retire-firstmate-cto.md).

Provide one conversational tmux entry point for directing existing Firstmate
coordinators, inspecting workers, and assigning bounded AFK runs. Preserve native
ownership, keep recoverable goals moving using recorded assumptions, and require
verified commits for completed features.

## Outcome and scope

The user first requested a reusable brief, then expanded the request to a master
tmux chat controlling the current Firstmate and accepting future four-hour,
24-hour or other explicit durations. Automatic continuation after recoverable
stops and best-effort decisions are requested; human pauses and run bounds remain.

Deliverables are `scripts/executable_firstmate-cto`, its focused tests, the master
and inner CTO prompts, usage guide, README link and smoke checks. The live
`cto-master` session has `cto` chat and read-only `fleet` windows. Private routes
are under the user's external state directory, never committed. The master routes
to exact existing coordinator threads without taking their locks or wake queues.
The live Fleet window replaces the initially considered HTML overview.

No product code, model/effort, hook trust, permission defaults, existing deadline,
worker ownership or process-restart policy is changed. Opening the control room
does not start a fresh 24-hour task. No project commit or push is performed here.

## Decisions and boundaries

- Keep one Firstmate owner per home and one writer per branch/checkout. The
  current primary has no secondmate parent; use its verified conversation route.
- Native crew state may report unknown even when pane/thread evidence shows
  activity. Historical status events are not current state or proof of death.
- Ordinary fm-send text uses the inbox; slash/skill submissions use its separate
  typed plane. Exit 3 requires inspection before resend. Goal state and owner
  acknowledgment must be read back after native submissions.
- Auto-resume covers recoverable operational stops, not explicit human holds,
  deadlines, exhausted budgets or unavailable authority. Restart and Git push
  are separate permissions. Deferred criteria remain incomplete.
- The master accepts a task/duration, computes and reads back an absolute local
  deadline, persists its mandate, and routes it through the owner. Parallel UI
  workers require separate owned Chrome automation sessions/pages.
- Preserve the actual Codex executable and configured model/permissions; avoid
  the separate Graphiti-starting wrapper. Global hook trust stays unchanged.
- Routes use a validated schema and atomic private writes. Same-name foreign
  tmux sessions are refused; owned partial starts restore only missing Fleet.

## Checklist

- [x] Capture initial Git status; read relevant instructions and skills.
- [x] Map native Firstmate/Codex contracts and verify current coordinator identity.
- [x] Observe defining launcher RED, implement, and run focused GREEN.
- [x] Add real isolated tmux RED/GREEN after live targeting exposed a fake-test gap.
- [x] Author both CTO prompts, docs, README link and smoke checks.
- [x] Register private route; launch chat; restore Fleet; prove idempotent reuse.
- [x] Run refresh-config and verify installed source identity and command use.
- [x] Review contracts, preserve dirty work and record incident learning.
- [x] Send the new master return route once through native conversation routing.
- [x] Observe owner acknowledgment of the master return route.
- [ ] Observe a naturally recoverable native goal stop/resume under this mandate.

The final item remains live adoption evidence, not fixture-proven functionality.
Do not interrupt a healthy worker to manufacture a recovery demonstration.

## Protected state and rollback

Initial branch: main. Pre-existing dirty paths: docs/smoke-tests.md; postmortem
sources.json and api-contracts-fixtures, artifact-verification,
browser-integrations, coinbase-history and execution-environments references;
fn-progress.fish; Vesktop settings; privacy approvals; fn-progress tests. An
untracked SSH diagnostic postmortem also predates this task. Preserve all of it.
Append only this task's smoke/learning entries to shared files. Nothing staged;
no setup commit/push requested. Suggested subject:
`feat(firstmate): add master CTO control session`.

Explicitly pause relevant goals through their owners before withdrawing an
active mandate. Detaching preserves running work. Closing Fleet only stops its
read-only view; exiting the CTO does not stop Firstmate. Never kill the session
as a cancellation shortcut. Revert only this task's source/doc additions.

## Automated verification

Test-agent evidence: initial intentional RED had 10 missing-implementation
failures and five negative cases passed; first GREEN had 15 passing. Installed
path/help cases raised this to 18. A real isolated tmux 3.4 server reproduced the
old set-option target failure; corrected stable-ID/colon targeting passed.

Final command: `FIRSTMATE_CTO_REAL_TMUX_TEST=1 python3 -B tests/test_firstmate_cto.py`.
All 23 passed, exit 0, including real tmux, partial recovery, foreign refusal,
config validation, quoting, unknown telemetry and output modes. Final review
added RED-to-GREEN cases for hostile inherited task overrides, route-count
capacity and serialized-byte capacity; existing config bytes survive refusal.
The final run took 10.925 seconds. No product suites were run by this task.

`git diff --check` passed. Local Markdown links across both prompts, guide and
plan passed. `bash scripts/executable_readme-recruiter-sync --plain
/home/kevin/linux-config` returned pass_no_change, exit 0. Targeted postmortem
checks passed for both repository incidents and the private master incident.

## Live evidence

- Initial sandbox tmux read was denied; approved scoped host reads succeeded.
  Native read_thread independently verified the registered coordinator active.
- Configure/check/status JSON exited 0. Four worker records and actual Git HEADs
  were returned; inaccessible runtime telemetry remained unknown.
- First start created the intended chat but failed its marker due command-specific
  tmux target grammar. Exact session identity was verified before repairing its
  marker. Fixed start restored Fleet; repeated start reused the same chat.
- Window listing showed exactly cto and fleet, one pane each. Fleet capture showed
  successive snapshots about 20 seconds apart. No worker restarted or duplicated.
- Master read both briefs, inspected the registered coordinator, saved a private
  fleet report and sent one return-route request. The coordinator acknowledged
  ownership, return route and existing limits in a correlated private reply;
  the master read it and sent receipt. The native outgoing callback was
  unavailable, so this verified fallback is file readback, not a claim that
  coordinator-to-master native push notifications work.
- A hook review menu was inspected and closed without changing any hook trust.
- Required refresh-config completed: preserve local drift, apply reviewed files,
  regenerate shortcuts and source abbreviations. Installed firstmate-cto was
  executable, on PATH and byte-identical to source at that checkpoint; its check
  and idempotent start passed. Final source refresh and targeted Fleet reload
  also exited 0. Installed/source bytes matched, and live human output used local
  readable timestamps and compact ages. The final snapshot observed a newer
  worker HEAD and its historical next-feature event without claiming remote
  delivery solely from that event.

## Manual verification and limitations

From a normal host terminal, no sudo: run firstmate-cto status, start, then
attach. Expect fleet evidence, safe reuse, and CTO chat. Use Ctrl+Space then w to
switch windows. Verify the scope/deadline, native goal readback, acknowledgment
and one writer per checkout before calling a newly timed mandate active.

For a completed feature, verify gates, scoped commit SHA and remote ref when
pushing is authorized. On a naturally recoverable stop, verify native resume
acts on the same intended goal. A 24-hour endurance run and end-to-end auto-resume
were not performed here. Wrapped copy/paste in the user's rendered TUI was not
observed; no renderer setting was changed. Product logs quoted by the master are
attributed to their owner, not claimed as checks run by this setup task.

## Review and learning

Independent review found an overbroad inbox-delivery statement and stale plan
scope; both were corrected. Ownership, authority, recorded assumptions,
checkpoint rules, browser ownership policy and unknown-state handling were
source-verified. The tmux bug has a real regression and a canonical reviewed
finding. See the [startup incident](../docs/postmortem/2026-11-05-firstmate-cto-startup.md)
and [inspection incident](../docs/postmortem/2026-11-05-firstmate-tmux-inspection.md).
The private master's TextEncoder probe was reviewed as a no-new-rule case after
bounded recovery; its source remains private. Keep raw fleet records out of Git.

Final code review found and repaired two boundary gaps: native crew-state paths
are now bound explicitly to the selected task, and configure enforces route and
serialized-byte limits before writing. Defining regressions preserve old config
on refusal and allow updating existing routes at capacity. The source/live
formatting reload is limited to the owned read-only Fleet pane; a transient
foreground-shell name is not used as its ownership proof.
The final reviewer verified both corrected boundaries with no remaining
incorrect claims. Automatic live-resume/endurance evidence remains unperformed.

## Existing-run direction follow-up

On November 5, the user explicitly asked the master to direct the live drawing
session shown in their screenshot. This is an ongoing mandate under the existing
November 6, 10:00 America/Toronto deadline, not a new duration or a new worker.
The master prompt, guide and smoke check now make inherited run bounds explicit.

- [x] Verify the registered coordinator and active drawing-tools worker.
- [x] Deliver the mandate once to the existing master with a correlation ID.
- [x] Verify the master's native goal, owner acknowledgment and next checkpoint.

Fresh installed CLI status exited 0 and observed worker HEAD `5037899b279a`.
The master created and read back its native supervision goal as active at 00:19
UTC, saved its private run contract and goal evidence, and sent decision D-001
once. At 00:20:36 UTC the owner's native thread explicitly acknowledged the
master's direction and undertook to verify the worker goal and return correlated
status. The next checkpoint is the in-flight trend-tool validation and resulting
verified feature commit/ref, followed by the remaining suite. Master continues
its bounded supervision independently of this setup thread.

Root read the master's private `control/goal-readback.json` and
`control/plans/drawing-night-supervision.md` under the external CTO state root;
these contain the exact inherited deadline, owner and sole-writer authority.
No worker was restarted or duplicated. Native worker goal readback, a naturally
recoverable resume and deadline/endurance behavior remain adoption checks; do not
claim them from the master's activation. Existing feature results predate this
mandate and are not attributed to it.

Fresh checks: installed idempotent start passed, README gate returned
`pass_no_change`, `git diff --check` passed, targeted incident-learning check
passed, and required refresh-config completed. A separate review verified all
three new contract claims with no concrete problems. The launcher code and its
previously passing 23-test result are unchanged; the suite was not rerun for this
documentation/activation follow-up. No setup commit or push was performed.

### Supervision incident review

The active master later reported a malformed JavaScript native-wait call, with
recovery by restoring its previously working literal request. Root read the full
private `2026-11-06-master-wait-syntax.md` report and verified hash
`4598d4cb7792bdb5881cfeb81f243fafb81be8f0f25baa898d2fee3cf5bf0254`.
Canonical lookup found no applicable new rule; the ledger records an explicit
no-new-learning review. The report's evidence establishes only bounded native
wait/readback recovery, not product acceptance or worker goal resumption. Private
report bytes remain external and unchanged. Targeted coverage and refresh are
verified: the targeted check exited 0 with no changed/new/unregistered sources
or errors, refresh-config completed, the README gate returned `pass_no_change`,
and `git diff --check` passed. No product checks were rerun for ledger metadata.

## Operator guide follow-up

The user requested a practical guide to the `cto-master` screen in their
screenshot. Extend the existing usage guide with a screen legend, verified tmux
keys, everyday CTO chat examples, pause/resume and deadline instructions, and
troubleshooting. Update the existing smoke checklist; keep the launcher unchanged.

- [x] Capture current dirty state and read the existing guide and command source.
- [x] Verify effective tmux navigation keys and installed launcher commands.
- [x] Update the guide and related smoke checks with practical operator examples.
- [x] Check documentation against the live read-only controls and record limits.

The current screenshot's model label is descriptive, not a request to change
model/effort. Documentation examples are instructions for the user to choose;
writing the guide does not dispatch them into an active run.

Fresh operator-guide verification: installed `firstmate-cto --plain check` and
`--plain status` exited 0; source `--help` matches the documented commands. Scoped
host tmux reads all exited 0 and confirmed Ctrl+Space, window 0/1 selection, w/s
choosers, Alt+N/P navigation, Alt+D detach, Alt+C copy mode and Escape/q cancellation.
The old Ctrl+B instructions were corrected in the guide and this plan. The guide
now begins with the exact screenshot legend, shortcuts and practical chat examples,
followed by existing-run direction, new timed runs and troubleshooting.

Local Markdown links/anchors and `git diff --check` passed; README gate returned
`pass_no_change`. Independent review found one stale positional word that was
already corrected during review; fresh readback confirms it is gone. Launcher
code and its previous 23-test result are unchanged, so no suite rerun was needed.
Keyboard actions and pause/resume messages were not exercised against the live
run; wrapped selection/paste in the user's terminal remains unobserved.

Incident bookkeeping: the rejected guide-patch attempt was corrected with narrow
valid edits and registered as no new learning. The existing socket-inspection
report records the same known boundary and approved workaround. The master's
private status-patch report was also reviewed/registered, without changing its
external bytes. All three targeted learning checks passed with no errors or
unregistered sources. Configuration refresh completed successfully. No commit or
push was requested or performed for the operator-guide update.

## Drawing incident learning handoff

The active CTO requested canonical registration of the worker's drawing-input
report at hash `32a400ebfc51fcb31f208d7d7284cc11a9d0f57e5728c04c60348efe1cc26603`.
Root read the complete report and searched existing guidance for touch/hit
ownership, numeric form boundaries and fractional chart projection. The matches
did not cover the inspected fractional-index library behavior. Record that narrow
new API finding; earlier input episodes remain documented in the source report.

- [x] Verify the report bytes and inspect the installed library implementation.
- [x] Confirm interpolation in committed worker source, not only its dirty file.
- [x] Add reciprocal source/finding entries and matching API reference guidance.
- [x] Verify targeted coverage, refresh and send the CTO a receipt.

Evidence: installed 5.2.1 indexToCoordinate rejects noninteger indices with zero;
logicalToCoordinate delegates to it. `git show 2a3579c:src/components/DrawingEditor.ts`
already contains anchor/index interpolation. An initial mapping report inferred
uncommitted status from a dirty file; direct committed-source inspection corrected
that inference. Saved product gate results are attributed to the source report;
this ledger review reruns no product tests or browser work.

Targeted coverage exited 0 for the exact report hash with no errors or changed,
new or unregistered sources. Lookup `fractional logicalToCoordinate` now returns
`local-chart-fractional-index-projection` first. Whitespace check passed, README
gate returned `pass_no_change`, and refresh-config completed. The review changes
only canonical guidance/metadata and this plan; no product/report edits, commits,
pushes or live steering were performed. The CTO receives the exact reviewed hash
and finding ID; later report bytes require a fresh review.

### Remaining product-report inventory

The CTO supplied the bounded three-report product inventory through checkpoint8.
The drawing-input source is already registered. Read both omitted product reports
in full: the worker-sandbox report has advanced beyond the inventory to hash
`daaae5776639d733f689657585a94a7e4684f67bf532ce10e9a45ff8e098b3fb`;
hidden-price-axis remains `33ed1f20e467aaf486e3b3c8acbed395099081fe16126ed62a2266c2043aed63`.
The separate private cache environment report is excluded from this inventory;
no helper-discovery exclusion is bypassed.

- [x] Read current report contents and compare existing environment/API guidance.
- [x] Verify committed pane-size code and the zero-time-axis-width test fixture.
- [x] Register the narrow local-cache workaround and hidden-axis input-bound fix.
- [x] Check all three current product aliases, refresh and return per-report hashes.

Existing sandbox approval and browser-fixture guidance covers the broader setup
episodes. New learning is limited to task-local writable Vite caches/dependency
links and the pane-size versus hidden time-scale input boundary. Product/browser
tests are report-attributed and are not rerun by this metadata review.

A freshness guard caught another sandbox-report update before registration. Review
of the committed-to-current diff found a new commit-message-formatting note;
current reviewed hash is now
`990849d0aa2f8424aaa61f780e5d62d8778676da05b0fdfd15cc9780ea5f0b02`.
The guarded stale attempt made no ledger/reference edits. Registered findings:
`local-worktree-writable-vite-cache` and `local-chart-hidden-axis-pane-bounds`.

Fresh targeted checks for all three product reports exited 0, with no errors,
changed/new/unregistered sources: input `32a400ebfc51...`, sandbox `990849d0aa2f...`,
hidden-axis `33ed1f20e467...`. README gate and whitespace checks passed;
refresh-config completed. No product/report bytes, commits, pushes or fleet
controls were changed. Later report edits require a fresh review of their bytes.

### C11 stable batch and transport fallback

The CTO supplied `canonical-batch-c11.json` pinned to
`68c5bd6b0fba2c75abd949c5faf0d9254867e415`. Review of the committed diff preserves
the existing sandbox workaround finding; type-narrowing, source-path, generated
edit and commit-format notes add no new generalized rule.

- [x] Update sandbox source/support links to current reviewed hash
  `c8beae6ac93aad9201f3d805fd5b924e0f808e8c597cbf08c3c4ec1d49856a19`; targeted check 0.
- [x] Verify unchanged hidden-axis hash `33ed1f20e467...`; targeted check 0.
- [x] Review the next stable input report (closed by C14 below): C11 `1601e96a326f...` differed
  from the C11 `921ca3f36d5c...` snapshot; targeted check 1 reports changed only.
  Preserve the earlier exact-byte review instead of promoting unseen current bytes.
- [x] Record the unavailable native title/reply transport without restarting or
  reconfiguring anything; its targeted incident-learning check passed.
- [x] Run whitespace/README checks and required refresh-config successfully.
- [x] Write/read back a correlated private receipt for the CTO to pull.
- [x] Observe the CTO's receipt acknowledgment; native push delivery is unavailable.

Receipt: external control file `canonical-review-c11-01a1ade4.json`, SHA-256
`294c9ee26c2689cfb26bace1e3a7fc5f98edbf03d870bd333690bc88b36914c5`.
It records exact per-report outcomes and the pending input revision. Availability
does not establish owner receipt. No product/report edits, tests, commits, pushes
or live steering were performed. The excluded private cache report stays excluded.

The master confirmed reading the entire receipt at 02:04:42 UTC. Root then read
`canonical-c11-master-checks.json`, whose newer 02:05:35 snapshot reports input
`1601e96a326f...` and sandbox `d5d3258a2496...` changed-only, with hidden-axis still
passing. The earlier exact-byte C11 results remain historical evidence; both
changed sources are queued for the next stable batch without mid-gate review.
Receipt acknowledgment is established by pull/readback, not repaired native push.

### C12 stable batch

Read `canonical-batch-c12.json` at commit
`8090200fdde314d353d4632d41c56d041c64ab0f`, the committed report diffs and the finalized
master reporting incident. Updated sandbox source/support links to
`29db2b081c151c75292a84bc0dd35e8d353aab109bc6d4c6f4b5f977469b7b88`.
The path/inhibitor notes use existing guidance. Registered the master's finalized
`762d6605ac81...` incident with explicit no new rule: dependent claims must inspect
actual returned evidence. Raw evidence and source report bytes remain intact.

The input source advanced from batch `d1682c87fc07...` to current
`f503a55461aa6ea44aa65c5269f2f75b26c90b70e944a3e09aa4fbac2c0904e6`
before registration; its earlier exact-byte record is preserved and current bytes
remain pending. No further mid-gate chase was attempted.

Candidate learning for the next stable input review: C10-F1 normalizes volume
before pixel multiplication and rejects nonfinite final path/label coordinates.
Independent committed-source inspection at 8090200 found `src/drawingVolume.ts`
lines 60/68-80 and extreme-value regressions in `src/drawingVolume.test.ts`
lines 84-98. Direct arithmetic check: `40*1e308/1e308` is Infinity, while
`40*(1e308/1e308)` is 40. These are automated/code boundaries; the report's native
market-candle checks do not establish an extreme-volume browser dataset. Existing
lookup found no cause-specific rule. Do not attach this candidate to a source hash
that predates its evidence or promote unseen newer report bytes.

Fresh targeted outcomes: input 1 (changed only), sandbox 0, hidden-axis 0,
master incident 0. Whitespace check and README gate passed. Product tests and
browser checks were not rerun. A correlated C12 receipt follows the established
private pull/readback route; acknowledgment remains separate from availability.

Refresh-config completed. Private `canonical-review-c12-01a1ade4.json` was written
and read back successfully. It records the four exact targeted outcomes and
pending input revision. The master acknowledged the complete receipt at 02:19:31
UTC, preserving those exact-time observations; it independently rechecked only
the fourth master incident, with exit 0 at its unchanged hash. C12 delivery is
confirmed by pull/readback. Input awaits the next stable batch. No native
reply retry, product/report edit, commit or push was performed.

### C14 batch and restart recovery

The server interrupted this batch before any C14 ledger write. Recovery checked
current records and receipt absence before resuming; native thread tools are no
longer in the available catalog, so retain the private pull/readback route.
Read complete appended report changes against the earlier reviewed versions.

- [x] Register current input `9a4cc51900eac34c33b01e6d5479575a80323c9c7d16d07ef8071bad10984415`.
- [x] Register current sandbox `feabe0b80cbd7e5e0b384fe942f8177209c8937881936706d53b972fddcbbd72`.
- [x] Preserve unchanged hidden-axis `33ed1f20e467...`.
- [x] Add `local-volume-profile-normalization-order` with code-only evidence scope.
- [x] Run targeted coverage, refresh and publish the correlated C14 receipt.
- [x] Observe owner acknowledgment separately from receipt availability.

The earlier C10-F1 candidate is now supported by a reviewed current source.
The new finding covers normalization before histogram/value-area multiplication
and finite final geometry. C13/C14 independent acceptance and extreme-value native
browser coverage are explicitly not inferred. Sandbox fixture response identity
and test-only ES2023 notes preserve existing validation/configuration boundaries.

A temporary metadata selector matched nested findings fields; its uniqueness
guard stopped before canonical writes. Readback proved earlier records unchanged.
The corrected line-anchored selector and guarded update passed. The incident is
reviewed as no new rule; product/report files and live agents were untouched.

Fresh checks passed for all three exact product hashes and the ledger-marker
incident, each exit 0 with no errors/changed/new/unregistered sources. The new
normalization finding is the first lookup match by its ID. Whitespace and README
checks passed, and refresh-config completed. Private C14 receipt was written and
read back at `canonical-review-c14-01a1ade4.json`; owner acknowledgment remains
pending. Native thread tools are absent after recovery; no delivery was invented.
No product tests, browser work, commits, pushes or live steering were performed.

The input source now supports both fractional-index and normalization findings.
Future hash updates must move both support links and update their shared API
reference file once per old hash, preserving unrelated reference edits.

The master acknowledged the complete C14 receipt at 02:42:33 UTC, identifying its
02:41:25 generation time and the earlier pre-refresh check observations. It
confirmed the three exact source outcomes and code-scope normalization lesson
without claiming fresh product checks or permanent coverage. C14 delivery is
confirmed by private pull/readback; later drift waits for another stable batch.

After recovery the native title tool reappeared, and a fresh self-title update
succeeded. This is scoped title-endpoint evidence; cross-thread native delivery
was not retested. The living transport incident and reviewed source hash were
updated to retain that distinction.

### C15 inhibitor delta

Read the C15 current sandbox-report delta. ES2022-compatible copied-array reverse
and final test/build/native results remain source-attributed. The new inhibitor
section records two inventory/process checks showing the supplied guard absent
before deadline, with owner diagnosis still open; no cause or recovery authority
is established by that handoff.

- [x] Review current `7e8bc6b2c4f63ab6bffec5237cda7202d8671b0189bfd307fb18980a53cf99bc`.
- [x] Preserve cache-workaround support and add the distinct unresolved inhibitor finding.
- [x] Run targeted checks, refresh and return a correlated C15 receipt.
- [x] Observe receipt acknowledgment separately from issue recovery.

`local-supplied-night-inhibitor-missing` is unresolved with no verified recovery;
registration cannot authorize replacing a guard, resuming a worker, changing
processes or extending the deadline. Canonical lookup found no cause-specific
inhibitor remedy; general DBus fixture and systemd install findings do not diagnose
this absence. Input and hidden-axis source checks are independent of the open
operational issue. No product/report edits or fleet control are in scope here.

Fresh targeted checks passed for all three exact product versions, with no errors,
changed/new/unregistered sources. README and whitespace checks passed; refresh
completed. Private `canonical-review-c15-01a1ade4.json` was written/read back
(SHA-256 `20f4923c75fd5ccbbd42df81a9fc681f86746507d75b4e984c58703f6420190b`).
The recovered native message route accepted the receipt notification for the
exact master thread. Owner readback remains pending; this does not establish
inhibitor recovery, worker resumption or new process authority.

The master acknowledged the full C15 receipt at 02:57:27 UTC (generated 02:56:49),
retaining the three exact source observations and unresolved inhibitor finding.
It reports a separate guard-only approval question pending user response, with
no approval or fleet action granted by canonical work. Delivery is confirmed;
inhibitor recovery and worker resumption remain unverified here.

## November 11 chat access follow-up

Live cto-master had fish and Fleet with no CTO window. The explicit chat recovery
command, tests and picker activation are recorded in
[firstmate-cto-chat-recovery.md](firstmate-cto-chat-recovery.md). Use chat to choose
the saved conversation; attaching alone still connects to the current window.
This does not establish renewed supervision or change the earlier run's mandate.
