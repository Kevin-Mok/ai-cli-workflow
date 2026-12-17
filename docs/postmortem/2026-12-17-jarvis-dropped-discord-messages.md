# Jarvis dropped queued Discord messages on bridge restart

## Symptom and impact

Four owner messages in `#jarvis` between 19:32 and 19:41 UTC on 2026-12-17 got
one reply total. The user reported "jarvis didnt respond to all the op msg i
sent". Three instructions were silently lost.

## Lookup before remediation

- Query: `jarvis bridge restart dropped queued discord messages no reply`.
- Match: `ext-content-filter-counter-reconciliation` and
  `ext-locked-authorization-deadline` (both `activation_pending`, unrelated
  subsystems).
- Applicability: no applicable reviewed finding. Proceeded with a live
  reproducer from Discord message history and the bridge journal.

## Evidence (2026-12-17, live)

- Discord API history for channel `1582831690252812300`: USER messages at
  19:32:20, 19:34:34, 19:37:28, 19:41:33; one BOT reply at 19:43:08.
- `journalctl --user -u jarvis-bridge` shows `Stopping`/`Stopped`/`Started` at
  14:41:27 EST (19:41:27 UTC) with no `bridge error` or `messageCreate error`.
- The single reply described completing the earlier turn, so the later turn
  resumed the same session id.

## Cause

`executeTurn` runs one serialized turn per channel through `ChatQueue`. The
bridge was restarted by that in-flight turn to apply its own state-home prompt
change. The restart terminated the bun process, so the in-flight turn and the
two queued prompts died without a reply. Discord does not redeliver messages
sent while a bot is offline, so nothing replayed them.

## Remedy

- Post a deterministic `🪨 read:` interpretation acknowledgement before queueing
  every owner instruction.
- Persist queued prompts to `~/.local/state/jarvis/pending.json` (0600) and
  replay them on startup; the in-flight turn is still lost on restart.
- Post a follow-up `↩ resume:` command with the harness session id after each
  turn, and answer `wsg` immediately with run state, queue counts, and the
  resume command.
- Document that a Discord-driven turn must make `jarvis restart` its last
  action.

## Verification

- `cd dot_local/share/jarvis && bun test` passed 102 tests across 5 files,
  including e2e read-back, resume, restart replay, and failure-reply cases.
- `bash tests/scripts/executable_jarvis_test.sh` passed.
- `python3 -m unittest tests.test_caveman_harness_output` passed (3 skipped).
- `jarvis test opencode --plain` and `jarvis test claude --plain` both passed.
- `refresh-config` deployed the changed files and `jarvis restart` brought the
  bridge back online with 22+2 commands synced.
- Not yet manually exercised: a live Discord owner message during a restart to
  observe persisted replay end to end.

## Current status

`verified_fix` at code scope; live deployment restarted the bridge. A live
mid-queue Discord restart replay remains a manual smoke check.
