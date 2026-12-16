# ai-pace Claude Local Pace ExecPlan

**Goal:** Show Claude Pro pace from recent local Claude Code usage when
quota-axi's `burnMultiple` is missing or stale, projecting that usage toward the
Claude window reset date.

## Purpose And Observable Outcome

- Claude Pro `five_hour` / `seven_day` rows show a local fallback pace instead
  of `—`/`-` when quota-axi provides a fresh remaining percentage but no pace
  (for example, stale due to provider rate limiting).
- Local fallback uses Claude Code transcript token usage (`~/.claude/projects`)
  weighted by model family, calibrated against the current window's observed
  quota consumption. The burn multiple is recent consumption divided by the
  sustainable remaining allowance (`remaining_pct / days_left`), so a value
  above `1.0` projects exhaustion before reset.
- Existing fresh quota-axi pace values remain authoritative.

## Current Context And Scope

- Source: `dot_local/bin/executable_ai-pace` (`window_metric`, `build`).
- Usage loader: `dot_local/bin/ai_pace_history.py` beside `load_go_flash_spend`.
- Tests: `tests/test_ai_pace_lanes.py`.
- Docs: `docs/smoke-tests.md` ai-pace section and `README.md` if behavior is
  documented there.
- Protected dirty state: many unrelated modified/untracked files exist in the
  working tree; preserve them and stage/commit only task hunks if committing.

## Assumptions And Decisions

- Local transcripts cover the local Claude Code usage for the active windows;
  the observed quota percentage calibrates weighted tokens to quota percentage.
- Recent interval is the whole current `five_hour` window (already recent) and
  the last 24h for `seven_day`, capped by elapsed window time.
- Token weights use model-family API-equivalent relative rates (Opus 5x
  Sonnet, Haiku ~1/3x; cache read 0.1x input, cache write 1.25x input, output
  5x input). Calibration cancels the common scale; model mix still affects the
  recent share.
- Transcript duplicate assistant entries with the same message id are counted
  once.
- Fallback only fills a missing Claude `burn_multiple`; it does not override a
  fresh quota-axi pace value.

## Ordered Checklist

- [x] Add RED unittest coverage for transcript loading (dedupe, model weights,
  missing directory), stale-pace fallback burn/projection, and fresh-pace
  precedence.
- [x] Run focused tests and confirm expected missing-feature failures.
- [x] Implement `load_claude_usage` and `claude_local_pace`; wire into `build`
  only when Claude pace is absent.
- [x] Run focused tests to GREEN, compile check, full ai-pace lane tests, and
  live `ai-pace --json` / `--once --plain` verification.
- [x] Update smoke tests and record postmortem/plan evidence.
- [x] Verify installed `~/.local/bin/ai-pace` matches the source copy.

## Risks, Edge Cases, Rollback

- Missing/corrupt transcript directory must degrade to no fallback, not crash.
- Zero used percentage or zero local weighted usage cannot calibrate; leave
  burn `None`.
- Window elapsed/recent interval near zero returns `None` rather than infinity.
- Calibration assumes local transcripts include the current window's usage;
  stale/missing transcripts may bias the fallback. Fresh quota-axi pace wins.
- Rollback: remove the two helpers and build wiring; revert tests/docs.

## Verification

- RED then GREEN: `python3 -m unittest tests.test_ai_pace_lanes -v`.
- Compile: `python3 -m py_compile dot_local/bin/executable_ai-pace dot_local/bin/ai_pace_history.py`.
- Whitespace: `git diff --check`.
- Live: `ai-pace --json` shows non-null Claude fallback pace when stale;
  `ai-pace --once --plain` renders pace/status instead of `-`.

## Progress And Evidence

- Postmortem lookup: `postmortem_memory.py search "ai-pace Claude pace stale burnMultiple unknown"`
  returned only `local-ai-pace-daily-allowance-semantics` (remaining %/d semantics);
  no prior finding for missing/stale Claude pace fallback. Applicability: keep
  `%/d` displayed as remaining allowance while pace comes from burn multiple.
- Baseline live evidence: quota-axi Claude windows have `percentRemaining` 68%
  (5h) and 59% (7d) with `pace.burnMultiple = null`; `ai-pace --json` reported
  `burn_multiple: null` for both while local transcripts contained 3,443
  assistant usage rows (1,741 unique message ids) spanning Dec 12-16.
- Focused tests: `python3 -m unittest tests.test_ai_pace_lanes.AiPaceClaudeLocalPaceTest -v`
  passed 4/4 after RED captured the missing helpers.
- Full ai-pace suite: 76/77 passed; the sole error is pre-existing dirty work
  (`test_opencode_config_defaults_to_free_flash` reads deleted tracked
  `dot_config/opencode/private_opencode.json`), unrelated to this change.
- Live source verification: `ai-pace --json` reported Claude `five_hour`
  burn `0.4577` (`local-claude`, projected `36.9%`) and `seven_day` burn
  `0.2051` (`local-claude`, projected `46.9%`); `--once --plain` printed
  `push 4.9x` / `push 1.4x` pace advice instead of `—`.
- Installed copy check: `cmp -s dot_local/bin/executable_ai-pace ~/.local/bin/ai-pace`
  exited 0.
- Delivery milestone: `fix(ai-pace): project stale Claude pace from local usage`
  (scoped commit; pre-existing dirty tree changes excluded).
