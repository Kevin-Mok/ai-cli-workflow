# Pywal accents too light and pink for dark red-black wallpaper

Repair the comfortable-palette policy so a dark red/black wallpaper yields
saturated, darker red-family terminal accents instead of pale pink pastels.

## Symptom and impact

Running `~/scripts/apply-pywal-theme c4d-red-black.jpeg` produced a dark
background (`#0F0403`) but pale pink/peach ANSI accents (`#D598BA`, `#DC97A9`,
`#DF9997`, `#DD9C86`, `#D8A078`, `#CEA770`). The user wants dark-themed,
dark-red terminal colors matching the wallpaper.

## Lookup and evidence

Postmortem lookup query `pywal background light pink` returned only unrelated
twitch/browser/cava/opencode/open-tunnel findings; no prior remedy applies.
Existing related report `docs/postmortem/2026-11-16-harsh-terminal-palette.md`
covers the earlier harsh-neon policy, not this pastel regression.

Reproduced from the committed policy (`77cb917`) and cached palette. Raw pywal
extraction from the real wallpaper is red/black: colors `#8D1313`, `#9F2623`,
`#D32824`, `#9B5C5B`, `#CF5445`, `#E49864`; accent hue center is 25°–30°. The
repair function forced normal lightness to start at .75 with chroma .085 over a
90° arc, producing light pastel accents including hue 345° pink.

## Cause and remedy

`comfortable_colors()` in `scripts/executable_pywal-readable` started every
accent at OKLab lightness .75 and only increased it, with target chroma .085.
That deliberately pastel setting overrode the saturated red extraction. The
remedy searches lightness upward from .45 and stops at the first value meeting
4.55:1 contrast, targets chroma .16 (gamut-mapped down when needed), narrows
offsets to ±15°, and nudges neighboring accents in lightness until every pair
is at least .0205 OKLab distance. The verifier and docs now match: chroma
.06–.17, lightness ceiling .88, same .02 distance floor, paired brights.

## Verification

- RED regression `test_dark_red_wallpaper_yields_dark_red_accents_not_pink_pastels`
  failed on old `#D598BA` chroma .085; focused suite
  `python3 -m unittest tests.test_pywal_readable tests.test_verify_wallpaper_merge`
  then passed all 32 tests.
- Cached raw extraction for `c4d-red-black.jpeg` through `repair_palette` now
  yields normals `#DC5D77`, `#E26270`, `#DD5E5F`, `#E26457`, `#DC6146`,
  `#DF683C` and brights `#E86881`, `#EE6D7A`, `#E96969`, `#EE6F62`, `#E86C50`,
  `#EB7347`: OKLab lightness .642–.693, chroma .159–.160, hue 10°–40°.
- Scoped `chezmoi apply` installed byte-identical live scripts, and
  `~/scripts/apply-pywal-theme -R -n` exited 0 and regenerated the current
  cached palette with the new saturation/lightness policy.
- Remaining limit: `/mnt/usb-8tb` returned EIO, so the exact source wallpaper
  file could not be decoded or re-applied live; its cached raw extraction was
  verified directly. Unrelated existing test failures: `test_apply_pywal_theme.sh`
  expects old kitty opacity 0.9 while repo/live use 0.7; `test_pywal_xcf` hits
  EIO on the unmounted Pictures drive.

## Learning

No new generalized finding: existing artifact/runtime verification and
activation guidance apply. Task-specific lesson recorded in `tasks/lessons.md`.
