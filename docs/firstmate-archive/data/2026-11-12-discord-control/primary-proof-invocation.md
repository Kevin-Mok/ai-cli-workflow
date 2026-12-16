# Bounded active-primary proof awaiting exact authorization

The harness is prepared and self-checked entirely in synthetic homes.
The real primary home has not been mutated by this proof.
It uses the actual adapter, a loopback-only HTTP peer, and the unchanged public fm-inbox CLI; a test-only dependency placement keeps transport config/state in the private fixture while the CLI targets the explicitly selected primary home.
No production endpoint override, service, model, second supervisor, token or shared configuration is introduced.

## Exact enqueue invocation for Firstmate to own or authorize

python3 /home/kevin/coding/firstmate/data/2026-11-12-discord-control/primary_roundtrip.py --source-root /home/kevin/coding/chartclutch/.worktrees/drawing-night-pool/.treehouse/firstmate-private-ed88f6/2/firstmate-private --primary-home /home/kevin/coding/firstmate --work-dir /home/kevin/coding/firstmate/data/2026-11-12-discord-control/primary-proof --phase enqueue

This queues one TEST ONLY note through the real primary inbox with request_id `discord-555-1794542970982359`.
The adapter request journal uses message ID `1794542970982359`, synthetic owner 111, bot 222, guild 333, channel 444 and thread 555; none is a real Discord destination.
The ingress creates or replays only that note, its ordinary `.requests` reservation and `.announced` evidence under primary `state/inbox`, and the existing inbox check wake through the standard wake library and locks.
The exact note ID is allocated by fm-inbox and printed after enqueue; its expected pending path is `/home/kevin/coding/firstmate/state/inbox/<printed-note-id>.note`.
Repeated enqueue must return that same note and must not repeat the mock acknowledgment.
Transport config, cursors, receipts and synthetic HTTP outbox stay under `/home/kevin/coding/firstmate/data/2026-11-12-discord-control/primary-proof`.
The synthetic server binds only an ephemeral loopback port and stops at process exit; no Discord HTTP reaches the Internet.

## Primary response

Firstmate can consume the real wake, acknowledge the printed note and record its reply with the existing fm-inbox interface.
Begin the reply exactly `TEST ONLY discord-555-1794542970982359`, include a brief present-session context acknowledgment, and append more than 2200 characters of clearly marked synthetic padding to exercise splitting.
The request explicitly forbids task steering, approvals, lifecycle operations, project changes or external sends.
The reply is published only to the private synthetic HTTP outbox for this proof.

## Exact verify invocation after that primary response

python3 /home/kevin/coding/firstmate/data/2026-11-12-discord-control/primary_roundtrip.py --source-root /home/kevin/coding/chartclutch/.worktrees/drawing-night-pool/.treehouse/firstmate-private-ed88f6/2/firstmate-private --primary-home /home/kevin/coding/firstmate --work-dir /home/kevin/coding/firstmate/data/2026-11-12-discord-control/primary-proof --phase verify

Expected: acted-on receipt, at least two HTTP reply parts, correlation prefix preserved, every part at most 1900 characters with mentions disabled, and a fresh adapter instance producing no duplicate outbound message.
The helper stops after ten bounded ticks and removes its own loopback server.
This can prove the active primary's actual inbox/context/reply roundtrip only after it has really run against that primary.
It cannot prove real Discord credentials/service delivery or detached/idle wake-up, and it does not test immediate ongoing-turn interruption.

## Already observed self-check

The same helper ran enqueue/reply/verify against `/home/kevin/coding/firstmate/data/2026-11-12-discord-control/harness-selftest-primary`, a synthetic local inbox, with correlation `discord-555-1794542996952134`.
Its real local CLI note/reply, loopback HTTP delivery, two-part split and restart dedupe checks passed.
That self-check is not actual-primary evidence.
