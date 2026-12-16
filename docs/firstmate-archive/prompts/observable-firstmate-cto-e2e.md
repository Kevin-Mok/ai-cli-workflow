# Implement an observable Firstmate CTO E2E trial

Extend the existing unattended trial into a live CTO → Firstmate → worker test with a hard 120-second wall-clock limit, including startup, task, CTO return, verification, and cleanup. Timebox the small coding task to approximately 60 seconds; do not add artificial sleeps to make it last that long. On completion, Firstmate must return to the CTO, ask what to do next, and wait. Make the conversation visible in terminal logs, with an optional Kitty/tmux view of the same run.

## Concrete assignment and time budget

Assign this task in the existing disposable arithmetic project: “Add multiply(a,b), preserving add(a,b). Test multiply(2,3)=6, multiply(0,9)=0, multiply(-2,3)=-6, multiply(-2,-3)=6, and add(2,3)=5. Commit locally and report the commit and test evidence. Spend at most 60 seconds on the task; if blocked or unfinished, report that status.”

After receiving and checking the handoff, Firstmate sends the actual CTO: “Task complete: <commit and test evidence>. What should I do next?” For an unfinished task, report the actual status instead of “Task complete,” and ask the same question. Firstmate must remain available for the reply rather than exit immediately. The isolated test CTO has authority to answer only “Stop this test and wait”; require Firstmate to acknowledge that answer and stop taking work. Do not silently assign another task.

Use a single monotonic deadline starting at runner invocation. Target startup by 15 seconds, task handoff by 75 seconds, and CTO request/reply/acknowledgment by 100 seconds; reserve the remainder for verification and shutdown. These phase targets are budgets, not guaranteed model latency. The entire invocation must terminate by 120 seconds, including bounded cleanup, with TIMEOUT and retained evidence if necessary. Refuse any requested timeout above 120 seconds for this scenario.

## Starting evidence

The existing implementation is on local branch `fm/unattended-e2e-trial`, last recorded at `831b9f55bc8b01ce5e4df64589d9740445eee6ff`, in:
`/home/kevin/coding/chartclutch/.worktrees/drawing-night-pool/.treehouse/firstmate-7bab20/1/firstmate`.
Inspect current Git state before choosing the working checkout; preserve unrelated work. The operational `/home/kevin/coding/firstmate` checkout is a different, older main checkout. Do not reset it or rebuild the trial from there.

Reference these existing files in the trial checkout:
- `bin/fm-live-lab.sh`, `bin/fm-live-trial.sh`, `bin/fm-trial-verify.py` — runner, isolation, cleanup, independent oracle.
- `tests/fm-unattended-trial.test.sh`, `tests/fm-unattended-trial-live-e2e.test.sh` — deterministic and opt-in live coverage.
- `docs/unattended-firstmate-trial.md`, `docs/smoke-tests.md`, `plans/unattended-firstmate-trial.md` — usage, manual checks, active implementation plan.

Reference `/home/kevin/linux-config/scripts/executable_firstmate-cto` and `/home/kevin/linux-config/prompts/firstmate-master-cto.md` for the outer coordinator contract. Read `/home/kevin/coding/firstmate/docs/firstmate-cto-operator-guide.md` for ownership and machine-specific constraints. These are inputs, not authorization to modify linux-config. The last observed `cto-master` had only a Fleet window; verify reality rather than assuming a CTO chat exists.

## Required behavior

1. Reuse the existing runner and Firstmate transports. Identify the exact CTO session/thread, supervisor FM_HOME, worker task, and isolated tmux socket before sending anything. First prove the CTO's native thread transport can address the trial supervisor's `codex exec` launch, or select an already supported compatible launch path. Do not assume shell access to Codex Desktop tools; the documented queue fallback requires proof of the exact shared daemon/thread and response readback. If no supported autonomous route works, report the exact blocker rather than fabricating receipts or building a new control plane. Never steer by raw tmux keystrokes. Start a dedicated test CTO and home and configure its route only from verified identities; leave the real `cto-master`, Fleet window, existing workers, and paused drawing run alone. All three agent roles must be real model-backed processes.
2. Use the concrete assignment and test-only CTO decision policy above. Require the completed-task report and next-step question to travel from Firstmate to the CTO, and require the CTO's actual model response to return through the supported mechanism. No worker self-approval, scripted answer substituted for a model response, or authority over real user decisions. Do not add a separate ambiguous requirement or mid-task decision exercise.
3. Prove the next-step request, CTO reply, and Firstmate acknowledgment through attributable response readback. Record acceptance and response separately from enqueue/delivery. Use durable correlation and keyed decision resolution where supported; inspect current contracts before choosing commands. Use lifecycle controls only for lifecycle actions.
4. Stream readable, timestamped events throughout setup, work, waiting, and cleanup. Show sender, receiver, session/task identity, correlation, outgoing text, incoming response, and elapsed time. Retain logs and machine-readable results privately; redact credentials. Claim “listening” or “waiting” only with observable evidence, otherwise report unknown. A pane echo, PID, stale wake, or `done` line alone cannot prove progress or success.
5. Provide one documented invocation. Default to terminal live logs; optionally open Kitty attached to the exact test tmux socket/session when requested and available. Without Kitty or a graphical display, keep the test fully usable through terminal logs. Closing or detaching the observer must not stop orchestration.

## Verification and boundaries

Write defining deterministic tests first, observe the expected failures, then implement the smallest extension. Cover the successful round trip plus wrong correlation/target, duplicate decision delivery, missing response, false completion, deadline expiry, and observer unavailability. Keep normal tests free of live model calls.

Run the opt-in real trial after implementation with explicit supported model/effort settings and a hard deadline. The runner must automatically stop only its owned processes on completion, failure, or timeout and retain evidence. Preserve the existing scoped runtime trust overrides, ordinary approval review, private Treehouse root, clean lab shell, and config fingerprint checks. Do not edit global model/account/trust settings or bypass approvals; unexpected approvals must produce an honest blocked or timeout result.

PASS requires the genuine post-task next-step round trip and acknowledgment, correct authority and correlations, clean pinned worker commit, independent committed-code checks, supervisor handoff, verified owned-process shutdown, unchanged selected user config, and total elapsed time no greater than 120 seconds. Assert the overall bound in tests, including a stalled model and slow cleanup. Report partial or blocked runs as such. Use local-only delivery with merge authority off; no merge, push, PR, or teardown of unlanded work.

Update usage, smoke checks, and the matching plan with the change. Finish with the exact runnable invocation, how to watch/attach, evidence paths, observed phase-by-phase results, and remaining limitations. Do not claim that one bounded run establishes overnight or reboot reliability.
