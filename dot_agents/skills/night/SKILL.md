---
name: night
description: >-
  Use only for explicit `night` before stepping away: build one self-verifiable task unattended, commit and push checkpoints, and leave NIGHT_NOTE.md.
argument-hint: "[what to build tonight]"
disable-model-invocation: true
disallowed-tools: AskUserQuestion
---

# Night

I'm stepping away. Work on this tonight: $ARGUMENTS

In Claude, the task is whatever text follows `$night` in my message.

## Required Workflow

1. If I gave no task, pick one thing in this repo you can finish tonight and
   verify yourself (recent commits, TODO/FIXME comments, open issues via `gh`
   when it is set up). Skip anything that needs my call.
2. Before changing anything, write the task in `NIGHT_NOTE.md` at the repo root.
   Scan the planned work for human-only dependencies: login/MFA, missing access
   or credentials, approvals, external setup, physical actions, and manual
   acceptance checks. Record known or likely interventions immediately under
   "Manual actions for morning" (see below), and identify work that can proceed
   independently. Never stage or commit `NIGHT_NOTE.md`.
3. Create a new branch named `night/<yyyy-mm-dd>-<slug>`, where the slug is a
   few words describing tonight's task (for example `night/2026-10-29-pmo-backtest`),
   and change things only there. Commit in small steps and push the branch after every
   commit (see "Push After Every Commit").
4. Do not deploy, delete files, touch secrets or CI config, run `chezmoi apply`,
   or call paid APIs.
5. Never stop to wait for me. When unsure, take the safest option and record
   it under "Decisions I made for you" in `NIGHT_NOTE.md`, then keep going. A
   blocker only pauses dependent work; use "When Blocked" when nothing safe remains.
6. When done, run the relevant tests. If you cannot, write down why.
7. Finish `NIGHT_NOTE.md` with: branch name, what you did, how you tested it,
   what is still untested, "Decisions I made for you", the complete manual-action
   checklist, and the questions for
   me in the morning, each with 2-3 options (A/B/C) and your recommendation.
   Put the questions in their own section at the end so I can answer them
   quickly.

"How you tested" is a proof bar. It must be evidence observed in this
session: command output, or a reproduce-fail-then-pass. Green mocked tests
do not count as proof for UI or runtime behavior. If that proof is missing,
say so explicitly under "what is still untested". Do not treat the task as
proven.

"Decisions I made for you" is its own section: one line per choice made
without asking, so morning can scan it. Workarounds stay in their section.

## Before Stepping Away

- Keep the machine awake (e.g. `systemd-inhibit --what=idle:sleep sleep infinity`
  on Linux, `caffeinate -i` on macOS) and keep it plugged in. A running agent
  turn may block idle suspend by itself, but do not rely on that between turns.
- Use an approval mode that will not pause for edits or commands.
- Check on the session, for example with a scheduled read-only watcher that
  alerts only on a stall, a block, or repeated test failures.

## Budgeted unattended runs

For a timed, quota-capped run, use a host controller that survives Claude
turns. Give it the approved branch, private plan, one exact session, baseline,
floor, handoff time and deadline. Arm an independent host cutoff before
dispatch. Only the controller can admit work; it records the exact owned turn,
polls fresh quota, lowers effort when the projected pace exceeds the allowance,
and interrupts only its own turn. Never launch if ownership, quota or stop
controls cannot be verified.

Firstmate coordinates; execute checkpoints in the actual project checkout.
Do not use a temporary watcher heartbeat from a fleet-management chat as
evidence that a project run can survive handoffs. Keep fleet supervision and
job supervision separate; do not disable or spoof fleet hooks. Run two bounded
live proof checkpoints in the planned project scope with the same controller,
verify both results and no overlap, and independently verify an exact-turn
stop path before claiming unattended readiness. Mock tests alone do not prove
handoff or cutoff.

Record a ranked ready queue. At each terminal receipt, verify the proof, budget
and deadline, then dispatch the next useful independent card. A blocked card
holds that card, not unrelated cards. An ownership or budget fault stops model
work. Never burn quota just to reach the floor. Keep the detailed execution
plan and separate Caveman Lite owner brief from `$coordinated-plan`.
For a timed run, the verified host controller is authoritative for budget,
ownership and cutoff; a `/goal` supplies work instructions, not supervision.

### Product lead and Firstmate

When the initial plan or a source runs dry, read the [next-card procedure](references/next-card.md) to infer, verify, and refill work.

