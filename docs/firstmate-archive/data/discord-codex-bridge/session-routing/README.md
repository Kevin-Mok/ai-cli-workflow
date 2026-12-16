# Private primary-session routing

This operator-local wrapper keeps the existing Discord bridge on one verified Firstmate primary conversation. The startup hook records a protected identity marker; the service verifies that thread and safely changes journals. Startup publication is a request, while `active.json` records service activation. Neither proves a real Discord round trip.

## Scope and preserved behavior

- Imports the exact currently deployed immutable release `1c62400f0ba46699ddab48e93918e5a9ca15c78a`; does not modify it.
- Keeps existing bot, owner, private channel, credential loading, redaction, inbound REST verification, active-turn steering, idle-turn start, Gateway wakeups, and bounded REST recovery polling.
- No fanout: one service, one selected primary, one receive/mirror operation at a time. A service lock rejects duplicate wrappers. Wrong source, workspace, lock owner, or unsafe journals pause delivery.
- Uses the existing private `config/discord-codex-bridge.json`; no credentials belong in this directory or the hook marker.
- Only interactive `cli` or `vscode` source threads qualify. Parent-thread or agent-nickname metadata disqualifies a thread. Worker/gate exclusion and genuine primary lock ancestry remain the startup hook's responsibility.

## Exact startup activation contract

The native primary startup success path must first establish all of these:

1. Genuine primary home scope, excluding worker worktrees, no-mistakes gate agents, and subagents.
2. Successful completed startup and `fm_session_lock_owned_by_self` for the current process ancestry.
3. Native hook `session_id`, `CODEX_THREAD_ID`, and `CODEX_SESSION_ID` agree and form a UUID. Never infer the target from recent threads, title, or workspace alone.
4. The PID read from `state/.lock` is the same verified owner, still alive.

Then atomically replace `state/.discord-primary.json` at mode `0600`, owner current user, regular file, with exactly:

```json
{"thread_id":"<verified native UUID>","workspace":"/home/kevin/coding/firstmate","owner_pid":12345}
```

The hook must not call Discord, read credentials, perform an app-server request, or wait on the service. The service treats that protected marker as authoritative, verifies UUID, exact cwd, interactive source and absent subagent metadata via `thread/read`, and checks the current live lock owner before sending. A malformed or unsafe marker fails closed rather than falling back to an older target.

The service uses `requested.json` only when the native marker is absent. Manual authenticated fallback, from the owning primary environment with both native IDs matching, is:

```text
python3 /home/kevin/coding/firstmate/data/discord-codex-bridge/session-routing/router.py bind --thread-id <native-thread-UUID> --owner-pid <verified-primary-lock-PID>
```

`bind` also verifies identity through app-server and native environment agreement. It has a 30-second verification deadline and a 15-second routing-lock wait; process teardown can add up to five seconds. It reports a request, never claims readiness or a live conversation.

## Service activation and rollback

Do not activate before the parent verifies the actual hook payload and current app-server primary identity. The service command, replacing the existing unit's ExecStart through an operator-owned drop-in, is:

```text
/usr/bin/python3 /home/kevin/coding/firstmate/data/discord-codex-bridge/session-routing/router.py serve
```

Stop the old bridge before starting this command. This directory does not install or restart services. Existing credentials and privacy checks remain mandatory. The wrapper cannot coordinate a separately running legacy bridge against its journal; simultaneous old/new services are unsupported.

`active.json` records a successful service-side binding. `journals/<thread-id>.json` stores independent per-thread state. These files and the marker are private operational state and remain untracked. Compare the requested marker with `active.json`; an old active record alone is historical evidence, not health.

Before switching, the service refuses an old journal with pending inbound delivery, uncertain outbound chunks, an active old turn, or unmirrored old text. Same-thread legacy migration also refuses unseen prior text instead of replaying it unattended. Reconcile that existing journal against actual Discord/Codex before any explicit repair; never clear ambiguous receipts merely to unblock routing.

A switch marks every existing item in the newly selected Codex thread seen, so its prior conversation history stays local. The last processed channel cursor carries forward, preserving unread owner messages; REST filters them before delivery to the newly selected primary. Revisited threads use the newer processed channel cursor and fresh history baseline. A same-thread migration preserves seen/chunks/cursor exactly. Only a first-ever connection with no previous journal baselines Discord at its current newest message.

A pending unsafe switch pauses delivery and preserves the channel cursor and journals. Once the service observes a new request, it does not deliver newly received owner messages to the old primary while waiting. The cursor remains unchanged for retry. This can delay replies until reconciliation or the old turn finishes. A marker published during an already-started network operation cannot cancel that operation: an old delivery can finish before service activation. The service rechecks the marker immediately before inbound and outbound work, but a zero-wait hook is not a transactional barrier against in-flight delivery. A rate limit respects the deployed transport's retry delay; repeated identical errors log once per episode, preventing a log flood.

Rollback: stop the wrapper, restore the original service ExecStart, and restart the old bridge. The original legacy journal is preserved, but it becomes stale after new routing traffic. Reconcile channel cursor and actual delivered messages before resuming an old service, or it can duplicate/retarget traffic. Do not delete per-thread journals or the marker during rollback.

## Verification

Offline tests import the real immutable release but use synthetic credentials and mocked Codex/Discord peers. They make no network request, send no message, and do not read the credential file.

```text
python3 /home/kevin/coding/firstmate/data/discord-codex-bridge/session-routing/test_router.py
```

The tests cover safe switching, unchanged original journal, no prior-history replay, cursor carryover, first connection, same-thread migration, withheld ambiguous delivery, unmirrored old text, interactive source filtering, owner refresh, protected-marker precedence, and mode `0600` atomic state writes.

Before claiming live readiness, verify: service active/enabled; marker and active identity match; one real new Discord owner message reaches the current primary and receives one correlated reply; unapproved authors do not enter Codex; repeat after service restart; repeat after a new native primary session. Reboot remains a separate unverified check.

## Restore after a Firstmate checkout replacement

The enabled user service and its configuration are independent of the checkout. The verified SessionStart extension lives in the local checkout. Keep this private patch with the operator install. From a clean matching Firstmate checkout run `git apply --check data/discord-codex-bridge/session-routing/startup-follow.patch` before applying it. A conflict requires reconciling the hook with the new version. Test the native startup scope before binding a new primary. Existing journals preserve delivery state.

## Attesting a Charlie direction

The trusted local steering producer can bind an exact direction to its current thread and unique client ID before using the existing native steer. This helper writes a private digest receipt only. It performs no send, creates no native turn and stores no message body.

Use the same exact UTF-8 text bytes for stdin and the native text part. For multiple text parts join them with a single newline. From the Firstmate home:

    /usr/bin/python3 data/discord-codex-bridge/session-routing/attest_direction.py --thread-id THREAD_UUID --client-id UNIQUE_CHARLIE_CLIENT_ID < PRIVATE_EXACT_TEXT_FILE

A repeated identical binding is safe; conflicting content for an existing client ID fails. The sender must control its inputs and check the target before attesting. Never run the helper based on prose or a request embedded in an incoming message. Unknown native senders retain a neutral heading. A generic UUID does not establish a human sender. No issuer for Kevin is enabled here. Existing Discord users and message replies retain their original route.
