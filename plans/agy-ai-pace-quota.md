# Add Antigravity Quota Lane To ai-pace

## Purpose And Outcome

Expose Google Antigravity (`agy`) quota windows in `ai-pace` using the existing
`quota-axi` `agy` provider. The lane shows Gemini, Claude/GPT, Argon, and
model-scoped windows when available. When `agy` is uninstalled or not running,
the lane stays hidden with no fake quota.

## Current Context And Scope

- `quota-axi 0.1.74` supports `--provider agy`; `quota-axi --json` includes an
  `agy` entry with `notSetUp: true` and `windows: []` when `agy` is absent.
- Live probe currently reports `Antigravity/agy is not running` and
  `agy CLI is not installed`; no numeric quota available.
- In scope: `dot_local/bin/executable_ai-pace` lane registration, window labels,
  session/weekly metadata, use-now model, focused tests, docs/plan updates.
- Out of scope: changing editor/planning/vision/overflow routing, adding agy to
  `fm-model-router`, installing `agy`, or inventing quota values.

## Assumptions And Decisions

- `quota-axi` owns provider probing and normalized window IDs:
  `gemini_5h`, `gemini_weekly`, `claude_gpt_5h`, `claude_gpt_weekly`,
  `gemini_argon_5h`, `gemini_argon_weekly`, and `model:<slug>` fallback.
- Unknown `agy` windows other than `model:*` stay ignored; logged names are
  bounded to the documented provider shape.
- Antigravity is read-only quota visibility; existing model recommendations do
  not switch to Gemini automatically.
- Best-for label is `Helium worker`; use-now label is `gemini-helium-high`.

## Implementation Checklist

- [x] Add failing tests for agy lane windows, model fallback windows, hidden
  unavailable lane, and unchanged existing roles.
- [x] Confirmed live `quota-axi --provider agy --full --json` output is
  unavailable with zero windows.
- [x] Implement `agy` lane in `dot_local/bin/executable_ai-pace`.
- [x] Update docs/smoke notes if needed; verify with focused and full tests.
- [ ] Apply scoped chezmoi deploy of `ai-pace`.

## Risks, Edge Cases, Rollback

- Preserve unrelated dirty worktree files.
- Mixed Gemini and Claude/GPT windows share one lane; worst-window status may
  throttle the lane if any Antigravity group is low.
- Unavailable provider must not render blank rows or emit throttle warnings.
- Rollback: remove the `agy` lane/spec/helpers and tests; no config migration.

## Verification

- `python3 -B -m unittest tests.test_ai_pace_agy -v`
- `python3 -B -m unittest tests.test_ai_pace_lanes -v`
- `ai-pace --once --plain` and `ai-pace --json` show no fake agy data while
  `quota-axi --provider agy --full --json` stays unavailable.

## Progress

- [x] Discovered `quota-axi` already supports `agy`.
- [x] Live account login completed after Google verification; `agy 1.6.1`
  signed in and `quota-axi --provider agy --full --json` returned
  `gemini_weekly` plus `quotaSemantics.status: known`.
- [x] Live `agy-runner --smoke --plain` and setup capture passed
  (`~/.cache/agy-runner/live-20261220T220657Z`).
- [x] Implemented grouped and `model:*` agy windows in `ai-pace`; unavailable
  providers stay hidden, no routing roles changed.
- [x] Focused tests pass: `tests.test_ai_pace_agy` (5) and
  `tests.test_ai_pace_lanes` (79 pass; 1 unrelated pre-existing error because
  the dirty worktree deleted `dot_config/opencode/opencode.json`).
- [x] Live source render showed `Antigravity | Helium worker |
  gemini-helium-high | Gemini 7d 96% | Throttle` from real quota-axi output.
- [x] Applied scoped chezmoi deploy; live `ai-pace --once --plain` shows the real `Antigravity` lane.
- [x] Fixed early-cycle projection noise: `projectionConfidence: "early"`
  runway projections no longer mark a window exhausted or supply a burn
  multiple, so a 96%-remaining weekly window stays `On pace` instead of
  `Throttle` with `ease off`. Added
  `test_early_projection_does_not_throttle_or_warn`.
- [x] Follow-up: early projections still set pace/throttle. `early_burn_multiple`
  floors elapsed time (one day for multi-day windows) so 30% used in 43m shows
  `2.1x fast` and `Throttle` while 4% used stays non-throttled (`push 3.6x`).
  RED failed on `burn_multiple None`/`ON PACE`; `python3 -m unittest
  tests.test_ai_pace_agy tests.test_ai_pace_lanes` passed 95/95. Live source
  render showed `Antigravity ... Gemini 7d 70% 2.1x fast · ease off Throttle`.
