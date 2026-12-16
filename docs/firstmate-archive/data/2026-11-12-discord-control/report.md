# Discord transport checkpoint

The local transport is implemented and offline-tested, but delivery is blocked before commit and it is not a verified live Grok Bot replacement.

## Operational mode

Python standard-library Discord REST v10 transport, no model calls and no second supervisor.
Free-form owner messages, follow-ups, known-bot reply references, and exact decision text enter the existing primary's idempotent fm-inbox path.
Only the same primary handles them and records replies; the adapter does not execute directions or apply approvals.
Correlated queued/delivered/acted-on stages, redacted split replies, owner/guild/channel/thread checks, replay cursors, ambiguous-send retention, rate deadlines and opt-in changed-count pushes are implemented.
Task labels route through the primary, never directly to a worker inbox.
No forge query is made; PR checks remain unknown, never inferred green from old status.

## Real versus mocked evidence

All Discord service interactions are synthetic.
The tests run the real local fm-inbox note/drain/reply/receipts CLI in disposable homes.
22 Discord tests pass in the final direct run.
The latest combined runner passed all three subjects (Discord had 21 cases at that point, before the final known-bot-reply regression):
`bash bin/fm-test-run.sh tests/fm-discord.test.sh tests/fm-inbox.test.sh tests/fm-voice-relay.test.sh`
`bash bin/fm-lint.sh` passes ShellCheck 0.11.0 and actionlint 1.7.12, including the staged new shell test.
Explicit full ShellCheck of tests/fm-discord.test.sh, Python compilation, CLI help, scoped note ignore and staged diff whitespace checks pass.
The read-only real primary probe at 2026-11-13T03:31:05Z reported can_receive unknown, wake_consumer unknown/no-watcher, live harness true, posture present.
This observation neither proves nor repairs idle/detached wake-up.
The supported active-primary path consumes inbox wakes at normal checkpoints; no interrupt, resume process, or transcript splicing was introduced.
No actual Discord connection/send, owner/channel credential verification, real primary-to-Discord reply, or idle/ongoing-turn delivery proof occurred.

## Setup prerequisites

No dedicated Firstmate config/discord.json or default ~/.openclaw/openclaw.json exists.
OpenClaw 2026.3.11 is installed; its supported message/read/send commands and official docs were inspected without taking over a daemon or changing configuration.
A dedicated authorized bot token, verified owner/bot/guild/channel/optional thread IDs, private destination and correct permissions/Message Content configuration are still required.
NIGHT_NOTE.md is scoped gitignored and records the setup steps; bin/fm-discord.py setup/check are reusable local helpers.
Do not run live poll/serve until those prerequisites and authority are proven.

## Delivery blockers and warnings

The exact requested `python3 scripts/executable_privacy-gate check` exits 2: that script is absent from this branch base.
No gate replacement, waiver, sanitizer apply, hook/rule/manifest change or commit bypass was attempted.
The staged documentation checker correctly refuses three unclassified new prose paths: plans/discord-control.md, docs/smoke-tests.md and docs/postmortem/2026-11-13-discord-validation.md.
The task bans manifest changes, so documentation inventory registration remains for supported resolution by Firstmate.
The canonical postmortem helper check reports the incident as new/unregistered; the external ledger update is outside this worker's allowed write scope.
The README audit added the grounded transport pointer and retained existing product/setup order; an explicit stack-rationale section is a pre-existing contract warning, not expanded into unrelated restructuring.

## Branch and remaining work

Branch: fm/2026-11-12-discord-control.
HEAD and private origin/main both start at 138cf11a.
No commit, push, no-mistakes run, PR, CI result or merge exists for this task.
No pipeline-owned model argv exists to capture because no pipeline was launched.
The nine intended source/test/doc/plan files are staged and preserved, and NIGHT_NOTE.md is ignored.
No other branch, parked pipeline, live bot, shared configuration, unrelated dirty source or project was modified.
The definition-of-done commit checkpoint is not reached; this report is blocked, not done.
Suggested atomic commit after supported gate resolution: feat(discord): bridge owner conversation through primary inbox.
Then Firstmate can request same-worker no-mistakes invocation with the clarified captain intent, explicit Codex Sol medium backend, private target and yolo off.

