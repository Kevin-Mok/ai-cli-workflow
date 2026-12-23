# Route OpenCode subagents to free 1214 while the pool is open

## Purpose and observable outcome

The `sa` subagents (`general` and `explore`) run on 1214 free
(`opencode/deepseek-v4.1-flash-free`) whenever `ai-pace` reports the free Flash
pool open, so paid 1214 eco spend stops paying for subagent work. The editor
`model`, `small_model`, and plan-card workers stay on
`opendesign/deepseek-v4.1-flash-eco`. When the free pool is not open
(`free_flash.enabled == false`, catalog miss, quota exhaustion, buffer, or
`AI_PACE_FREE_FLASH=off`), both subagent knobs fall back to eco.

## Context and scope

- `route_knobs()` in `dot_local/bin/executable_ai-pace` pin all four
  `ROUTE_KNOBS` to eco after the 2026-12-21 routing postmortem.
- `dot_config/opencode/opencode.json` pins `agents.general` and
  `agents.explore` to eco.
- User asked for free `sa` after noticing `oc-free` at `0/12.6M` while `od` sat
  at 7d 81%.
- Scope: `route_knobs`, source OpenCode config, focused tests, AGENTS/README/
  smoke expectations, live apply.
- Non-goal: `handoff-sa`/`xqc-swarm` plan-card workers, `ocf`/`ocd` aliases, or
  the free-flash-failover plugin (user chose OpenCode agent knobs only).

## Protected state

Working tree was clean at start (`git status --short` empty).

## Lookup record

Postmortem search `opencode default routing free flash` matched
`docs/postmortem/2026-12-21-opencode-ai-pace-routed-to-go.md`, which pinned eco
"regardless of the advisory free Flash pool". This plan deliberately narrows
that decision to the editor and small-model knobs.

## Risks

Free Flash has `200k` context / `32k` output versus eco `1M` / `384k`, so long
subagent tasks compact earlier. Fallback to eco keeps output sane when the free
pool closes mid-session; per-session model choice is fixed at session start.

## Checklist

- [x] Add/adjust focused tests and observe RED.
- [x] Change `route_knobs` and the source OpenCode config.
- [x] Update AGENTS subagent line, README routing text, smoke test expectations.
- [x] Run focused and broader regression suites.
- [x] Apply live `ai-pace` and `opencode.json`, verify live knobs and smoke run.
- [ ] Commit and push.

## Verification

- RED: with tests updated first, `python3 -m unittest tests.test_ai_pace_lanes`
  failed 3 tests (`test_opendesign_is_default_while_free_pool_tracks`,
  `test_subagent_knobs_use_free_flash_only_while_pool_open`,
  `test_route_overwrites_go_with_opendesign_and_reloads_once`) because
  `route_knobs` still returned eco for the subagent knobs.
- GREEN: `python3 -m unittest tests.test_ai_pace_lanes` -> 109 OK.
- Broader: `python3 -m unittest tests.test_ai_pace_lanes tests.test_ai_pace_agy
  tests.test_ai_pace_mobile tests.test_setup_opendesign` -> 137 OK, 1 failure
  (`test_cards_name_every_lane_and_keep_model_and_quota`, expecting
  `gpt-6-luna`) that also fails at `HEAD` with these changes stashed, so it is
  pre-existing and unrelated. `bash tests/test_handoff_sa.sh` -> PASS 5/5.
- Live: `chezmoi apply --force ~/.config/opencode/opencode.json
  ~/.local/bin/ai-pace`, `cmp` confirmed both live copies match source,
  `ai-pace --route-opencode` exited 0 and live config reads `model`/`small_model`
  eco and `agents.general`/`agents.explore` free (`.free_flash.enabled == true`,
  source `cache`).
- Smoke: `opencode run -m opencode/deepseek-v4.1-flash-free "Reply with exactly:
  GO-FREE-218"` printed `GO-FREE-218`. A general subagent run produced child
  session `ses_d5bc48803ffeT1cP2cG9CjsLPD` with agent `general` and model
  `{"id":"deepseek-v4.1-flash-free","providerID":"opencode"}` under an eco
  `build` parent, which proves the new routing at runtime.

