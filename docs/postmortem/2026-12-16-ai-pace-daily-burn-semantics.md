# ai-pace daily burn showed cycle average instead of remaining allowance

- Date: 2026-12-16
- Status: verified_fix (2026-12-16)
- Root-cause confidence: confirmed
- Component: `dot_local/bin/executable_ai-pace`
- Scope: quota table `%/d` value for non-Go lanes

## Symptom

`ai-pace` showed `🔥 6.4%/d` for Claude Pro with 63% left and reset in
`1d 5h`. The value conflicted with the displayed reset horizon: the remaining
pool supports about 51.3% per day, not 6.4% per day.

## Evidence

- Live `ai-pace --json` at 2026-12-16 showed Claude `seven_day` remaining
  `63.0%`, `days_left` `1.2288`, and `sustain_pct_day` `51.2714`, while
  `render` printed `6.4%/d`.
- The prior `lane_daily_burn` helper divided consumed quota
  (`100 - remaining_pct`) by elapsed cycle days (`7 - days_left`), producing
  `37 / 5.771 = 6.4%/d`. That is historical average burn since reset, not the
  daily rate available until reset.
- Postmortem-memory lookup for `ai-pace daily burn percent wrong reset` found no
  applicable prior finding; existing `local-quota-reset-jitter-anchor` is about
  reset-jitter anchors, not the displayed rate.

## Cause

The per-lane `%/d` line reused the historical cycle-burn formula after the
"show daily burn for every lane" change. The existing `window_metric` already
computed `sustain_pct_day = remaining_pct / days_left`; the display ignored it.

## Fix

`lane_daily_allowance` now selects each lane's longest window and returns its
`sustain_pct_day`. `render` prints that remaining daily allowance as `%/d`.
Regression tests cover trigger fixtures, the Claude 63%/1d5h case, and a
zero-remaining case.

## Verification

- `python3 -m unittest tests.test_ai_pace_lanes` passed 63 tests; the remaining
  `test_opencode_config_defaults_to_free_flash` error is pre-existing dirty work
  (deleted tracked `dot_config/opencode/private_opencode.json`), unrelated to
  this change.
- Focused tests assert Claude `63%` left with reset in `29h` renders `52.1%/d`
  and not `6.4%/d`.

## Remaining limits

The `%/d` value is a forward remaining-pool allowance over the longest window.
It intentionally differs from quota-axi's `burnMultiple` push advice and from
OpenCode Go's historical `daily_burn_pct` debug/guardrail value.
