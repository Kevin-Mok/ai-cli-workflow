# Dark red wallpaper accents

Fix the pastel-pink accent regression for dark red/black wallpapers so the
terminal accents read as dark red/crimson while neutral and reading roles keep
their existing readability floors.

## Scope

- `scripts/executable_pywal-readable`: symmetric narrow-first accent arcs,
  chroma target .17, accent floor 3.0:1 against the 10%-white bound, bright lift
  .03, narrow-arc lightness ceiling .63 with symmetric ±15° fallback.
- `scripts/executable_verify-wallpaper-merge`: per-role contrast floors
  (3.0 accent, 4.5 neutral, 7 reading) and chroma range .06–.175.
- `tests/test_pywal_readable.py`, `tests/test_verify_wallpaper_merge.py`: RED
  regressions for dark red/crimson accents and updated verifier bounds.
- `dot_vimrc.tmpl`: Vim accent lane readability threshold 3.0.
- `docs/pywal-comfortable-palette.md`, `README.md`, `docs/smoke-tests.md`:
  document the final policy.
- `tasks/lessons.md`, living postmortem, and postmortem-memory ledger update.

## Decisions

- Background #0F0403 gives a 10%-white bound of #271D1C. Saturated reds at
  chroma .17 reach 3.0:1 near OKLab lightness .54–.59, so starting at the
  contrast floor yields dark red/crimson instead of pastel pink.
- Accent hue offsets must be zero-mean and symmetric for restore idempotence.
  Use narrow arc `(-10, -6, -2, 2, 6, 10)` when its brightest accent has OKLab
  lightness at most .63; otherwise fall back to
  `(-15, -9, -3, 3, 9, 15)` so arbitrary hues/backgrounds still fit.
- Verifier chroma upper bound is .175 rather than .17 because MCU rounding and
  gamut mapping can yield max chroma around .1706. Vim accent lanes use the same
  3.0 readability threshold as terminal accents.
- Numeric checks evaluate a 10%-white / 90%-opacity sRGB envelope, not exact
  per-pixel contrast at the configured 0.7 Kitty opacity; document that limit.

## Checks

- [x] Snapshot dirty state and reproduce the pastel palette.
- [x] Add failing dark-red/crimson accent and verifier tests; observe RED.
- [x] Implement policy, verifier, and Vim lane threshold.
- [x] Focused tests pass: `python3 -m unittest tests.test_pywal_readable tests.test_verify_wallpaper_merge` -> 33 tests OK.
- [x] Sync live scripts and regenerate the live palette with `~/scripts/apply-pywal-theme -R -n`.
- [x] Vim pywal regressions pass.
- [x] Update docs, lesson, living postmortem, and postmortem-memory ledger.
- [ ] Live-apply `c4d-red-black.jpeg` itself (source drive currently returns EIO; live policy and palette verified with the local copy `c4d-red-black-2.webp`).

## Verification evidence

- Focused tests: `python3 -m unittest tests.test_pywal_readable tests.test_verify_wallpaper_merge` -> 33 tests OK.
- Live palette (`~/.cache/wal/colors.json`, wallpaper `/home/kevin/c4d-red-black-2.webp`):
  background `#0F0403`, bound `#271D1C`; normals `#BE3844`, `#CF4948`,
  `#BE3A31`, `#CE4B35`, `#BD3D18`, `#CC4F1B`; brights `#C8424C`, `#D95251`,
  `#C8443A`, `#D8553E`, `#C74723`, `#D65827`. OKLab normal lightness
  .541–.590, brights .570–.618, chroma .169–.171, hue 20.0°–40.0°; minimum
  accent contrast 3.002 against the 10%-white bound.
- `chezmoi apply --no-tty ~/scripts/pywal-readable ~/scripts/verify-wallpaper-merge`
  installed both scripts and `cmp` confirmed byte-identical copies.
- `~/scripts/apply-pywal-theme -R -n` exited 0 and regenerated the active
  dark-crimson palette.
- `bash tests/test_vim_pywal_background.sh` and
  `bash tests/test_vim_wal_live_refresh.sh` exited 0.
- Unrelated pre-existing failures: `tests/test_apply_pywal_theme.sh` expects old
  `background_opacity 0.9` while repo/live use 0.7; `test_pywal_xcf` hits EIO on
  the unmounted Pictures drive.

## Risks and rollback

- Accent contrast is lower than body text (3.0:1 vs 4.5:1/7:1); this is an
  intentional trade for dark red/crimson accents matching the wallpaper. If a
  wallpaper family fails distinctness or readability, roll back the
  script/verifier/Vim/tests/docs changes together. The live source wallpaper
  files were not edited; restore-rollback requires the previous adapter and
  cached palette together.
