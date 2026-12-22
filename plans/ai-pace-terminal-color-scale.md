# ai-pace terminal color scale and opaque dashboard

## Purpose

Make the `ai-pace` dashboard readable on red black wallpapers. Replace pywal ANSI
colors with a fixed truecolor palette, paint an own dark background, and make the
current kitty window opaque while the live dashboard runs.

## Scope

- `dot_local/bin/executable_ai-pace`: truecolor palette and painted background
  in `render`; full screen background fill in `watch_dashboard`; temporary kitty
  opacity 1.0 with restore on exit and across script reload.
- `tests/test_ai_pace_lanes.py`: RED/GREEN tests for palette, background fill,
  plain/NO_COLOR preservation, and kitty opacity restore.
- `docs/smoke-tests.md`, `README.md`: document color scale and opaque behavior.
- Plan and any required postmortem-memory note stay with the change if needed.

## Decisions

- Background `#0E1116`, foreground `#E6EDF3`, dim `#8B949E`, green `#39D353`,
  yellow `#E3B341`, red `#FF6B6B`, cyan `#58A6FF`. Explicit RGB stops red pywal
  themes from recoloring semantic columns.
- Color scale: green = push / surplus / on pace; yellow = hold / low headroom;
  red = ease off / throttle / exhausted.
- Numeric `Left`, `Resets`, `Pace` and `Burn` columns each use their own
  spreadsheet-style per-column heat scale over the values actually printed: the
  column's highest value is green and its lowest red, through yellow and orange.
  `Pace` ranks its printed push multiples (so `push 33x` is greenest and
  `on pace 1.0x` reddest), and `Resets` ranks its printed durations so the
  soonest reset is red. A column with a single value keeps the semantic
  threshold colour, and the `Status` column keeps its semantic mapping.
- TTY color output paints its own dark background. Live watch fills every row to
  terminal width and height. Plain and `NO_COLOR` output stays free of ANSI.
- When `KITTY_LISTEN_ON`, `KITTY_WINDOW_ID`, and `kitten` are available in a
  TTY color dashboard, read current OS-window opacity, set 1.0, and restore the
  prior value on exit. Preserve prior opacity in an env var across watch reload.
  `AI_PACE_NO_KITTY_OPAQUE=1` disables the opacity change. Failures are silent.

## Checks

- [x] Add RED tests for truecolor palette, background painting, plain output,
      and kitty opacity enter/restore.
- [x] Implement palette, render background, watch fill, kitty opacity helper.
- [x] Add RED tests for the per-column heat scale, then implement `scale_style`,
      `style_rgb`, and `cell_pct`, ranking each column by its printed values.
- [x] Run focused `tests.test_ai_pace_lanes` and broader ai-pace tests.
- [x] Update README and smoke tests; apply live via chezmoi.
- [x] Live-check `ai-pace --once --plain`, TTY output, and interactive watch.

## Verification evidence

- `python3 -B -m unittest tests.test_ai_pace_lanes tests.test_ai_pace_agy`:
  101 tests, OK.
- Live kitty probe lifted opacity from `0.7` to `1.0` and restored `0.7`;
  `AI_PACE_KITTY_PRIOR_OPACITY` was removed after restore.
- `script` TTY snapshot with `NO_COLOR` unset emitted 57 dashboard background
  lines, 15 green and 13 red foreground spans, and zero legacy ANSI `\x1b[32m`.
- `chezmoi apply --no-tty ~/.local/bin/ai-pace` then `cmp` confirmed live copy
  matches source; `--once --plain` output stayed ANSI-free.

## Risks and rollback

- Kitty opacity is per OS window. Restore must run on Ctrl-C, normal return, and
  reload. Skipping opacity when already 1.0 avoids clobbering user settings.
- Revert the focused commit and re-apply live config if semantic colors or
  opacity handling regress.

## Progress

- [x] Reproduced red-on-red cause in pywal palette and 0.7 kitty opacity.
- [x] RED tests.
- [x] Implementation and verification.
