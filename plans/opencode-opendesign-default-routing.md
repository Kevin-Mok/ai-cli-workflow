# OpenCode OpenDesign default routing fix

## Purpose and observable outcome

Stop `ai-pace` from reverting the live OpenCode default to OpenCode Go. After
the fix, `oc`, the live `~/.config/opencode/opencode.json`, and the OpenCode
adapter all select `opendesign/deepseek-v4.1-flash-eco`, matching `handoff-sa`.

## Context and scope

- `dot_local/bin/executable_ai-pace` owns live OpenCode routing through
  `route_opencode()`, called by the fish `opencode` function and
  `ai-pace-sync.timer`.
- `dot_config/opencode/opencode.json` already pins the OpenDesign model in
  source.
- Fix scope: ai-pace OpenCode routing/role/adapter/context, related tests, fish
  function comments, postmortem and live apply.
- Non-goal: removing free Flash lane tracking or the explicit `ocf`/`ocd`
  aliases.

## Protected state

Pre-existing unrelated dirty work remains untouched: `docs/smoke-tests.md`,
`plans/termux-mobile-ai-pace-discord-usage.md`, `tests/test_ai_pace_mobile.py`,
the mobile/watch hunks in `dot_local/bin/executable_ai-pace` and
`tests/test_ai_pace_lanes.py`, plus untracked docs and stray files.

## Lookup record

Postmortem search `opencode config overwritten ai-pace route opencode-go` matched
`local-opencode-free-flash-failover-routing`; its remedy covers earlier
free/Go failover state, not this OpenDesign-default regression. Root cause was
confirmed directly in `route_knobs()` and visible live config timestamps.

## Checklist

- [x] Capture initial git state and protect unrelated dirty work.
- [x] Record living postmortem and plan.
- [x] Add/update regression tests and observe RED.
- [x] Change ai-pace OpenCode routing and role/adapter/context defaults.
- [x] Update fish function/template comments.
- [x] Run focused and broader regression suites.
- [x] Apply live script/config and verify live routing and smoke model.
- [x] Update postmortem, plan evidence, and commit/push.

## Verification

- RED: `test_route_overwrites_go_with_opendesign_and_reloads_once` failed before
  the fix because `route_knobs()` returned Free Flash/Go values instead of
  OpenDesign.
- GREEN: `tests.test_ai_pace_lanes.AiPaceRouteOpencodeTest` passed 4/4;
  `python3 -m unittest tests.test_ai_pace_lanes` passed 104/104;
  `python3 -m unittest tests.test_ai_pace_agy tests.test_ai_pace_mobile` passed
  19/19; `bash tests/test_handoff_sa.sh` passed 5/5.
- Live: `cmp` confirmed `~/.local/bin/ai-pace`,
  `~/.config/fish/functions/opencode.fish`, and
  `~/.config/opencode/opencode.json` match source after scoped apply.
  `ai-pace --route-opencode` and `ai-pace --sync-if-due` left all four knobs in
  `~/.config/opencode/opencode.json` at
  `opendesign/deepseek-v4.1-flash-eco`.
- Smoke: `fish -c 'opencode run --format json "Reply with exactly: OPENCODE_OK"'`
  returned `OPENCODE_OK`; `opencode session export
  ses_d66aba960ffequ9vwoz7qwTHTQ` showed `providerID: opendesign` and model id
  `deepseek-v4.1-flash-eco`.
- Postmortem ledger: `postmortem_memory.py check --postmortem
  docs/postmortem/2026-12-21-opencode-ai-pace-routed-to-go.md` returned
  `errors: []` and `missing_sources: []`.

## Progress and review notes

Fix implemented and verified. Explicit `ocf`/`ocd` overrides and free/Go lane
tracking remain; automatic default routing no longer switches away from
OpenDesign. Pre-existing mobile/watch staged and unstaged work was preserved.
