# Staged Night queue review

This review bundle adds an optional finite queue to the scoped job controller.
Run the offline tests, review the patch and seed one approved manifest before
considering a host-side migration.

## Review offline

From this directory, run the current controller regressions with
`python3 -B test-night-controller.py` and the queue tests with
`python3 -B -m unittest test_night_queue test_night_queue_controller`.
The latter runs the normal scoped loop with fake transport, quota and time.
Neither command connects to a live session. The original controller copy is
included for comparison, and the existing regression tests only gained a fake
transport identity to keep their imports offline.

## Prepare a private queue

Use a new host-only directory at mode 0700 and place a mode 0600
`manifest.json` there. Both host code and trusted state must be outside all
worker writable roots. Pin the exact file's SHA-256 independently in the host
launch and cutoff configuration. Seed only explicitly approved offline cards.

```json
{"version":1,"cards":[{"id":"a","instruction":"Verify the saved source receipt."},{"id":"b","instruction":"Check the existing packet hashes."}]}
```

The controller commits an individual claim and nonce before starting a turn.
After it records the returned turn ID in trusted state, it atomically publishes
a private handoff containing the bound thread, turn, card and nonce in the run
root. The worker copies those fields into the distinct proof receipt and adds
`result` and `evidence`. Use `handled` or `source-empty` for the result and a
run-relative private regular file for evidence. The controller validates the
receipt against trusted state and records the evidence hash once. The host
does not read the writable handoff to make ownership or admission decisions.
A worker's DONE means the card is finished. The queue ends when the reviewed
list has no ready item.

## Migration for Charlie to review

Wait for the live legacy run to finish and verify it has no active owned turn.
Keep originals and service configuration intact during offline review. Stage
the reviewed controller, helper and existing reviewed transport adapter in a
host-only code directory. Confirm all worker writable roots exclude both that
directory and the trusted queue state. Use the existing scoped readiness and
verified smoke receipts. Do not launch without verified queue-specific cutoffs.

The staged entry point accepts `run-scoped-queue RUN_ROOT TRUSTED_DIR SHA256`
for the supervisor and `handoff-stop-scoped-queue RUN_ROOT TRUSTED_DIR SHA256`
and `stop-scoped-queue RUN_ROOT TRUSTED_DIR SHA256` for independent cutoff
services. Use the same arguments and host-only code for all three. The old
legacy timers cannot stop queue-owned turns. Charlie must independently verify
the new cutoff wiring before queue activation. Keep the 09:40 handoff and
10:00 hard cutoff. The previous legacy entry points remain available.

## Limits and recovery

Queue workers run with network access disabled. The current gate checks
evidence identity and file integrity. A person still reviews what that
evidence proves. A crash between dispatch and persistence of the transport
turn ID leaves a claim with unknown ownership. The cutoff latches the queue
and reports unknown ownership without selecting another turn. A host operator
must reconcile that claim against the exact thread history. The queue never
replays or mutates a paused claim automatically. A crashed process with a
persisted turn ID can be cut off by the independent queue entry point, even
if the manifest subsequently drifted. A latched queue needs a separate
reviewed host decision before reuse. Real host transport, sandbox and systemd
wiring remain unverified by these offline tests.