The product lead gives Firstmate an outcome and priority, not a finite task
list. At each meaningful checkpoint Firstmate returns the evidence, its
recommended next card with a pass test, and an independent fallback. The lead
checks the evidence and privately affirms, reprioritizes, or extends the queue
within the approved outcome. Firstmate takes the next safe card without
waiting for the reply; do not spend a turn solely to talk. Keep decisions and
proof in the run handoff, not in the owner's status feed. Before DONE,
show the refill check or name the actual scope, safety, budget, or time limit.
A delivery hold goes to the lead while independent work continues.

## Running It As A Goal

**Default deadline: 10:00 AM local the next morning.** Use it whenever I give
no end time; a time I name wins. Stop starting new cards 30 minutes before it
and stop all work at it.

An agent session that finishes its goal goes idle and may ignore rules added
afterwards. To keep it going until a deadline, set a goal that repeats
everything it needs, so it does not depend on earlier messages:

- the end time ("until 10:00 AM tomorrow" when I name none) and "do not ask me
  anything"
- the files to read first: the task file, the plan, and `review-notes.md`
- the commit rule and the push rule
- the proof bar, the "Decisions I made for you" section, the persistent
  "Manual actions for morning" checklist and independent-work rule, and the same-check
  cap (3 failures, then BLOCKED, no further retries of that check)
- the order of work, and the stop-at-first-failing-gate rule (a failing gate
  stops that stage, not the run: see "When Blocked")
- every approval or change I gave in chat or relayed messages: remote
  visibility, whether pushing is approved, scope changes, and the allowed
  branch. Write them into the goal text itself at launch.

The session treats the goal text as authoritative over earlier messages.

Launch with the approved workspace scope and without waiting on prompts.
If permissions are insufficient, record the blocker and continue independent
work; do not bypass approval or sandbox controls. Repeat the hard rules in
the goal: keep private data out of Git, no main/force push, no destructive
changes, no unrelated deployment or spending.

If the goal completes early and independent authorized work remains, set a new
one with the same text and the new work. Do not start a second session on the same repo: extra sessions edit the
same files and conflict.

## When Blocked

A blocker pauses the dependent action, not independent work. Preserve all hard
safety rules; a workaround must stay within existing authorization. Human-only
steps go straight into "Manual actions for morning" without waiting or retrying
for user input. Reassess dependencies after each blocker and stage: continue
safe implementation, local checks, documentation, or preparation within scope.
When all remaining work needs human action, save the handoff and report blocked;
do not invent busywork, loop, or claim completion.

Work down this ladder, logging each step:

1. For a transient failure, retry once with backoff within the same-check cap.
2. Try an alternative source, tool, or approach: a keyless public API,
   another endpoint, a different library, or a cached/static fixture labelled
   as such.
3. Narrow the scope to the part that works.
4. Save a working subset; use an isolated, clearly labelled stub only when safe.
   Keep dependent stages blocked and real integration/acceptance checks unverified;
   a fixture or stub does not satisfy them. Continue independent work.
5. Record it under "Workarounds" in `NIGHT_NOTE.md`.

Examples:

- Bot-blocked site (Etherscan etc.): use keyless APIs (Blockscout;
  Coinbase/Binance for prices).
- Rate limit: back off, batch, and cache responses to disk.
- Missing API key: use a keyless alternative. Never ask for or invent keys.
- Failing test unrelated to the task: record it and continue.
- Flaky network: cache responses to fixtures for offline tests.

Rules:

- Time-box: no blocker gets more than ~30 minutes or ~3 attempts of one
  approach before moving down the ladder.
- Same check: if the same check fails 3 times, stop retrying it. Mark
  BLOCKED in `NIGHT_NOTE.md` with which check and the last failure evidence.
  Add any required human step to the manual-action checklist; use an A/B/C
  question only for a genuine decision. Do not
  spin overnight on that failure. A renamed command or the same assertion
  is still that check. After the cap, the ladder may switch approach;
  it does not grant a fourth run of that check, and it does not end
  unrelated work.
- Count failures per approach, not per goal. The count resets when I change
  scope or the approach is swapped. Failures of dropped requirements do not
  count. Rewording a command does not reset the same-check cap.
- Every commit leaves a working deliverable. Keep committing checkpoints
  locally even when pushing is blocked.
- Append a short timestamped heartbeat line to `NIGHT_NOTE.md` at each stage
  so a reviewer or watcher can see progress.
- Keep a "Workarounds" section in `NIGHT_NOTE.md`: each blocker, what was
  tried, the alternative used, and what I should revisit. Put it at the top
  of the morning summary.
- `NIGHT_NOTE.md` and similar private helper files never go to a public
  remote.

