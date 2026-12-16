# Default wallpaper c4d-gemini

## Goal

Make i3 desktop launch and manual `ubs` apply
`~/Pictures/Backgrounds/dim/editing/c4d-gemini.jpeg` through
`apply-pywal-theme`. Preserve every other startup action.

## Context And Scope

- `scripts/executable_ubuntu-start` is the shared path for i3 launch and `ubs`.
- Current startup applies `~/Pictures/Backgrounds/dim/editing/c4d-black-rainbow.jpg`.
- Change startup script, focused regression test, README consensus line, smoke
  test expected wallpaper, task status milestone, and this plan.
- Non-goals: wallpaper shortcut pools, shuffler behavior, pywal helper, and
  unrelated dirty `data/usage-history.json` / `scripts/executable_volmix`.

## Assumptions

- "launch and ubs" means the shared `ubuntu-start` startup path already used for
  both i3 login and manual `ubs`.
- Attached image exists at
  `/home/kevin/Pictures/Backgrounds/dim/editing/c4d-gemini.jpeg`.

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
- Live `apply-pywal-theme` applies the requested image and updates pywal state.

## Risks And Rollback

- Rolling back restores `c4d-black-rainbow.jpg` in the script and documentation.
- Fresh reboot login is not performed; static/startup checks cover path wiring.

## Progress And Evidence

- Initial git status: `M data/usage-history.json`, `M scripts/executable_volmix`
  (pre-existing, excluded).
- RED: `bash tests/test_ubuntu_start.sh` exited 1 because the new wallpaper
  path was absent from the startup script.
- GREEN: `bash tests/test_ubuntu_start.sh && bash -n
  scripts/executable_ubuntu-start tests/test_ubuntu_start.sh && git diff --check`
  exited 0.
- Activation: `fish -c refresh-config` exited 0. Scoped `install -m 755`
  copied `scripts/executable_ubuntu-start` to `~/scripts/ubuntu-start` and
  `cmp` matched. Live `apply-pywal-theme` on `c4d-gemini.jpeg` exited 0;
  `~/.cache/wal/colors.json` wallpaper equals
  `/home/kevin/Pictures/Backgrounds/dim/editing/c4d-gemini.jpeg`.
