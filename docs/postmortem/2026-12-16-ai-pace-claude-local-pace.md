# ai-pace Claude pace blank when quota pace is stale

- Date: 2026-12-16
- Status: verified_fix (2026-12-16)
- Root-cause confidence: confirmed
- Component: `dot_local/bin/executable_ai-pace`
- Scope: Claude Pro `five_hour` / `seven_day` pace fallback

## Symptom

`ai-pace` rendered `-` in the Claude Pro pace column when quota-axi returned
fresh remaining percentages but `pace.burnMultiple: null` (for example because
the Claude quota pace endpoint was stale or rate limited).

## Evidence

- Live `quota-axi --json` had Claude `five_hour` 68% and `seven_day` 59%
  remaining with `pace: {"status": "unknown", "reason": "stale"}` and provider
  error `"Claude quota endpoint rate limited"`; `ai-pace --json` showed
  `burn_multiple: null` for both windows.
- `window_metric()` only copied `win["pace"]["burnMultiple"]` and had no
  fallback when that value was missing.
- Local Claude Code transcripts under `~/.claude/projects/**/*.jsonl` contained
  1,741 unique assistant usage records across Dec 12-16.
- Postmortem-memory lookup for
  `ai-pace Claude pace stale burnMultiple unknown` returned only the daily
  allowance semantics finding; no prior fix existed for this gap.

## Cause

The Claude lane depended entirely on quota-axi's `burnMultiple`. Local Claude
transcript usage existed but was never converted into a window burn projection.

## Fix

`load_claude_usage()` deduplicates assistant message IDs, excludes
`<synthetic>` entries, and weights input/cache/output tokens by model family
(Opus/Sonnet/Haiku). `claude_local_pace()` calibrates recent weighted usage
against the observed quota percentage consumed in the current window, divides
by the elapsed recent interval (whole `five_hour` window or capped at 24h for
`seven_day`), and compares that rate to the sustainable remaining allowance
(`remaining_pct / days_left`). A fresh non-null quota-axi `burnMultiple` still
wins; missing transcripts degrade to unknown.

## Verification

- `python3 -m unittest tests.test_ai_pace_lanes.AiPaceClaudeLocalPaceTest -v`
  passed 4/4, covering dedupe/model weights, stale fallback projection,
  fresh-pace precedence, and missing transcripts.
- `python3 -m unittest tests.test_ai_pace_lanes -q` passed 76/77; the remaining
  error is pre-existing dirty work unrelated to this change (deleted tracked
  `dot_config/opencode/private_opencode.json`).
- Live `ai-pace --json` / `ai-pace --once --plain` showed numeric local pace
  and push advice instead of `—`.

## Remaining limits

Calibration assumes local transcripts cover the current window's usage; stale
or missing transcript history can bias the fallback. Fresh quota-axi pace
overrides it, and zero used percentage or zero weighted usage leaves burn
unknown.
