# Controller queue gate: implement and prove
Kevin authorized the fix. Implement in this staging directory only. Originals
and systemd units stay untouched until Charlie independently reviews. No mail,
network browsing, applications, Git pushes, new sessions, agents, or model
calls. This same Firstmate checkpoint is the sole lane. Use stdlib Python,
no new dependency. Add reusable night_queue.py and standalone tests.
Open the original controller and existing tests as references.

Problem: the skill is advice, but the supervisor treats a final DONE as entire
run done. Moreover NEXT does not require durable progress. Add opt-in
controller-owned queue mode, initialized from a human/Charlie-reviewed finite
manifest. Keep safety/authority independent of worker prose. In queue mode:
1. Persist a small file with ordered, unique safe card IDs, bounded instruction,
   card status, owning turn, and attempt history. Keep an immutable manifest
   separate from mutable state if convenient. Reject invalid structure,
   duplicate IDs, oversized data and unknown statuses. First-ready ordering;
   do not execute free-form new tasks from model-generated receipts.
2. Card completion is scoped to exact admitted thread/turn, card ID and nonce,
   based on a receipt at a dedicated per-turn path recorded before dispatch.
   Worker may report handled or source-empty with evidence reference; neither
   opens network or authority gates. Restrict evidence to a regular private
   file within this run, no path escape. Strictly validate bindings and schema,
   consume once atomically. Model DONE means that card, not the run. It must
   still select the next distinct approved ready card. Missing/invalid proof,
   BLOCKED, hard budget/time and unknown ownership stop safely and preserve
   work; no retry or bypass. A formerly claimed/in-flight card after a crash
   must reconcile safely or leave paused, never silently replay. A verified
   empty queue writes a distinct exhausted reason. Do not use idle tokens.
3. Keep existing safety gates (fresh quota, same one Sol, workspace, exact
   interrupt, no new at 90, cutoff and handoff). They precede every dispatch.
   With no opt-in manifest existing flow remains compatible. Do not create
   a new turn from the queue helper; supervisor remains owner.
4. Tests against deterministic fake turn results / real entry path: card A dry
   with DONE -> B fallback automatically -> C test/repair -> honest exhausted,
   zero duplicate starts, no stale/foreign receipt, drift or missing proof,
   and fresh budget/clock refuses dispatch even with queued work; exact
   interrupt test leaves foreign turn intact. Run existing tests as regression.
   Include staged README with how to review, seed a private queue, migrate
   tonight without disrupting the live service, remaining limitations.
   No credentials, user info, real card URLs or host paths in the reusable module.
5. Return patch paths, tests, results, risks in private NIGHT_NOTE.md. Use
   NIGHT_STATUS: DONE for this implementation-only turn; do not reopen the
   search in the legacy controller to chase tokens. Timebox one turn.

## Charlie review details
Independent cutoff must not need the live worker-writable proof, or a readable
manifest to identify an already bound turn if the trusted manifest drifts.
Use strictly validated host-owned state plus the pinned digest and thread
for interrupt (manifest drift blocks dispatch, not the established cutoff).
Avoid rotating or announcing a production migration until both independently
scheduled queue cutoffs are verified against the exact same trusted state.
For worker receipt writing, host publishes current identity after the exact
turn starts; the worker never guesses its turn ID. Trusted identities always
come from host-owned state, never from that worker-writable context file.
