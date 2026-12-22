# ai-pace compact table for zoomed terminals

## Purpose

At a zoomed kitty font size the wide dashboard no longer fits the window. It
used to fall straight from the full table to phone cards. Keep the table at
those widths instead: shrink the column gaps and drop the status words.

## Scope

- `dot_config/i3/config.tmpl`: Windows+A opens `kitty -o font_size=27 -e ai-pace`
  on workspace 4; the old Android File Transfer binding is commented out.
- `dot_local/bin/executable_ai-pace`: `render_wide(compact=True)`, and
  `render` tries the compact table before phone cards.
- `tests/test_ai_pace_mobile.py`: narrow-zoom tests in plain and colour mode.
- `docs/smoke-tests.md`: narrow-width expectations updated.

## Decisions

- Compact mode uses one space between columns and keeps the `Status` words
  (`Use first`, `Surplus`, `On pace`, `Throttle`) in plain and colour output;
  the later `Burn` column (one cell per window, `%/h` or `%/d`) brings the
  compact table to 88 columns.
- Order stays full table, compact table, phone cards. `--wide` still forces the
  full table and `--mobile` still forces cards.
- Measured on the live state: full table 93 columns, compact colour 84, compact
  plain 77, cards below that. After the `Burn` column merge and the `\u00b7 hold`
  suffix removal (2026-12-22): full 95, compact 88 in both modes.

## Checks

- [x] RED tests: render at `full - 1` columns and require a table that fits.
- [x] Implement compact gaps and glyph-only status column.
- [x] Focused `tests.test_ai_pace_mobile tests.test_ai_pace_lanes
      tests.test_ai_pace_agy`: 128 tests, OK.
- [x] Live pty run at 92, 90, 82 and 77 columns keeps the compact table; 76
      switches to phone cards.
- [x] Apply live copy with `chezmoi apply --no-tty ~/.local/bin/ai-pace`.
- [x] Windows+A live: i3 switches to workspace 4 and opens ai-pace at a 27pt
      baseline (16.07pt on the right screen); a screen capture shows the full
      table with `Use first`/`Surplus`/`On pace`/`Throttle` uncut. The first
      32pt pass clipped the right edge, so the override dropped to 27pt.
- [x] `python3 -B -m unittest tests.test_i3_ai_pace_binding`: 2 tests, OK.

## Risks and rollback

- Compact colour output loses the status words (`Use first`, `Surplus`), so the
  glyph and its colour carry that meaning. A reader who needs words can widen
  the window or use `--mobile`.
- Revert the commit and re-apply the live copy if the narrower table reads worse
  than cards.
