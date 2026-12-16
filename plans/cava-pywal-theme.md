# Use pywal palette in cava

Make the local Python `cava` replacement color its spectrum bars from the active
pywal palette instead of fixed green-yellow-red RGB stops.

## Scope

- `dot_local/bin/executable_cava`: load pywal `color1` through `color6` from
  `~/.cache/wal/colors.json`, build the vertical gradient from those colors,
  fall back to the existing gradient when the palette is unavailable, watch the
  palette file for live i3 wallpaper changes, and reload the palette with `r`.
- `tests/test_cava.py`: define palette loading, gradient ordering, and fallback
  behavior.
- `docs/audio/README.md` and `docs/smoke-tests.md`: document palette behavior.

Non-goals: changing FFT capture, bar rendering, key bindings, or writing pywal
templates. Existing terminal background remains transparent.

## Assumptions And Decisions

- Pywal `colors.json` is the documented source for other repo tools.
- `color1` through `color6` map evenly from bottom to top of each bar.
- Missing or malformed palette files keep the legacy green-yellow-red gradient.
- `CAVA_PYWAL_COLORS` can override the palette path for diagnostics; default is
  `~/.cache/wal/colors.json`.
- Protected pre-existing work: staged `data/usage-history.json` remains untouched.

## Checklist

- [x] Record initial state and scope.
- [x] Add failing tests for pywal palette stops and fallback.
- [x] Implement palette loading and `r` reload.
- [x] Update cava documentation and smoke check.
- [x] Run tests, refresh config, and verify live palette load.
- [x] Record evidence and diff stat.
- [x] Add failing watcher test for live palette rewrites and partial writes.
- [x] Implement polling reload during the cava render loop and update docs.

## Verification

- RED: `python3 -m unittest discover -s tests -p 'test_cava.py'` fails on new
  palette tests before implementation.
- GREEN: same command passes after implementation.
- `refresh-config` applies the changed executable; live cava loads the current
  wallpaper palette and `--version` still reports the system remake.
- `git diff --check` and `git diff --stat` confirm clean targeted changes.

## Progress And Evidence

Initial dirty state: staged `data/usage-history.json` only; left untouched.

- RED: `python3 -m unittest discover -s tests -p 'test_cava.py'` exited 1 with
  two errors because `load_pywal_stops` did not exist.
- GREEN: same command exits 0 with 12 passing tests after implementation.
- First GREEN attempt exposed a test expectation bug at midpoint 0.5 (rounding
  between stops); changed the assertion to the exact 0.4 stop and reran green.
- `fish -c 'refresh-config'` exited 0 and printed `REFRESH COMPLETE`.
- `cmp -s dot_local/bin/executable_cava ~/.local/bin/cava` confirms deployed
  copy matches source; `~/.local/bin/cava --version` reports
  `cava 1.0.0 (system remake)`.
- Live `load_pywal_stops()` returns the six active wallpaper accent RGB values:
  `(223,152,155)`, `(154,186,129)`, `(204,167,111)`, `(130,179,225)`,
  `(184,161,219)`, `(104,191,188)`.
- `git diff --check` passed. `git diff --stat` shows 5 tracked files changed,
  79 insertions, 18 deletions (excluding this untracked plan).

### Live i3 wallpaper update follow-up

User requires running cava to follow i3 wallpaper changes without pressing `r`.
The render loop checks `colors.json` every `0.5` seconds using a stat signature
(mtime, size, inode). Valid rewrites update color pairs immediately; malformed
partial writes retain the previous palette and retry; deleting the palette
falls back to defaults.

- RED: watcher test failed with missing `palette_signature` before
  implementation.
- GREEN: `python3 -m unittest discover -s tests -p 'test_cava.py'` exits 0 with
  13 passing tests, covering unchanged signatures, rewrite reload, partial
  malformed write retention, and missing-file fallback.
- `fish -c 'refresh-config'` exited 0 again; `cmp` confirms deployed script
  matches source, and `--version` reports `cava 1.0.0 (system remake)`.
- Live deployed watcher demo against a temporary palette reloaded from
  `(0,0,1)` stops to `(0,0,2)` after a rewritten file signature.
- Live deployed `load_pywal_stops()` read the current wallpaper palette RGBs.
- `git diff --check` passed; tracked diff is 5 files, 148 insertions, 12
  deletions (excluding the untracked plan).

### Visible repaint follow-up

User reported the running bar still did not visibly change with i3 wallpaper
changes. Two causes: pre-deploy cava processes still had the old module without
any watcher, and the watcher redefined curses color pairs without forcing a
screen repaint because cells keep the same pair IDs. Added `apply_palette` to
call `stdscr.clearok(True)` after palette reloads; existing cava instances must
be restarted once to load this code.

- RED: new repaint test failed because `apply_palette` did not exist.
- GREEN: test suite passes 14 tests, including the repaint assertion.
- Incident recorded in `docs/postmortem/2026-12-16-cava-pywal-live-redraw.md`.
- Deployed with `refresh-config` (exit 0); `cmp` confirms deployed
  `~/.local/bin/cava` matches source; `--version` reports
  `cava 1.0.0 (system remake)`.
- Postmortem ledger/reference updated and targeted `postmortem_memory.py check
  --postmortem` passed with no errors.

### Static repaired-palette follow-up

User still saw no visible change after live wallpaper switches. Investigation
showed the watcher worked, but `pywal-readable` intentionally rewrites
`colors.json` `color1`–`color6` to near-constant semantic accents. `city-lights`
and `c4d-black-rainbow` produced identical repaired `color1`–`color6` values.
Pywal's raw per-wallpaper palette is still present in `~/.cache/wal/schemes/`.

- Cava now reads the matching raw scheme cache for `colors.json`'s `wallpaper`
  field before falling back to repaired `colors.json` accents.
- RED: new raw-scheme and wallpaper-switch tests failed because cava used the
  static repaired accents.
- GREEN: `python3 -m unittest discover -s tests -p 'test_cava.py'` passes 17
  tests; live `load_pywal_stops()` returns the vivid c4d raw palette values.
- `git diff --check` passed; deployed via `refresh-config` and verified.

## Review Notes

Visual inspection in a live terminal remains a manual check; automated tests
verify palette loading and gradient math, and live import verifies the deployed
script reads the active pywal palette and updates raw scheme colors when the
wallpaper changes.

Rollback: restore previous `executable_cava`, tests, docs, and smoke wording.
