# Dark red wallpaper accents

Fix the pastel-pink accent regression for dark red/black wallpapers while
keeping the 4.5:1 translucent-terminal readability floor.

## Scope

- `scripts/executable_pywal-readable`: start accent lightness at the contrast
  floor, raise chroma target to .16, narrow the hue arc to ±15°, nudge
  neighbors to at least .0205 OKLab distance, retain paired brights.
- `scripts/executable_verify-wallpaper-merge`: matching chroma .06–.17 and
  lightness ceiling .88 verification bounds.
- `tests/test_pywal_readable.py`, `tests/test_verify_wallpaper_merge.py`: RED
  regression for red-black wallpaper plus updated bounds.
- `docs/pywal-comfortable-palette.md`, `README.md`, `docs/smoke-tests.md`:
  document the revised policy.
- `tasks/lessons.md`, living postmortem, and postmortem-memory ledger update.

## Decisions

- Background #0F0403 gives a translucent white-composite bound of #271D1C.
  Saturated reds need normal OKLab lightness about .64–.66 to pass 4.55:1, so
  the old .75 start and .085 chroma were the pastel cause.
- Offsets ±15° keep the single wallpaper hue family; a 30° span with the
  .0205 pair-distance bump keeps all 12 accents distinct across scanned bounds
  while preserving maximum chroma .16 and yielding dark saturated reds.
- Verifier bounds widen to min chroma .06 and max lightness .88 because
  gamut-limited hues near yellow/purple lose chroma or need extra lightness
  when neighbors are pushed apart. Red samples remain chroma ~.16, lightness
  < .70.

## Checks

- [x] Snapshot dirty state and reproduce current pastel palette.
- [x] Add failing test asserting darker saturated red accents (old #D598BA,
  chroma .085).
- [x] Implement policy and update verifier.
- [x] Focused tests (`tests.test_pywal_readable` and
  `tests.test_verify_wallpaper_merge`, 32 tests) pass.
- [x] Verify red/black cached extraction through `repair_palette`.
- [ ] Live-apply `c4d-red-black.jpeg` itself (source drive currently returns
  EIO; live script sync and restore policy verified with current wallpaper).
- [x] Update docs, lesson, postmortem ledger, and activate live script.

## Verification evidence

- `python3 -m unittest tests.test_pywal_readable tests.test_verify_wallpaper_merge`
  -> 32 tests OK.
- Cached raw extraction for `c4d-red-black.jpeg` (`color1..6` #8D1313, #9F2623,
  #D32824, #9B5C5B, #CF5445, #E49864; background #0F0403) repairs to normals
  #DC5D77, #E26270, #DD5E5F, #E26457, #DC6146, #DF683C and brights #E86881,
  #EE6D7A, #E96969, #EE6F62, #E86C50, #EB7347. OKLab lightness .642–.693,
  chroma .159–.160, hue 10°–40°; no pastel .75+ pink/peach.
- `chezmoi apply --no-tty ~/scripts/pywal-readable ~/scripts/verify-wallpaper-merge`
  installed both scripts and `cmp` confirmed byte-identical copies.
- `~/scripts/apply-pywal-theme -R -n` exited 0 on current cached wallpaper
  (`intersection.jpg`) and produced chroma ~.16 accents at lightness .681–.745,
  proving live activation of the installed policy.
- Unrelated pre-existing failures: `tests/test_apply_pywal_theme.sh` expects
  old `background_opacity 0.9` while repo/live use 0.7; `test_pywal_xcf` hits
  EIO on the unmounted Pictures drive.

## Risks and rollback

- Saturated accents are brighter than neutral body text at the contrast floor;
  hydrogen-like halo is out of scope. Roll back the script/verifier/tests/docs
  changes together if a wallpaper family fails minimum distance.
