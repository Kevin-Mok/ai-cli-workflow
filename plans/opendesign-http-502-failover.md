# OpenDesign HTTP 502 failover to OpenCode Go 1214 low

## Purpose and observable outcome

When a top-level OpenCode session using the `opendesign` provider hits a
provider request failure with HTTP 502, stop retrying OpenDesign and continue
the same session on `opencode-go/deepseek-v4.1-flash` with variant `low`
(DeepSeek V4.1 Flash 1214 OpenCode Go · low).

## Context and scope

- Source config: `dot_config/opencode/opencode.json` defaults OpenCode and its
  subagents to `opendesign/deepseek-v4.1-flash-eco`.
- Existing pattern: `dot_config/opencode/plugins/free-flash-failover.js`
  subscribes to `session.execution.failed` / `session.idle`, switches the
  top-level session model through the OpenCode CLI API, and prompts it to
  continue.
- New scope: `dot_config/opencode/plugins/opendesign-failover.js`,
  `tests/test_opendesign_failover.py`, OpenCode docs/smoke guidance.
- Non-goals: changing the default `opendesign` route, changing free-flash
  failover, or routing `ai-pace` globally away from OpenDesign.

## Decisions

- Trigger only for top-level sessions whose model provider is `opendesign`.
- Match HTTP 502 by `status == 502` or an HTTP 502 message naming
  `open-design.ai`, so unrelated 502s and other provider errors do not switch.
- Veto OpenDesign 502 retries through the OpenCode `retry` hook when available,
  so fallback starts immediately instead of waiting through retry delays.
- On `session.execution.failed` / `session.idle`, switch the session to
  `opencode-go/deepseek-v4.1-flash` variant `low`, send a continue prompt, and
  do not run `ai-pace --route-opencode` (keeping the OpenDesign default).

## Checklist

- [x] Record initial git state and protect unrelated dirty work.
- [x] Add failing tests for 502 matching, newest failed idle selection, plugin
  shape, retry-hook veto, session switch/continue, non-OpenDesign ignore, and
  lookup failure logging; observe RED.
- [x] Implement `opendesign-failover.js`.
- [x] Update README and smoke-test guidance.
- [x] Run focused and related regression tests, syntax checks, diff checks.
- [x] Apply live with `refresh-config` (or scoped apply if blocked), verify live
  plugin copy and active plugin status.

## Risks and rollback

- OpenCode retry hook availability can vary; the plugin guards hook
  registration and still falls back on execution failure events.
- Error matching is heuristic over OpenCode structured errors.
- Rollback: remove the plugin source, apply live, remove its file from the live
  plugins directory if refresh excludes removals, and run
  `opencode service restart`.

## Progress and verification evidence

Initial state: existing unrelated dirty work in `AGENTS.md`, `README.md`,
`docs/agy-runner.md`, `docs/smoke-tests.md`,
`dot_agents/skills/feedback-memory/feedback.log`,
`dot_local/bin/executable_ai-pace`, `tests/test_ai_pace_agy.py`,
`tests/test_ai_pace_lanes.py`, plus untracked `docs/command-code.md`, `os`,
`subprocess`, and `sys`. Preserve them and stage only this task's files.

Verification evidence:
- RED: `python3 -m unittest tests.test_opendesign_failover` failed with
  `ERR_MODULE_NOT_FOUND` for `opendesign-failover.js` (4 failures, 6 errors).
- GREEN: `python3 -m unittest tests.test_opendesign_failover tests.test_free_flash_failover`
  ran 16 tests, all OK; `node --check dot_config/opencode/plugins/opendesign-failover.js`
  exited 0.
- Live: `chezmoi apply ~/.config/opencode/plugins/opendesign-failover.js` put
  the file in place (`cmp` exit 0), `opencode service restart` succeeded, and
  `opencode api get /api/plugin` listed `['free-flash-failover',
  'opendesign-failover']`.