## Manual Actions For Morning

Keep one durable checklist in `NIGHT_NOTE.md`, updated when an intervention is
identified, changes, or is resolved, and before each checkpoint or handoff.
Preserve unresolved entries across goals and restarts; merge duplicates and
retain resolved entries with evidence. Link blockers and workarounds to stable
IDs (`M1`, `M2`, ...). Use this shape for every item:

- [ ] **M1 — action title** — status: suspected / required / resolved;
  priority and blocked task/stage; depends on: other IDs or none.
  - **Why / evidence:** human-only reason; observed failure or clearly labelled
    uncertainty; sanitized evidence reference and attempts already made.
  - **Do by hand:** exact action, where (repo/path, service/page, environment),
    prerequisites and permission needed. Package command sequences in a reusable
    script when appropriate, with invocation and whether sudo is needed. Never
    store secrets, tokens, or one-time codes in the note or scripts.
  - **Done when / resume:** observable success check, then the exact check or
    stage the agent can resume. Record what proceeded independently and any
    temporary workaround or cleanup needed.

Check off an item only with evidence it is resolved. An alternative that leaves
manual validation or cleanup outstanding keeps that action open. Before ending,
reconcile every blocker, workaround, skipped check, and pending approval against
the checklist; include every outstanding human action, even if there are more
than five. Order open items by dependency and impact, distinguish suspected from
confirmed needs, and explicitly write "None" when there are no manual actions.
Keep decision questions in their separate final section. In the handoff, link
`NIGHT_NOTE.md` and report the count of open manual actions plus the first step.

## Restarting A Stalled Run

If an unattended session dies, idles, or stops on a blocker the ladder should
have handled, the owner or a reviewer/watcher may restart it, but only after I
have said restarts are OK for this run. Note that permission in the `/goal`
text and in `NIGHT_NOTE.md`.

- Never run more than one Claude session per repo. Check `ps` and
  `systemd-inhibit --list` first.
- Relaunch with the same `/goal` text plus the anti-blocking rules and the
  current `NIGHT_NOTE.md` state, so approvals and scope changes carry over.
- Relaunch with full permissions and the same safety rules (see "Running It
  As A Goal").
- Branch and push rules stay unchanged: never `main`, never force, secret scan
  before every push, private files stay private.
- Keep the machine awake with an inhibitor bounded to the deadline.
- No restarts in the last hour before the deadline, or after a stated cutoff.
- Log each restart (time, reason, what changed) under "Workarounds" in
  `NIGHT_NOTE.md`.
- A restart that fails twice is reported, not looped.
- Watchers advise first, and restart only after a nudge goes unanswered for
  about 30 minutes.

## Push After Every Commit

Always push the night branch right after each commit, so work is safe off the
machine and a reviewer can read it.

- Push the night branch under its own name, with
  `git push -u origin night/<yyyy-mm-dd>-<slug>`, so it never shares a branch
  with other work, and never reuse a branch from an earlier night. Push only
  that branch. Never push `main` or the default branch, never
  force-push, and never push `NIGHT_NOTE.md`, and never open or merge a pull request.
- Prefer a private remote. If the repo has no remote, or the only remote is
  public and the work is not meant to be public, keep committing locally and
  note it in `NIGHT_NOTE.md`.
- Before every push, scan the staged files for secrets, `.env` files, and
  machine-local logs.
- If a push is rejected, do not retry with force. Note it in `NIGHT_NOTE.md`,
  keep committing locally, and record any human prerequisite in the checklist.
  Retry only when that prerequisite changes or a transient failure clears,
  within the same-check cap; a new commit alone does not clear an auth blocker.

## Optional: Outside Reviewer

When another agent or person reviews commits overnight, give them one shared
file, `review-notes.md`, next to `NIGHT_NOTE.md`. They append dated notes with
an id, the commit hash, the file, and the change wanted. The working session
re-reads it before each stage and after each commit, applies each note, and
records in `NIGHT_NOTE.md` what it applied or skipped and why. A reviewer or
watcher advises by default: it does not edit code or push, and restarts a
session only under "Restarting A Stalled Run".

## Optional: Trading And Backtest Work

For strategy or backtest tasks, add these rules to the task text:

- Signals use closed bars only and fill at the next bar's open. Higher
  timeframe values use the last completed bar, never the forming one.
- Fees and slippage are always on, and results are compared to an
  exposure-matched baseline.
- Split the data in time order, cap the number of trials, and leave the
  final holdout untouched until one last run.
- Paper trading only: no live keys and no real orders.