## Resume prompt

Continue the staged Discord transport in this isolated branch; preserve all unrelated work and the pending privacy/documentation gates.
Read plans/discord-control.md and this report, obtain supported resolution for the missing exact privacy script and prohibited inventory mutation, then rerun the final focused checks and required privacy gate before committing all matching implementation and documentation.
Do not start a pipeline until the committed checkpoint is handed to Firstmate and Firstmate instructs the same worker to do so.
Keep Discord activation and idle-primary claims unverified until actual authorized runtime proof exists.

## Resolved administrative checks and bounded proof

Firstmate explicitly authorized the three prose inventory entries and supplied the existing unchanged installed privacy CLI.
The staged documentation checker passes 122 surfaces; the installed scanner passed the exact candidate tree without changing scanner rules, approvals or hooks.
A task-private helper uses the real adapter with a loopback-only mocked HTTP peer and an isolated transport journal; its disposable synthetic-home self-check passed two-part reply delivery and restart dedupe.
The actual-primary enqueue was rejected by automatic approval review before execution because it was treated as real steering requiring explicit user approval.
No actual-primary writes occurred; that exact operation is pending, with no retry or alternate binding authorized.
The concrete invocation and correlation are retained in primary-proof-invocation.md for Firstmate, and NIGHT_NOTE.md records the manual prerequisite.
These findings supersede the earlier missing-wrapper and inventory blocks, but do not establish actual-primary, idle/detached wake, or live Discord evidence.

## Committed implementation checkpoint

Commit: 117a9919a2a3477112c5e06fa57c142a3d265780
Tree: 7e64d605565cb241947024348bc85c3c619d0f6a
Subject: feat(discord): bridge owner conversation through primary inbox.
The actual committed tree exactly matches the passing installed-scanner receipt in implementation-privacy-receipt.txt.
`git status --porcelain` is empty; all ten intended files, including matching plan and audience inventory, are committed.
No push or pipeline was started; Firstmate owns the next same-worker no-mistakes instruction.
Prior 22-test and regression/lint results stand; this continuation changed documentation only.
Actual-primary approval, idle wake, and real Discord service proof remain pending.

## No-mistakes review gate

Run: 01M79HTNB4XKZP8JRBRAVY1N19; step review; status awaiting_approval.
Submitted HEAD remains 117a9919a2a3477112c5e06fa57c142a3d265780, branch pipeline-owned.
Full exact captain intent (599 bytes) includes conversational Grok Bot replacement and renewed commit-plan-push; SHA256 dcf8bb6d7851722e45dd25098d62655825a51a05ce5b8a6d9766405c0f60443f, with no-publish-intent.
The actual run-owned native Codex review argv proves gpt-6.1-sol with medium reasoning; argv JSON and telemetry are retained in this task directory.
R1 is ask-user; its exact emitted finding is in nm-01M79HTNB4XKZP8JRBRAVY1N19-findings.txt. AXI emitted no separate authority property.
R2 and R3 are auto-fix findings; none has been answered or fixed while the ask-user decision is pending.
No respond/approve/fix/skip, hand edit, commit, push, PR or merge was performed during this run.
Actual-primary proof is still pending explicit approval after automatic review rejection; no retry or live Discord call occurred.

## Review fix-round gate

