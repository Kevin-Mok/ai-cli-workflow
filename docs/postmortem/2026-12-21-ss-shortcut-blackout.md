# Fish ss shortcut bypasses unavailable media mount and starts playback immediately

## Symptom and impact

Pressing the fish abbreviation `ss` ran
`~/scripts/media-screensaver preview`, which targets `/mnt/linux-files-3/hevin`.
The preview repeated `🔍 Discovering supported media…` and `0 candidates`, then
failed with `❌ [Errno 19] No such device: '/mnt/linux-files-3/hevin'`.
An initial remediation misread the request and mapped `ss` to the blackout timer
`executable_setup-screensaver-timer --black-until-10`; the user clarified that
`ss` must start the media screensaver immediately.

The mounted media library is `/mnt/usb-8tb/hevin` (ext4 on `/dev/sdc1`), which
contains 6,627 supported media candidates and scans in about 0.3 seconds. The
`/mnt/linux-files-3` automount still waits for absent UUID
`a5df87ef-7cfa-44d2-a5bb-e24fa19584d6`, so the default preview path remains
unavailable.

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

1. `aliases/key_aliases.tmpl` originally mapped `ss` to
   `~/scripts/media-screensaver preview`. The preview's default library is
   `/mnt/linux-files-3/hevin`, which returns `ENODEV` because its fstab UUID has
   no mounted device.
2. The shortcut generator reads the migration-preserved live catalog
   `~/aliases/key_aliases`, not the tracked template directly. Its active `ss`
   row and the generated `~/.config/fish/key_abbr.fish` row still expanded to
   the mapped command after changing the template alone.
3. The initial fix mapped `ss` to the blackout timer instead of immediate
   playback, contrary to the user's intended shortcut behavior.

## Resolution

- Changed the template `ss` mapping to
  `~/scripts/media-screensaver preview --media /mnt/usb-8tb/hevin` so the
  installed launcher immediately plays from the available mounted library
  without repairing the absent `/mnt/linux-files-3` mount. Existing `sofs`,
  `sofss`, `ssd`, and `ssof` mappings are unchanged.
- Updated `scripts/executable_fix-ss-screensaver-shortcut` and its regression
  `tests/test_ss_shortcut_fix.py` to reconcile only the active `ss` row in
  `~/aliases/key_aliases`, support `--check`, `--dry-run`, `--json`, `--plain`,
  and `--quiet`, run the checkout's `sync-shortcuts`, and verify the generated
  fish abbreviation without executing the mapped command.
- Updated `tests/test_screensaver_timer.py`, `README.md`,
  `docs/media-screensaver.md`, and `docs/smoke-tests.md` to describe `ss` as
  immediate media playback from `/mnt/usb-8tb/hevin` while keeping `sofs` and
  `sofss` as the blackout timer.

One-line invocation:

```bash
~/linux-config/scripts/executable_fix-ss-screensaver-shortcut
```

## Verification

- Focused regression tests for the template `ss` target and the reconciler
  passed after the fix.
- Ran the reconciler live: it updated the active `ss` row in
  `~/aliases/key_aliases`, then `scripts/executable_check-fish-abbr ss '~/scripts/media-screensaver preview --media /mnt/usb-8tb/hevin'`
  printed `✅ PASS` without execution.
- `fish --no-config -c 'source ~/.config/fish/key_abbr.fish; abbr --show'`
  shows `ss` pointing to the immediate preview while `sofs`, `sofss`, `ssd`,
  and `ssof` retain their prior mappings. Focused fish-alias,
  abbreviation-check and screensaver tests passed.
- `discover(Path('/mnt/usb-8tb/hevin'))` found 6,627 supported items, confirming
  the target library is readable without executing playback.

## Limitations

- The media-screensaver default library remains `/mnt/linux-files-3/hevin`,
  which is unavailable (`ENODEV`). Automatic service/scheduled playback and
  bare `preview` without `--media` still use that default; this change bypasses
  it only for the `ss` shortcut and documented command. Repair or reconfigure
  the default library separately.
- The shortcut was not left running as a destructive live check; expansion,
  syntax, target library discovery, and reconciler tests were verified, while
  physical full-screen playback/dismissal remains a manual acceptance check.
- Existing fish shells must reload `~/.config/fish/key_abbr.fish` (or open a new
  shell) to pick up the `ss` change.
