# ai-pace burn-rate columns and readable status

## Purpose

The wide table crammed the daily allowance and its hourly equivalent into the
`Pace` cell (`push 12x · 13.2%/d · 0.55%/h`) and had to fall back to a
glyph-only `Status` column at zoomed widths, so the status words were cut off.
Split the two rates into their own columns and keep `Status` readable.

## Scope

- `dot_local/bin/executable_ai-pace`: new `%s%/h` (`5h burn`) and `%.1f%%/d`
  (`Day rate`) columns in `render_wide`, full status words in every table mode,
  `rate_cells()` helper, `hour`/`day`/`rate_burn` row fields in
  `assemble_rows`.
- `tests/test_ai_pace_lanes.py`, `tests/test_ai_pace_mobile.py`: row fields and
  narrow-zoom expectations.
- `docs/smoke-tests.md`: table and zoom smoke expectations.
- `plans/ai-pace-compact-zoom-table.md`: compact decisions corrected.

## Decisions

- The allowance window's `sustain_pct_day` still drives both columns; the hourly
  value is the existing `pct_per_hour` split of it. Both cells sit on the
  allowance window's own line; every other window line leaves them blank.
- The fire glyph and the `· %/d · %/h` suffix leave the `Pace` cell entirely;
  colour on the rate cells carries the burn signal.
- `Status` prints `STATUS_TEXT` words in the full and compact table and in plain
  output; the status glyph column is gone. The emoji saved three columns, which
  is what makes the words fit at 106 columns.
- Compact mode keeps one-space gaps: full table 112 columns, compact 104, phone
  cards below 104. Measured against the live state on 2026-12-22.

## Checks

- [x] `python3 -B -m unittest tests.test_ai_pace_lanes tests.test_ai_pace_mobile
      tests.test_ai_pace_agy tests.test_i3_ai_pace_binding`: 132 tests, OK.
- [x] Live render at 106 columns (the zoomed kitty window width) picks the
      compact table at 104 columns with `Surplus`, `On pace`, `Throttle` words
      and `0.55%/h` / `13.2%/d` in their own columns.
- [x] Render at 140 columns keeps the full table at 112 columns.
- [ ] Apply the live copy with `chezmoi apply --no-tty ~/.local/bin/ai-pace`.

## Risks and rollback

- Two extra columns make the compact table wider (96 → 104), so windows under
  104 columns now go straight to phone cards.
- Revert the commit and re-apply the live copy to return to the combined
  `Pace` allowance suffix and glyph-only compact status.
