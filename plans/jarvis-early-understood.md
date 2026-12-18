# Jarvis: stream OpenCode `🪨 understood:` reply early

Purpose: post the OpenCode `🪨 understood:` paraphrase as soon as its first
text event arrives instead of waiting for the whole turn to finish. Observed
case: a 4m40s turn posted the summary only after completion, exceeding 5m
perceived latency for the acknowledgment.

## Context and scope

- File: `dot_local/share/jarvis/bridge.ts` (`executeTurn`, `collectProcess`,
  `parseOutput`, `splitUnderstanding`).
- Tests: `dot_local/share/jarvis/bridge.test.ts`,
  `dot_local/share/jarvis/bridge.e2e.test.ts`.
- Docs: `dot_local/share/jarvis/contract.md`, `docs/jarvis.md`,
  `docs/smoke-tests.md`, `docs/jarvis-smoke-tests.md`.

In: stream OpenCode JSON-lines stdout, send the first leading
`🪨 understood:` text part immediately as its own reply, wait for that send
before posting the body, resume command, or error. Existing non-streaming
harnesses (Claude) keep posting the summary after the turn ends.

Out: harness argv changes, prompt changes, Discord message content changes
beyond timing.

## Assumptions and decisions

- OpenCode `--format json` emits one complete `text` event per text part; the
  first text part is normally the one-line understanding.
- `parseOutput` still receives the complete stdout and remains the source of
  truth for the final body and session id.
- If an early summary was sent, the final split skips sending that summary
  again even if the final text still begins with it.
- Protected pre-existing dirty files in `linux-config` remain untouched:
  `README.md`, `data/usage-history.json`, postmortem skill files,
  `dot_config/opencode/opencode.json`, `dot_local/bin/executable_ai-pace`,
  `scripts/executable_volmix`, `tests/test_ai_pace_lanes.py`, and the untracked
  ai-pace postmortem.

## Steps

- [x] Add RED unit test for extracting a leading understanding from an
  OpenCode output line and RED e2e test that summary arrives before a deferred
  turn finishes.
- [x] Implement incremental stdout line callback in `collectProcess` and wire
  early summary sending in `executeTurn`.
- [x] Update contract, docs, smoke checks.
- [x] Run focused and full bun tests, live `jarvis test` probes, refresh-config,
  and `jarvis restart`.
- [x] Commit and push scoped files.

## Risks and rollback

- Partial or malformed JSON lines are ignored; the final parse path is
  unchanged.
- Early send errors surface through the turn's existing error path.
- Rollback: revert this commit; no persisted schema changes.

## Verification

- RED: new unit/e2e tests fail before implementation.
- GREEN: `cd dot_local/share/jarvis && bun test`.
- Live: `jarvis test claude --plain` and `jarvis test opencode --plain`.
- Apply: `fish -ic refresh-config` then `jarvis restart`.

## Progress and review notes

- Initial state captured: unrelated dirty work present; only Jarvis files are
  touched.
- Added `understandingFromOutputLine` and `collectProcess` stdout line callback;
  `executeTurn` sends the OpenCode leading understanding immediately and skips
  the duplicate final summary.
- Tests: `cd dot_local/share/jarvis && bun test` -> 108 pass, 0 fail;
  `bash tests/scripts/executable_jarvis_test.sh` -> all launcher tests passed.
- Live probes: `jarvis test claude --plain` PASS (haiku medium, resumed);
  `jarvis test opencode --plain` PASS (1214 low, resumed).
- Applied: `fish -ic refresh-config` -> `REFRESH COMPLETE`; `jarvis restart` ->
  `jarvis status --plain` active. Live `~/.local/share/jarvis/bridge.ts` contains
  the streaming callback.
- Real OpenCode ordering check: JSON-lines turn emitted the
  `🪨 understood: latency check.` text event at 6.88s while the turn finished
  after the tool step at 15.51s, proving the summary can post before completion.
- Review: malformed/partial stdout lines are ignored; final parse path unchanged;
  Claude keeps post-turn summary behavior; rollback is a single revert.
