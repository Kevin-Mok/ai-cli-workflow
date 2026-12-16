# Volmix cava-style playing indicator

## Purpose

Make playing applications obvious in `volmix` with an animated cava-style
spectrum in each playing column while keeping the vertical dot-matrix meter
and percentage as the volume reading.

## Current context

- `scripts/executable_volmix` draws each column with a vertical dot-matrix
  volume bar, percentage row, icon row, and name row. `geometry()` stores the
  icon row as `icon` (the middle data row between percentage and name).
- `group()` marks an app `playing` when any of its streams is not corked.
  `app_rows()` carries that flag as `row['playing']`; Master does not have it.
- The TUI blocks in `getch()` for 1000 ms unless input arrives.
- Pre-existing dirty state is unrelated cava/pywal/postmortem work in
  `data/usage-history.json`, `docs/audio/README.md`, `docs/smoke-tests.md`,
  `dot_agents/skills/postmortem-memory/*`, `dot_local/bin/executable_cava`,
  `tests/test_cava.py`, `docs/postmortem/2026-12-16-cava-pywal-live-redraw.md`,
  and `plans/cava-pywal-theme.md`. Preserve and exclude it from this change.

## Decisions

- Replace the middle icon row with a four-bar cava-style spectrum while the
  row is playing; inactive rows keep their normal app icon.
- Use Unicode block glyphs (`▁▂▃▄▅▆▇█`) in normal mode and ASCII levels in
  `--plain` mode. Animation frame input is deterministic so tests can assert
  frame changes without timing flakiness.
- Redraw at 8 fps while any visible row is playing; keep the existing 1 s idle
  timeout otherwise. Refresh audio state remains once per second.
- The existing dot-matrix bar and percentage continue to show the set volume.
- This is a playback/presence indicator driven by the mixer's playing flag,
  not per-application audio analysis.

## Checklist

- [x] Add failing tests for animated cava frames, icon fallback, plain mode,
  and frame timeout selection.
- [x] Implement the playing indicator and animation timeout in
  `scripts/executable_volmix`.
- [x] Update `docs/audio/README.md` and `docs/smoke-tests.md` without staging
  unrelated cava edits.
- [x] Install the updated script to `~/scripts/volmix`, run `refresh-config`,
  and verify with tests, compile check, list output, and a PTY capture.

## Verification

- RED: `python3 -m unittest tests/test_volmix.py` — 3 errors:
  `AttributeError: module 'volmix' has no attribute 'middle_indicator'` (twice)
  and `... 'frame_timeout'`.
- GREEN: `python3 -m unittest tests/test_volmix.py` — 23 tests passed, exit 0.
- Regression: `python3 -m unittest tests.test_volmix tests.test_cava` — 37
  tests passed, exit 0.
- Compile: `python3 -m py_compile scripts/executable_volmix` — exit 0.
- CLI: `python3 scripts/executable_volmix --list --plain` — printed Master and
  app rows normally, exit 0.
- PTY: `timeout 3 script -qec 'python3 scripts/executable_volmix' /tmp/opencode/volmix-pty.log`
  produced 30 distinct block-glyph frame segments containing `▁` through `█`,
  confirming animated playing indicators.
- Install: `cmp -s ~/scripts/volmix scripts/executable_volmix` — match, exit 0.
- `fish -c refresh-config` — exit 0, `REFRESH COMPLETE`; source script mode
  was restored to 755 after the refresh import.

## Progress

- [x] Captured dirty state and inspected mixer, tests, docs, and audio data.
- [x] Tests, implementation, docs, install, and verification complete.

## Review notes

- Rollback: revert the focused volmix commit and recopy the prior script.
- Unrelated pre-existing cava/pywal/postmortem edits remain unstaged; only the
  volmix hunks in shared docs were staged for this commit.
