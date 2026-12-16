# Volmix btop-style horizontal volume bars

## Summary

Replace tall alsamixer-style columns in `volmix` with btop-inspired horizontal
meters: one row per app with icon, name, a green-to-yellow-to-red gradient bar,
and the percentage on the right. Preserve existing volume, mute, output toggle,
scroll, and hover behavior with row-based mouse targeting.

## Decisions

- Use full-width horizontal meters on one row per app instead of 3-cell columns.
- Fill with 256-color gradient cells when the terminal supports 256 colors;
  fall back to green/yellow/red pairs in 8-color terminals and `#`/`-` in
  `--plain` mode.
- Highlight the selected app name in reverse video; show muted rows dimmed with
  red percentage and `M`.
- Map mouse hover and wheel by row; click a bar to set volume by horizontal
  position.
- Keep vertical scrolling for long app lists and existing key bindings.
- Update README, audio docs, and smoke test in the same change.

## Checklist

- [x] Add failing tests for row geometry, gradient, bar cells, row hover, and
  horizontal click mapping.
- [x] Implement horizontal rows and 256-color gradient with basic-color and
  plain fallbacks.
- [x] Update docs, smoke test, and installed `/home/kevin/scripts/volmix`.
- [x] Run focused tests, compile check, PTY visual check with tmux, and
  `refresh-config`.

## Verification

- `python3 -m unittest tests/test_volmix.py` — RED: 5 expected failures/errors
  for missing horizontal-bar API; GREEN: 14 tests passed, exit 0.
- `python3 -m py_compile scripts/executable_volmix` — exit 0.
- tmux PTY capture at 100x20 confirmed horizontal rows, gradient color codes,
  and percentage beside bars.
- `python3 scripts/executable_volmix --list --plain` — lists all rows.
- `cmp -s ~/scripts/volmix scripts/executable_volmix` — installed copy matches.
- `fish -c refresh-config` — REFRESH COMPLETE, exit 0.

## Progress

Implemented and verified. Unrelated pre-existing dirty files, including the
mosh smoke-test hunk, remain unstaged.
