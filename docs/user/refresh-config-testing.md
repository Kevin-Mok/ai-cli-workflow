# refresh-config Testing

## Workflow Usage

Same command as before. `rf` now runs the [`bmoi`](https://github.com/Kevin-Mok/bmoi) program,
the only sync path; chezmoi and `~/.config/chezmoi` stay installed as the rollback copy.

```fish
rf                  # settle live and repo files, then reload shortcuts
rf --dry-run        # show what would happen, write nothing
rf ~/.Xmodmap-old   # limit the run to one live or repo path
```

If a file was edited both live and in the repo, the live file wins and the old
repo file is saved under `~/.local/state/bmoi/backups/`.

After changing anything in `~/coding/blood/bmoi`, run `build-bmoi`.

## Smoke Test

```fish
refresh-config --dry-run --plain
```

## Expected Output

Exit status `0`, no prompt, and a last line like this (your counts will differ):

```
3243 files checked in 0.92s
```

Lines before it, such as `would update 2 files: ...` or
`would save 1 live edit to the repo: ...`, are pending work. A dry run does not
apply it. Exit status is also `0` when nothing is pending, `3` when a file would
be left alone (it is named), and `1` when a file failed.

## Open In Viewer

In Neovim: `nvim docs/user/refresh-config-testing.md`, then press `<F8>` to
toggle the `github-preview.nvim` Chrome preview window. Press `<F9>` to stop and
restart the preview if needed.
