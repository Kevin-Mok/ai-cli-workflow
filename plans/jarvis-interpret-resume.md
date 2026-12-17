# Jarvis: caveman read-back, resume hint, free 1214

Purpose: every Discord instruction gets an instant terse read-back of how the
bridge understood it, then the exact resume command for the harness session
once the turn finishes. Also make the free DeepSeek Flash variant selectable as
`1214-free` and show short aliases in `/model` autocomplete.

## Context

- Bridge: `dot_local/share/jarvis/bridge.ts` (Bun + discord.js), installed to
  `~/.local/share/jarvis/` by chezmoi.
- Harness registry: `dot_local/share/jarvis/harnesses.json` (`aliases` at line 3).
- Receive path: `messageCreate` at `bridge.ts:949`, plain messages enqueue
  `executeTurn` at `980`.
- `executeTurn` at `779` posts nothing before spawning the harness; only a
  typing indicator (`788-792`).
- Session id is parsed by `parseOutput` (`193`) and saved by `saveState`; the
  bridge never emits a copy-paste resume command.
- `/model` autocomplete merges Claude and OpenCode lists at `1006-1014`.
- `opencode run -s <id>` continues a session (verified with `opencode run --help`).

## Decisions

1. Immediate read-back ack is deterministic and local (no second model call),
   posted before the harness spawns. The harness turn is prefixed with an
   instruction to open its reply with `🪨 understood: <one-sentence task
   paraphrase>`; no bridge-side summarizer call (supersedes an earlier
   free-flash summary experiment).
2. Resume command is a separate follow-up message after the turn, because the
   session id only exists then. That message holds only the command (no label
   or code fence) so it can be copied whole.
3. `1214-free` alias maps to `opencode/deepseek-v4.1-flash-free`; `/model`
   autocomplete lists only short aliases (`1214`, `1214-free`, `glm`) plus all
   Claude models (`sonnet`, `opus`, `haiku`, `fable`), never raw OpenCode or ZAI ids.
4. Queued prompts persist in `pending.json` and replay after a restart; `wsg`
   answers check-in with run state, queue counts, and resume command.

## Scope

In: `bridge.ts` pure helpers + wiring, `harnesses.json` alias, bridge tests,
docs (`docs/jarvis.md`, `contract.md`, `docs/smoke-tests.md`,
`docs/jarvis-smoke-tests.md`), postmortem.

Out: Codex harness enablement, approval-path changes, privacy filter changes.

## Protected state

Pre-existing dirty work in this repo (bridge auto-approve, caveman state-home
seeding, model-switches-harness, docs) is preserved and extended, not reverted.

## Steps

- [x] Add RED tests for `interpretationAck`, `resumeCommand`, `modelChoices`,
      and the `1214-free` alias.
- [x] Implement helpers and wire them into `executeTurn` and autocomplete.
- [x] Add `1214-free` to `harnesses.json` aliases.
- [x] Add `wsg` check-in and pending-prompt replay.
- [x] Update docs and smoke tests.
- [x] Run `bun test`, shell bridge test, caveman harness test, live probes,
      then `refresh-config` and `jarvis restart`.

## Verification

- `cd dot_local/share/jarvis && bun test`: 102 pass, 0 fail.
- `cd dot_local/share/jarvis && bun test bridge.e2e.test.ts`: 3 pass, 0 fail
  (read-back, resume, restart replay, failure reply instead of silence).
- `bash tests/scripts/executable_jarvis_test.sh`: passed.
- `python3 -m unittest tests.test_caveman_harness_output`: OK (3 skipped).
- `jarvis test opencode --plain` and `jarvis test claude --plain`: both PASS.
- `refresh-config`: complete; installed files matched source; `jarvis restart`
  brought bridge online with commands synced.
- Manual: send a Discord instruction, expect read-back first, resume follow-up;
  send `wsg` for check-in; still unverified live.
