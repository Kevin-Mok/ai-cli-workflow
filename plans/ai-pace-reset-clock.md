# ai-pace Reset Clock Labels ExecPlan

**Goal:** Show reset wall-clock labels for non-session `ai-pace` quota windows
(for example `6pm tmr`) in the dashboard `Resets` column, matching Claude-style
human reset times while keeping 5h windows relative (`in 18m`).

## Purpose And Observable Outcome

- Dashboard `Resets` column for the lowest-remaining window uses local Toronto
  clock labels when that window is not a 5h session: same day `6:30pm`,
  tomorrow `6pm tmr`, later within the week `Thu 12pm`, beyond the week
  `Dec 24 6pm`.
- If the lowest-remaining window is a session window (`five_hour` / `rolling`),
  or no reset timestamp exists, current relative/em-dash behavior stays.
- Machine JSON `resets_in`, warning text, free-pool rows, and `--details`
  timestamps remain unchanged.

## Current Context And Scope

- Source: `dot_local/bin/executable_ai-pace` (`window_metric`, `render`).
- Tests: `tests/test_ai_pace_lanes.py`.
- Docs: `README.md` ai-pace paragraph and `docs/smoke-tests.md` ai-pace checks.
- Protected dirty state: `data/usage-history.json`, `scripts/executable_volmix`
  are unrelated and must stay un-staged.

## Assumptions And Decisions

- "Local" means the existing `TORONTO` timezone used by `ai-pace` and
  `zai-quota`.
- Lowercase clock/`tmr` matches user example `6pm tmr`; omit `:00` minutes.
- Day labels use weekday abbreviation for 2-6 days ahead and `Mon D` date for
  7+ days ahead.

## Ordered Checklist

- [x] Add RED tests for formatter same-day/next-day/weekday/date cases and
  table rendering (7d clock label, 5h relative unchanged).
- [x] Run focused tests and confirm expected missing-feature failures.
- [x] Add formatter helper and use it for non-session `Resets` cells.
- [x] Run focused tests, compile, full ai-pace lane suite, and live output check.
- [x] Update README and smoke tests; run refresh-config to install script.

## Risks, Edge Cases, Rollback

- Midnight/timezone boundary uses Toronto calendar dates, not UTC.
- Past timestamps show today's clock without negative suffix.
- Rollback: remove helper and table branch; revert tests/docs.

## Verification

- RED then GREEN: `python3 -m unittest tests.test_ai_pace_lanes -v`.
- Compile: `python3 -m py_compile dot_local/bin/executable_ai-pace`.
- Whitespace: `git diff --check`.
- Live: `ai-pace --once --plain` shows clock labels on non-session Resets rows.

## Progress And Evidence

- RED: focused suite failed with missing `format_reset_clock` and table still
  showing `in 1d 6h`.
- GREEN: `python3 -m unittest tests.test_ai_pace_lanes.AiPaceResetClockTest -v`
  passed 2/2; full `tests.test_ai_pace_lanes` passed 79/79; `py_compile` and
  `git diff --check` passed.
- Live verification: `fish -c refresh-config`, `cmp -s` passed, and
  `ai-pace --once --plain` showed OpenCode Go `Sun 7pm`, Z.ai `Sun 4pm`,
  Codex `Jan 11 11:14am`, while Claude 5h stayed `in 15m` and OpenCode Free
  stayed `in 24m`.

## Review Notes

- `resets_in` JSON/warning values remain durations; only dashboard `Resets`
  cells for non-session windows use clock labels.
