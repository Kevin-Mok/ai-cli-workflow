# Nightly continuation for this Firstmate home

Use this local kit to pick the next authorized deliverable when a budgeted run hits a milestone, stall or empty release list. Firstmate supplies a private snapshot, reads the recommendation, and claims it before assigning work. Charlie keeps the shortlist current and verifies outcomes. The kit has no network client or worker controls.

## Operator workflow

1. Before accepting the next unattended run, keep the normal owner-authorized Night launch, isolation, watcher and cutoff controls. Write the exact deadlines, weekly thresholds, cap and scope into the private run brief. Keep one primary deliverable and two or three ranked fallbacks, each with acceptance evidence, a time and quota estimate, and any owner-only prerequisite. The [job-search queue seed](job-search-backlog-v1.json) contains templates with authorization off. Prefer one useful lane. Keep existing source plans and protected controls.
2. At a merge, milestone, blocker or watcher checkpoint, record the actual assignments and their last useful progress receipt, recent provider reading and clock. Save dated, sanitized snapshots and decision output beside that run's private notes so Charlie can verify each decision. An open turn or a scheduled observation alone is insufficient evidence of useful progress. Invoke the CLI before deciding to wait. Check every model-heavy stage and about every 30 minutes during active work. Record the exact blocker and next recheck when a deliberate wait is warranted.
3. For a nomination, refresh the clock, provider and lane inventory before committing a claim. Invoke `claim` with the returned ID against the same live run ledger. Only a newly successful claim permits Firstmate to proceed through the normal authorized assignment route. The claim does not grant approval. Reconfirm the current runtime, quota and authorization if assignment is delayed. On verified assignment, run `ack` with a short sanitized receipt reference. Aim to select by five minutes and obtain acknowledgment by ten minutes from the milestone. On timeout, verify the owning endpoint once and tell Charlie. Preserve the reservation until current inventory and an evidence-bearing resolution confirm it can be released.
4. Honor `handoff`, `hard_stop` and `stop_at_cutoff` through the existing operating controls. Save handoff evidence at the reserve or time gate, stop active project work at the hard floor, and verify zero owned execution at cutoff. Keep one ledger and one run ID throughout the authorized window, including restarts the owner already approved. Keep detailed steering local. Human Discord gets short intentional sender-first updates and an immediate **BLOCKED · NEED KEVIN** only for a verified owner action. A safe independent fallback should proceed while the dependent lane waits.

## Version 1 input

The CLI takes a JSON snapshot and a private SQLite ledger. Use Python 3.10+ with the standard library. Set the ledger in an existing owner-only run directory. It is created with mode 0600. The [versioned example](example-v1.json) is deliberately synthetic. Its `authorized: true` values exercise the planner in the fixture only.

| Field | Contract |
| --- | --- |
| `schemaVersion`, `runId`, `now`, `handoffAt`, `cutoffAt` | Version 1. Stable run ID and explicit ISO timestamps with offsets. Supply the actual current clock in live use. Handoff precedes cutoff. Reusing an older snapshot is refused once a later one was observed. Deadlines and limits freeze on first observation for this run ID. |
| `limits` | Explicit positive integer `cap`, percentage `reserve` and `hardFloor`, with floor below reserve. Optional `freshSeconds` (default 90, max 600), `progressMinutes` (15, max 120), `ackMinutes` (10, max 60) and `idleGapMinutes` (5, max 30). All intervals have minimum 1. Include assignments with no progress in capacity. |
| `quota` | Null or state `fresh`, `stale` or `unknown`, with percentage `remaining` and timezone-aware `sampledAt` for a usable reading. Absent, stale and future-dated readings admit only authorized zero-model work that otherwise fits. Optional `ratesPerHour` lists three nonnegative fresh net decline rates in points/hour, over 30 minutes, 60 minutes and from the declared baseline. Use the largest credible rate. Omit the list when any trend is unavailable. |
| `inventoryVerified`, `active` | Explicit true means the list represents current work capacity. Use `taskId` and `startedAt` per assignment, with the paired `progressAt` and `progressRef` when available. A stalled lane still occupies a slot. Name evidence that advances the deliverable. If the active cost cannot be bound to a task card, model work waits for an accounted inventory. |
| `tasks` | Ordered list with unique IDs `id`, `state` (`ready`, `owner`, `done`, `deferred`), boolean `inScope` and `authorized`, `kind` (`model` or `deterministic`), `dependsOn`, positive `minutes`, `points`, and `acceptance`. Model estimates must be positive and deterministic work zero points. Include dependency cards even after completion. Null or absent reports a missing backlog. Empty or all done is exhausted. A claimed lane releases its reservation only when verified inventory excludes it and the card is `done`, `deferred` or `owner` with a `resolutionRef` proving completion or no remaining assignment. |

