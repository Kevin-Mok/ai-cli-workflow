# Fish ss shortcut runs blanked-until-10 timer

## Symptom and impact

Pressing the fish abbreviation `ss` ran `~/scripts/media-screensaver preview`
instead of a working screensaver action. The preview repeated
`🔍 Discovering supported media…` and `0 candidates`, then failed with
`❌ [Errno 19] No such device: '/mnt/linux-files-3/hevin'`. The user asked for
`ss` to run the black-until-10 screensaver timer immediately.

The preview defect remains unresolved while the media mount is unavailable.
The interactive shortcut now runs `~/linux-config/scripts/executable_setup-screensaver-timer --black-until-10`,
which blanks displays until the next daily 10 AM launch (input can wake them
early).

## Lookup record

Before remediation, searched the tracked postmortem memory:

- `search "media screensaver preview No such device mount missing fish abbreviation"`
  returned path-discovery, shortcut-text, refresh and screensaver-mode
  findings; none covered a missing media mount causing preview failure.
- `search "fish abbreviation shortcut refresh live catalog template"` returned
  `local-chezmoi-preserved-target-activation` and
  `local-screensaver-launcher-mode-drift`, confirming the live catalog must be
  reconciled explicitly rather than relying on a template edit.
- Inspected `docs/postmortem/2026-12-20-fish-startup-stale-usb-mount.md`,
  `2026-12-20-cr-shortcut-live-catalog.md`, and
  `2026-10-21-sofss-shortcut-refresh.md` as local precedents.

## Cause

1. `aliases/key_aliases.tmpl` mapped `ss` to `~/scripts/media-screensaver preview`.
   The preview targets `/mnt/linux-files-3/hevin`, but `/mnt/linux-files-3`
   exists root-owned and `/mnt/linux-files-3/hevin` returns `ENODEV`; the fstab
   UUID `a5df87ef-7cfa-44d2-a5bb-e24fa19584d6` has no mounted device.
2. The shortcut generator reads the migration-preserved live catalog
   `~/aliases/key_aliases`, not the tracked template directly. Its active `ss`
   row and the generated `~/.config/fish/key_abbr.fish` row still expanded to
   `preview` after changing the template alone.

## Resolution

- Added a failing regression in `tests/test_screensaver_timer.py` requiring the
  template `ss` mapping to be `~/linux-config/scripts/executable_setup-screensaver-timer --black-until-10`,
  observed RED, then applied the change with the fish-alias helper (old row
  commented, new row added in the `power options` section; `sofs`, `sofss`,
  `ssd`, and `ssof` left unchanged).
- Added `scripts/executable_fix-ss-screensaver-shortcut` plus
  `tests/test_ss_shortcut_fix.py`. The script reconciles only the active `ss`
  row in `~/aliases/key_aliases`, supports `--check`, `--dry-run`, `--json`,
  `--plain`, and `--quiet`, runs the checkout's `sync-shortcuts`, and verifies
  the generated fish abbreviation without executing the mapped command.
- Updated `README.md`, `docs/media-screensaver.md`, and `docs/smoke-tests.md`
  to describe `ss` as the blackout timer and use the explicit preview command
  for immediate playback.

One-line invocation:

```bash
~/linux-config/scripts/executable_fix-ss-screensaver-shortcut
```

## Verification

- `tests.test_screensaver_timer.TimerTests.test_ss_shortcut_expands_to_black_until_10_timer`
  failed before the template edit and passed afterward.
- `python3 -B -m unittest tests.test_ss_shortcut_fix -v` passed, covering
  check/dry-run/apply/idempotence, unrelated `sofs` preservation, generated fish
  syntax, and expansion without executing the command.
- Ran the reconciler live: it updated the active `ss` row in
  `~/aliases/key_aliases`, then `scripts/executable_check-fish-abbr ss '~/linux-config/scripts/executable_setup-screensaver-timer --black-until-10'`
  printed `✅ PASS` without execution.
- `fish --no-config -c 'source ~/.config/fish/key_abbr.fish; abbr --show'`
  shows `ss` pointing to the timer while `sofs`, `sofss`, `ssd`, and `ssof`
  retain their prior mappings. Focused fish-alias, abbreviation-check and timer
  test suites passed.

## Limitations

- The media preview still fails while `/mnt/linux-files-3/hevin` is unavailable
  (`ENODEV`). This change does not mount or repair the media filesystem and does
  not alter the preview code.
- The blackout command was not executed during verification; it would blank the
  displays. Its expansion, syntax, and timer behavior tests were verified, and
  physical blackout/wake remains a manual acceptance check.
- Existing fish shells must reload `~/.config/fish/key_abbr.fish` (or open a new
  shell) to pick up the `ss` change.
