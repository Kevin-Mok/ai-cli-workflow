# Guarded routed bridge activation

Verify the private feature head and test the candidate through the same router module hooks used by the service. Switch only the immutable release pin while delivery is settled, retain the previous version, and restore it if the new service fails its checks.

## Preconditions

- Exact private origin Kevin-Mok/firstmate, main 5a879390f0c9cc01caf354d15781e995ff206722, focused feature branch fm/discord-sender-labels. Primary dirty checkout excluded.
- Existing user service firstmate-discord-bridge.service loads data/discord-codex-bridge/session-routing/router.py serve. Its old pin is 1c62400f0ba46699ddab48e93918e5a9ca15c78a. Baseline bridge bytes match the tracked base.
- Fresh budget permits bounded work. No new activation after 09:45 Toronto or after a project stop. Keep credentials, service destination, bot/owner verification, startup route and journal in place.
- Inspect exact feature bytes; run the private repository's quick Linux preflight and privacy gate. Rehearse mirror and rollback against synthetic saved journals with fake transports. Verify protected binding of one independently confirmed historical Charlie native item without sending.
- A protected client receipt is required to label Charlie or Kevin. Native items here lack an actual human identity field. The trusted Charlie sender prebinds its exact text and ID through the persistent local helper before normal steering. A raw client ID is insufficient.

## Activation and return

Keep both release directories. Under the existing routing lock, require the active and requested marker to agree with the current primary lock and require a settled journal. Check the effective systemd ExecStart and save the old router bytes and digest. Atomically switch only the verified release pin and the local boot receipt instrumentation. Restart the single named service only after these checks; compare the positive live PID/release receipt and journal continuity against the preflight. Existing Discord delivery continues normally; no injected Discord or native test turn.

If active/readiness/continuity fails, atomically restore the original router file and restart that service on the known prior release. Preserve all binding receipts, cursors, nonces and sent/uncertain chunk records. Restore under the routing lock when possible. Never reset an ambiguous journal to unblock activation. Record any unverified aspect and precise rollback command with the actual hashes.

## Tested commands

From the Firstmate home on ubuntu-h7, run these without sudo. The rehearsal uses only a fake Discord transport and disposable journal. The historical check only reads the previously identified native item and never prints or sends its body.

    /usr/bin/python3 -B data/2026-12-09-discord-sender-labels/rehearse_release.py 4dfa59393b04ffef1cbbf6dd89db9e8897524f4d --historical
    /usr/bin/python3 -B data/2026-12-09-discord-sender-labels/route_release.py rehearse 4dfa59393b04ffef1cbbf6dd89db9e8897524f4d
    /usr/bin/python3 -B data/2026-12-09-discord-sender-labels/test_route_release.py -q

After the named private PR exists and its exact head passes all publication gates, use route_release.py activate with the full head and --pr <number>. It checks the real private repository, PR, fresh budget, deadline, quick receipt, both staged rehearsals, exact service command, old pin, turn owner and journal. It holds the routing lock across a restart and validates one positive receipt from the new module. To restore this feature after activation:

    /usr/bin/python3 -B data/2026-12-09-discord-sender-labels/route_release.py rollback 4dfa59393b04ffef1cbbf6dd89db9e8897524f4d

Activation and manual rollback are still unexercised on the live service. Offline transition tests include both forward and backward swaps, concurrent changed/busy refusal, boot-timeout restore, prior receipt retention and cursor regression. Restoring the prior version also restores its old sender-label behavior, so keep private steering in the private notes while it runs.
