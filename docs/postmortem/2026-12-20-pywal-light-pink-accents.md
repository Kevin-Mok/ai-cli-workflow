# Pywal accents too light and pink for dark red-black wallpaper

Repair the comfortable-palette policy so a dark red/black wallpaper yields
saturated, darker red/crimson terminal accents instead of pale pink/salmon.

## Symptom and impact

Running `~/scripts/apply-pywal-theme c4d-red-black.jpeg` produced a dark
background (`#0F0403`) but pale pink/peach ANSI accents (`#D598BA`, `#DC97A9`,
`#DF9997`, `#DD9C86`, `#D8A078`, `#CEA770`). Intermediate fixes still read as
salmon/orange with the 4.55:1 accent floor. The user wants dark-themed,
dark-red terminal colors matching the wallpaper on the 0.7-opacity Kitty
terminal.

## Lookup and evidence

Postmortem lookup query `pywal background light pink` returned only unrelated
twitch/browser/cava/opencode/open-tunnel findings; no prior remedy applies.
Existing related report `docs/postmortem/2026-11-16-harsh-terminal-palette.md`
covers the earlier harsh-neon policy, not this pastel regression.

Reproduced from the committed policy (`77cb917`) and cached palette. Raw pywal
extraction from the real wallpaper is red/black: colors `#8D1313`, `#9F2623`,
`#D32824`, `#9B5C5B`, `#CF5445`, `#E49864`; accent hue center is 25°–30°. The
repair function forced normal lightness to start at .75 with chroma .085 over a
90° arc, producing light pastel accents including hue 345° pink. Even after the
first repair raised chroma to .16 and used a 4.55:1 floor, the resulting reds
were too bright and leaned salmon/orange at OKLab lightness .64–.69.

## Cause and remedy

`comfortable_colors()` in `scripts/executable_pywal-readable` started every
accent at OKLab lightness .75 and only increased it, with target chroma .085.
That deliberately pastel setting overrode the saturated red extraction, and the
later 4.5:1 accent floor still forced lightness up into salmon territory. The
final remedy searches lightness upward from .40 and stops at the first value
meeting a 3.0:1 accent floor against the 10%-white bound, targets chroma .17
(gamut-mapped down when needed), and uses zero-mean symmetric hue arcs:
`(-10, -6, -2, 2, 6, 10)` when the brightest accent stays at or below OKLab
lightness .63, otherwise `(-15, -9, -3, 3, 9, 15)`. Neighboring accents are
nudged in lightness until every pair is at least .0205 OKLab distance, bright
partners are lifted .03, and neutral text retains 4.5:1 while reading roles
(color7, foreground, cursor) retain 7:1. The verifier matches: accent contrast
3.0, chroma .06–.175, lightness ceiling .88, same .02 distance floor, paired
brights. The Vim accent lane threshold was aligned to 3.0. Asymmetric offsets
were rejected because they caused restore idempotence drift.

## Verification

- RED regressions failed on old `#D598BA` chroma .085 and on the old salmon
  palette; `python3 -m unittest tests.test_pywal_readable tests.test_verify_wallpaper_merge`
  then passed all 33 tests.
- Live palette (`~/.cache/wal/colors.json`, wallpaper `/home/kevin/c4d-red-black-2.webp`)
  now has background `#0F0403`, bound `#271D1C`, normals `#BE3844`, `#CF4948`,
  `#BE3A31`, `#CE4B35`, `#BD3D18`, `#CC4F1B`, brights `#C8424C`, `#D95251`,
  `#C8443A`, `#D8553E`, `#C74723`, `#D65827`. OKLab normal lightness
  .541–.590, brights .570–.618, chroma .169–.171, hue 20.0°–40.0°; minimum
  accent contrast 3.002.
- Scoped `chezmoi apply` installed byte-identical live scripts, and
  `~/scripts/apply-pywal-theme -R -n` exited 0 and regenerated the active
  dark-crimson palette. `bash tests/test_vim_pywal_background.sh` and
  `bash tests/test_vim_wal_live_refresh.sh` exited 0.
- Remaining limit: `/mnt/usb-8tb` returned EIO, so the exact original source
  wallpaper file could not be decoded or re-applied live; its local copy
  `/home/kevin/c4d-red-black-2.webp` and the active palette were verified.
  Numeric contrast uses a 10%-white / 90%-opacity envelope, not exact per-pixel
  compositing at the configured 0.7 Kitty opacity. Unrelated existing test
  failures: `test_apply_pywal_theme.sh` expects old kitty opacity 0.9 while
  repo/live use 0.7; `test_pywal_xcf` hits EIO on the unmounted Pictures drive.
- No commit or push was performed; unrelated dirty work remains untouched.

## Learning

No new generalized finding: existing artifact/runtime verification and
activation guidance apply. Task-specific lesson recorded in `tasks/lessons.md`.
