# Why the overnight run stopped again

The stale-owner fix let Firstmate reclaim its session. The ranked queue also
worked: the first NEXT receipt started the second checkpoint. The new failure
was an incompatible handoff between supervision and dispatch, not exhausted
quota or an empty queue.

Firstmate's documented Codex protocol runs a **foreground** watcher checkpoint.
Its timer is bounded; the primary must handle the result and re-arm. Codex
cannot reason while parked inside that tool call. Tonight's external guard,
in contrast, only dispatches a job turn when that same Firstmate chat is idle.
The premise that one recovery heartbeat carries coverage across these turns
was not proven. Host evidence: latest watcher heartbeat was at 5:42 p.m., no
live watcher lock remained, checkpoint 2 initially returned NEXT then amended
that to BLOCKED, and the exact runner recorded a normal stop at 5:44 p.m.
The old zombie-owner incident is separate.

The installed optional headless supervision host documents no verified Codex
engine. Its available alternative would violate the user's Codex-only choice
and single-lane budget. The stock Codex protocol explicitly disallows
fire-and-forget background watchers. Neither is a safe overnight shortcut.
Do not patch around the supervision gate, create a second worker, or restart
a stopped run because a budget balance remains.

## Next reliable fix

Design a Codex-only supervision ownership handoff compatible with bounded job
turns. Compare the existing continuation controller's exact owned-turn lease
with the native watcher protocol; use a documented host supervisor or an
explicit, verified handoff rather than a detached child. One owner must be
able to supervise between turns, drain in-flight events idempotently, and be
bound to the same budget and exact stop. A bounded checkpoint or a passing
unit test alone must not be accepted as unattended readiness.

Acceptance: one run-owned lease; fresh observed heartbeat before and after
two separate bounded turns; one held task advances the next admissible card
without an operator; duplicate wake dispatch is prevented; stale ownership
fails closed; budget and clock interrupts hit only the run-owned turn.
First use offline fixtures, then one supervised Codex-only dry run. Record
proof and go/no-go before sending another overnight run.

## Job queue note

Blue J's employer-hosted Gem listing for the matching Applied AI title
requires 8+ years. Confirm that it is the same requisition as the saved
alert if needed; do not call it junior or spend a résumé turn on it.
https://jobs.gem.com/blue-j/am9icG9zdDpck1ybKMakYW6HwhDLlyN_

No new model turn started in this investigation. Quiet hours remain in force.

### Supported candidate examined after checkout

The native Codex away path in the installed AFK skill launches
`bin/fm-afk-launch.sh start` in a backend-tracked, separate terminal and
delivers wakes into a verified primary pane. It is not a drop-in for the
current native chat controller: the inspected host had no Firstmate tmux
target, and the daemon can inject triggers independently of the controller.
Do not arm it against an inferred pane or broaden the nighttime mandate.
A future supervised test must use one verified native Codex pane and explicitly
bind every potential wake/dispatch to the same budget, quiet period and cutoff.