Every check returns one primary action with a reason. `followUp` can name a stalled lane alongside an independent nomination. A model nomination must fit before handoff and leave strictly more than the reserve after the larger of total outstanding work estimates and the projected shared decline during the candidate's window. The handoff projection is advisory and can signal conservation. Keep the current approved model and concurrency policy, and choose effort appropriate to the proof. Neither a high balance nor a pacing projection authorizes extra work.

The claim key is stable for a task ID and run ID. A transaction recomputes eligibility and serializes competing claims. A replayed claim returns `already_claimed` with exit 3. A repeated acknowledgment of the same receipt is harmless. If the assignment process is interrupted between claim and acknowledgment, check the actual endpoint before any replacement. Never discard the ledger to retry a claim. A demonstrably stopped or never-started lane can be resolved with evidence and a newly scoped card if still authorized.

The CLI counts `observedRunnableIdleMinutes` only between adjacent recorded snapshots, no more than the configured gap apart, with admissible work and no progressing or recently assigned lane at either endpoint. It is a sampled estimate. The durable run notes remain the record for cutoff, assignment, evidence and gaps. A missing backlog, missing inventory, unavailable tool and exhausted backlog have distinct outcomes.

## Verify in the Firstmate directory

Run from this directory with no sudo. The commands use the fixture clock and a new fixture ledger in the private directory. Use an unused ledger filename for a fresh replay.

python3 -B continuation.py check example-v1.json fixture-run.sqlite

Expected JSON includes `action: nominate`, `taskId: paired-role-pilot`, 314 minutes to handoff and 329 minutes to cutoff.

python3 -B continuation.py claim example-v1.json fixture-run.sqlite 3a7fad3084ed6cf96bd317240a9020a6cac7d73f2a62e7e4e4ca914228aaf2ab

Expected JSON includes `action: claimed` on the first call. Repeating it returns `already_claimed` and exit 3.

python3 -B continuation.py ack example-v1.json fixture-run.sqlite 3a7fad3084ed6cf96bd317240a9020a6cac7d73f2a62e7e4e4ca914228aaf2ab fixture/assigned

Expected JSON includes `action: acknowledged`. Repeating the same receipt returns `already_acknowledged`. These three commands simulate assignment bookkeeping with a synthetic receipt.

Run all tests with `python3 -B -m unittest discover -v` here. Structured decisions return 0, malformed input 2, refused claim/ack 3 and local ledger/read failures 4. A 0 exit still requires reading the `action` field. After a claim or acknowledgment, `decisionAction` preserves the current recommendation or stop action.

## Status and limits

Installed as a private Firstmate operating instruction and exercised offline. The next unattended run still needs its normal owner-authorized launch and watcher. Firstmate supplies trustworthy timestamps, scope and receipts, and performs any real dispatch or interruption. The CLI does not establish live quota, model support, worker state, employer availability, delivery, or application outcomes. No changes to the shared Night skill or its launch instructions.

## Recorded proof on December 10

- The incident-shaped acceptance test initially exited 1 because no continuation CLI existed. The final isolated suite exited 0 with 27 tests passed. It covers stale, missing and future-dated provider data, fractional quota and timestamps, dependencies, owner holds, cap and concurrent cost, duplicate claims, timeouts, no fitting task and missing ledger/backlog.
- The 23:31 replay used the logged 63% and a conservative 6.12 points/hour. This projects the 10% reserve near 08:10 Toronto and supports the earlier defer decision. The 04:31 replay used 51%, a changed trend and a refreshed authorized shortlist. It nominated exactly one paired role/résumé pilot immediately, with 314 minutes before handoff and 329 minutes before cutoff. Both scenarios retained the original collector scope. [Private historical record](../2026-12-09-job-review-queue/weekly-budget.jsonl)
- The three documented commands ran with a disposable private ledger. Check, first claim and acknowledgment each exited 0. The duplicate claim exited 3. Replaying the acknowledgment exited 0 with the existing result. The ledger was mode 0600 with one claim and one acknowledgment. A separate CLI sequence verified stale `wait_quota`, 10% `handoff`, 5% `hard_stop`, a rebound with the stop latched, and `stop_at_cutoff`.
