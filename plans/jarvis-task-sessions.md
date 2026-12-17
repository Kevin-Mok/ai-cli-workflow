# Jarvis: AI summary, reply sessions, parallel tasks

Purpose: remove the echoed `🪨 read:` ack. Post the harness's own one-line
`🪨 understood:` paraphrase as a separate reply, followed by its answer, then a
separate message containing only the copy-paste resume command. Tie responses
to the user's Discord message with a reply reference. Start a fresh session per
new task message; continue that session when the user replies to one of its
messages, so different tasks in one channel run in parallel.

## Decisions

1. Drop the immediate deterministic read-back; no bridge echo before the turn.
2. Split the first `🪨 understood:` line from the harness reply: summary message,
   body message, then resume-command-only message. Each uses a Discord reply
   reference to the user message (or carries the same session).
3. Sessions are keyed per message chain: a non-thread message without a known
   reply target creates a fresh session key; replies resolve through a
   persisted message-id -> session-key map. Thread messages keep the thread id
   as key. Channel bindings still supply defaults.
4. Queue and concurrency key on the session key, so different tasks in one
   channel run in parallel while follow-ups to one session serialize.
5. Pending jobs persist session key and message id; old pending jobs fall back
   to the channel id.

## Scope

In: `bridges.ts` helpers/wiring, `bridge.test.ts`, `bridge.e2e.test.ts`,
`contract.md`, `docs/jarvis.md`, `docs/jarvis-smoke-tests.md`,
`docs/smoke-tests.md`, this plan.

Out: approval policy, privacy filter, harness argv templates, slash command
semantics beyond existing channel defaults.

## Steps

- [x] Add RED unit/e2e tests for understanding split, no read-back, reply refs,
      per-message sessions, follow-up resume, and parallel tasks.
- [x] Implement helper and bridge wiring.
- [x] Update contract/docs/smoke checks.
- [x] Run bun tests, live probes, refresh-config, jarvis restart.

## Verification

- `cd dot_local/share/jarvis && bun test`: 106 pass, 0 fail (431 expects).
- `jarvis test claude --plain`: STATUS PASS, RESUMED yes, edit allowed, sudo denied.
- `jarvis test opencode --plain`: STATUS PASS, RESUMED yes, edit allowed, sudo denied.
- `fish -ic refresh-config`: REFRESH COMPLETE.
- `jarvis restart`: applied live bridge.
