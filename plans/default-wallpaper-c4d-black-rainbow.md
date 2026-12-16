# Default wallpaper c4d-black-rainbow

## Goal

Make i3 desktop launch and manual `ubs` apply
`~/Pictures/Backgrounds/dim/editing/c4d-black-rainbow.jpg` through
`apply-pywal-theme`. Preserve every other startup action.

## Context And Scope

- `scripts/executable_ubuntu-start` is the shared path for i3 launch and `ubs`.
- Current startup applies `~/Pictures/Backgrounds/fn-jonesy-cool.jpeg`.
- Change startup script, focused regression test, README consensus line, smoke
  test expected wallpaper, and task status milestone.
- Non-goals: wallpaper shortcut pools, shuffler behavior, pywal helper, and
  unrelated dirty `data/usage-history.json` / `scripts/executable_volmix`.

## Assumptions

- "launch and ubs" means the shared `ubuntu-start` startup path already used for
  both i3 login and manual `ubs`.
- Attached image exists at
  `/home/kevin/Pictures/Backgrounds/dim/editing/c4d-black-rainbow.jpg`.

## Checklist

- [x] Record pre-existing dirty work.
- [x] Update startup regression test to expect new image; observe RED.
- [x] Update `ubuntu-start` wallpaper path; observe GREEN.
- [x] Update README, smoke test, and task status.
- [x] Verify syntax, tests, live install/refresh behavior as scoped.
- [x] Commit and push session-owned change.

## Verification

- `bash tests/test_ubuntu_start.sh` fails before implementation, passes after.
- `bash -n scripts/executable_ubuntu-start tests/test_ubuntu_start.sh`.
- Live deployed startup script matches source after refresh/scoped activation.

## Risks And Rollback

- Rolling back restores `fn-jonesy-cool.jpeg` in the script and documentation.
- Fresh reboot login is not performed; static/startup checks cover path wiring.

## Progress And Evidence

- Initial git status: `M data/usage-history.json`, `M scripts/executable_volmix`
  (pre-existing, excluded).
- RED: `bash tests/test_ubuntu_start.sh` exited 1, expected new wallpaper path
  absent from startup script.
- GREEN: after implementation, `bash tests/test_ubuntu_start.sh && bash -n
  scripts/executable_ubuntu-start tests/test_ubuntu_start.sh && git diff --check`
  exited 0.
- Activation: `fish -c refresh-config` exited 0; scoped install copied
  `scripts/executable_ubuntu-start` to `~/scripts/ubuntu-start` with
  `cmp` match. Live `apply-pywal-theme` exited 0 and
  `~/.cache/wal/colors.json` wallpaper equals
  `/home/kevin/Pictures/Backgrounds/dim/editing/c4d-black-rainbow.jpg`.
- Delivery: commit `d7d54a4` passed privacy gate and pushed to `origin/main`.
