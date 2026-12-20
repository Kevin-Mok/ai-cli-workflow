# ai-pace hid OpenCode Go monthly burn and ignored 5h worst-window pace

## Symptom and impact

On 2026-12-20 the dashboard showed OpenCode Go `30d 35%` left with
`on pace 1.1x · hold` while `quota-axi` reported monthly `pace.status: ahead`,
`burnMultiple: 2.47`, and projected exhaustion on 2026-12-25 about 07:42Z.
The user nearly treated 35% left as safe because the displayed pace used only
local 1214 spend and ignored the live quota burn. Session windows such as Go 5h
were also excluded from lane pace and throttle status.

## Lookup and evidence

Postmortem lookup query `ai-pace Go monthly burn 1214` found no matching
finding; related `local-ai-pace-daily-allowance-semantics` only covers the
forward `%/d` display. `ai-pace --once --json` reported monthly
`remaining_pct 35`, `burn_multiple 1.13`, `pace_source 1214`, while
`quota-axi --json` reported monthly `percentRemaining 35`,
`burnMultiple 2.4707`, `status ahead`, and projected exhaustion. The local
1214-only DB spend was about $17.86 versus about $39 used of the $60 pool.

## Cause and remedy

`build()` in `dot_local/bin/executable_ai-pace` always replaced each Go
window's quota burn with `go_flash_burn_multiple()` when local 1214 spend
existed, and `lane_pace`/`limiting_window` ignored session windows. The fix
keeps the worse of live quota burn and local 1214 burn per Go window, uses
quota exhaustion when it applies, and computes lane pace/status from the worst
burn across all visible windows including 5h, while preserving expiring-window
rendering and THROTTLE priority.

## Verification

- RED: new regressions failed on monthly burn `0.0001` instead of `2.47` and
  rolling burn `0.0` instead of `3.0`; then `python3 -m unittest
  tests.test_ai_pace_lanes tests.test_ai_pace_agy` passed 91 tests with only
  the pre-existing unrelated missing `dot_config/opencode/opencode.json` error.
- Live `ai-pace --once --details --plain` after applying reports OpenCode Go
  `Throttle`, `2.5x fast · ease off`, `30d 35%`, matching quota-axi burn.
- Remaining limit: the deleted `dot_config/opencode/opencode.json` keeps
  `test_opencode_config_defaults_to_go_flash` failing until that unrelated
  work is restored.

## Learning

No new generalized finding: the specific ai-pace local/override gap is
recorded as `local-ai-pace-worst-window-burn` in operational drift. General
evidence-before-completion and comparison-of-overlapping-source rules already
apply.
