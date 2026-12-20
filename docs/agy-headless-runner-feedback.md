# Feedback: Antigravity CLI headless runner proposal

Paste-back review of the 2026-12-20 `agy` / Gemini Helium integration
requirements.

**Verdict:** direction is sound. Use the unmodified `agy -p` CLI, keep OAuth out
of the wrapper, preflight login/models/quota, and fail over through the existing
routing chain. Do not default to permission bypass.

## Findings

1. **Direct CLI only is right.** Wrapping `agy` as a raw OpenAI/Anthropic proxy
   or extracting OAuth tokens is brittle and unnecessary. The supported
   headless interface already returns status, response, and usage metadata.
2. **Preflight ordering matters.** Check `agy` install, `agy login --status`,
   `agy models`, and `agy usage --json` before invoking `agy -p`. Bound every
   probe with a timeout so an auth prompt cannot hang a worker.
3. **Quota JSON is the main live unknown.** `agy usage --json` field shapes may
   differ from the fake fixture. Verify the real payload before trusting
   percentage/threshold parsing. Fail closed to fallback on non-zero exit,
   non-`SUCCESS` status, exhausted text, or unknown shape.
4. **Failover target exists.** `fm-model-router --run -- <prompt>` is installed
   and invokes `opencode run --model <routed>` with its own paid fallback. The
   wrapper passes the prompt unchanged and logs outcomes without prompt text.
5. **Model default is appropriate.** `gemini-helium-low` is the default;
   `gemini-helium-high` and `gemini-helium-xhigh` are available when more depth
   is needed.
   Avoid `low` on unfamiliar code.
6. **Permissions stay narrow.** No `--dangerously-skip-permissions`; expose
   `--sandbox` and `--settings`, and document scoped `permissions.allow`
   examples for `~/.gemini/antigravity-cli/settings.json`. No local settings
   file exists yet, so nothing was auto-applied there.
7. **Timeout has two layers.** Forward `--print-timeout` and enforce a wrapper
   deadline plus heartbeat so a hung CLI is killed and reported.
8. **Smoke coverage is split.** `agy-runner --smoke --plain` checks login,
   model availability, exact `OK` response, and `SUCCESS` status while skipping
   quota. The raw `agy -p ...` smoke command remains the direct contract check.

## Local status

- Implementation already present in the worktree:
  `dot_local/bin/executable_agy-runner`, `tests/test_agy_runner.py`,
  `docs/agy-runner.md`, and `plans/agy-headless-runner.md`.
- Offline fake-`agy` suite: 21 tests pass.
- Deployed `~/.local/bin/agy-runner` matches repository source.
- Live smoke is blocked: `agy` is absent from `PATH`, and
  `~/.gemini/antigravity-cli/settings.json` does not exist.
- Raw smoke command exits `127` with `agy: command not found`.

## Follow-up

1. Install Antigravity CLI, run `agy login`, then verify `agy login --status`,
   `agy models`, and `agy usage --json` against live output.
2. Adjust quota/model parsers if the live schema differs from fixtures.
3. Run `agy -p "Reply with exactly: OK" --model gemini-helium-low --output-format json`
   and `agy-runner --smoke --plain`; both must exit `0` with `SUCCESS`.