Run 01M79HTNB4XKZP8JRBRAVY1N19 returned review/fix_review after the authorized fix response for R1,R2,R3.
The pipeline committed its own fix head 8b7d726de4b327598d3872f53b625e4dbde8c3c9; this caller remains clean at submitted HEAD 117a9919 and has not synchronized, edited or committed.
The fix agent reported 26 focused tests passing for capacity fairness and announcement retry, and recorded the native Desktop subprocess-to-primary limitation as held acceptance.
Re-review added a prolonged-announcement-recovery auto-fix finding R1 and two ask-user findings.
The AXI gate remapped their raw review R2/R3 identifiers to review-1/review-2 due to retained prior finding IDs; the snapshot uses the actual actionable AXI gate identifiers with verbatim descriptions and raw emitted line numbers.
No separate authority property was emitted.
The exact ask-user snapshot is nm-01M79HTNB4XKZP8JRBRAVY1N19-findings.txt; all findings in that snapshot remain unanswered.
All six captured run-owned native Codex argv records use gpt-6.1-sol medium.
No publish/push/PR/CI/merge occurred; native wake, actual-primary approval and live Discord setup remain unverified/held.

## Acceptance fidelity reminder

Firstmate reiterated that original same-primary conversational wake/reply remains unmet while native wake is held.
Recovery and source-review success cannot approve a queue-only scope reduction or a Grok replacement claim.
Test must explicitly consider phone-origin free-form multi-turn conversation, active/idle primary wake and reply correlation; actual-primary authorization and verified real Discord setup remain pending.
No unsafe retry or new architecture is authorized.

## Test acceptance gate

Run 01M79HTNB4XKZP8JRBRAVY1N19 reached test/awaiting_approval at pipeline head 348ea1b43de169cbd75ca73d7d92df875698e770 after source review completed.
The pipeline owns all three fix commits; no caller edits, commits, synchronization or push occurred.
Test reports 27 focused behavioral cases passed and two of five scenarios driven against the actual local CLI; that local-CLI evidence is not live Discord or same-primary proof.
The overall Test verdict is inconclusive; owner-to-inbox/reply end-to-end, prolonged-outage adapter product flow, and same-native-primary idle/active conversation remain untested.
The exact AXI-generated ask-user finding test-2 is in nm-01M79HTNB4XKZP8JRBRAVY1N19-findings.txt; AXI emitted no separate authority or source line for this generated finding.
No response/approval/exception has been sent for the Test gate.
Full Test logs are retained in nm-01M79HTNB4XKZP8JRBRAVY1N19-test-full.txt and pipeline evidence is /home/kevin/.no-mistakes/evidence/01M79HTNB4XKZP8JRBRAVY1N19/cli-inbox-transcript.txt.
All 16 task-captured native model process argv records use gpt-6.1-sol medium.
Document, lint, push, PR and CI are still pending; there is no hosted same-head check result or merge.
The original accepted natural conversational replacement goal remains held, without a queue-only scope reduction.
Real-primary insertion remains prohibited pending explicit approval after automatic review rejection, and no verified live Discord bindings exist.

## Organized Discord output reference

Read and acknowledged steering message 008 and root-produced discord-log-poc.md.
The presentation reference uses one edited overview, per-workstream threads, short evidence/next-owner milestones, stable user-action cards, truthful freshness and distinct received/queued/acted-on/verified states; raw commands and process details are opt-in.
Its illustrative conversation and operational examples are not live evidence, steering authority, or permission for a send.
The latest captain words are retained in captain-intent-latest.txt; the existing run retains its original immutable launch intent and was not restarted or redefined.
No pipeline-owned code was edited and no Test gate response was sent; test-2 and full same-primary conversational acceptance remain pending.

## Supervisor hold confirmation

Steering 009 confirms live-acceptance is informational/no-op and test-2 is the actual ask-user finding; no undisclosed fixable test-1 exists.
Preserve run 01M79HTNB4XKZP8JRBRAVY1N19 at Test awaiting approval with original conversational acceptance unchanged.
No real-primary authorization or verified Discord destination/credentials has arrived.
No approve, skip, indirect enqueue, branch edit, abort, restart, or new run is authorized; resume only for an actual changed prerequisite or an independently fixable accepted-scope defect.
