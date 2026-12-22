# ai-pace burn-rate columns and readable status

## Purpose

The wide table crammed the daily allowance and its hourly equivalent into the
`Pace` cell (`push 12x · 13.2%/d · 0.55%/h`) and had to fall back to a
glyph-only `Status` column at zoomed widths, so the status words were cut off.
Split the two rates out of `Pace` and keep `Status` readable. A later request
merged them into one `Burn` column that still shows each window's own rate.

## Scope

- `dot_local/bin/executable_ai-pace`: one `Burn` column in `render_wide`
  holding `%s%/h` for session windows and `%.1f%%/d` for long windows, full
  status words in every table mode, `rate_cells()` helper, `rate`/`rate_burns`
  row fields in `assemble_rows`.
- `tests/test_ai_pace_lanes.py`, `tests/test_ai_pace_mobile.py`: row fields and
  narrow-zoom expectations.
- `docs/smoke-tests.md`: table and zoom smoke expectations.
- `plans/ai-pace-compact-zoom-table.md`: compact decisions corrected.

## Decisions

- The one `Burn` cell follows the window on its line: a session window uses its
  own `sustain_pct_day` (remaining quota ÷ hours to its reset) on the `5h` line,
  while a long window uses its own value (`%/d`) on that window's line (`7d`,
  and also `30d`/`720h` where a lane has one).
- The fire glyph and the `· %/d · %/h` suffix leave the `Pace` cell entirely;
  colour on the rate cells follows each window's own `burn_multiple`.
- `Status` prints `STATUS_TEXT` words in the full and compact table and in plain
  output; the status glyph column is gone. The emoji saved three columns, which
  is what makes the words fit at 106 columns.
- Compact mode keeps one-space gaps: full table 95 columns, compact 88, phone
  cards below 88. Measured against the live state on 2026-12-22.
- `Pace` prints the rate word only (`on pace 1.0x`, `2.5x fast`); the trailing
  `\u00b7 hold` / `\u00b7 ease off` advice suffix is gone, which narrows `Pace`.

## Checks

- [x] `python3 -B -m unittest tests.test_ai_pace_lanes tests.test_ai_pace_mobile
      tests.test_ai_pace_agy tests.test_ai_pace_start_clock
      tests.test_i3_ai_pace_binding`: 148 tests, OK.
- [x] Full render fits any width from 95 columns up with `Surplus`, `On pace`,
      `Throttle`/`Use first` words and `24.2%/h` on the `5h` lines, `16.1%/d` on
      `7d` lines.
- [x] Under 95 columns it keeps the compact table at 88 columns; below 88 it
      falls to phone cards.
- [x] Apply the live copy with `chezmoi apply --no-tty ~/.local/bin/ai-pace`;
      live `ai-pace --once` matches the repo.

## Risks and rollback

- The single `Burn` column is one column wider than the old `Pace`-only table
  (88 compact, 95 full), so windows under 88 columns go straight to phone cards.
- Revert the commit and re-apply the live copy to restore the `Pace` allowance
  suffix with no `Burn` column.
