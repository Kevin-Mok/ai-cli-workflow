# kitty-opacity: set-background-opacity refused without dynamic_background_opacity

## Symptom

The new `scripts/executable_kitty-opacity` reported "could not reach any Kitty"
(exit 1) for `reset`, `up`, `down`, `0.72` and `0.05` against 11 running Kitty
instances. The bad-argument path (`wat`, exit 2) behaved correctly.

## Impact

No opacity change on any window. No file damage: the script discards the
stderr of `kitty @`, so the real error was hidden and the notification blamed
remote control, which was already working (`kitty @ ls` succeeded).

## Evidence

- `kitty @ --to unix:/tmp/kitty-1257731 ls` exit 0; `set-background-opacity 0.72`
  exit 1: "You must turn on the dynamic_background_opacity option in kitty.conf
  to be able to set background opacity".
- `dot_config/kitty/kitty.conf` had no `dynamic_background_opacity` line.
- The earlier survey checked that the remote command existed, not its preconditions.

## Root cause

The script was written without running the target command against a real
instance first (missing RED reproducer). Kitty gates live opacity on
`dynamic_background_opacity yes`, which defaults to no.

## Resolution

- Add `dynamic_background_opacity yes` to `dot_config/kitty/kitty.conf`.
- Running instances pick it up with `kitty @ --to unix:<socket> load-config
  ~/.config/kitty/kitty.conf` (verified exit 0 on one instance, then
  `set-background-opacity 0.72` exit 0 with `ls` reporting 0.72); no restart needed.

## Second failure: i3 keys ran the directory

After the script worked by hand, Alt+O / Alt+Shift+O / Alt+P changed nothing
and i3 logged `/bin/sh: 1: /home/kevin/scripts: Permission denied` on each
press. The bindsym was written as `exec --no-startup-id $scripts_path/kitty-opacity`,
but the config defines `set $scripts_path "/home/kevin/scripts"` with embedded
quotes, so i3 expanded it to `"/home/kevin/scripts"/kitty-opacity`: a quoted
directory plus a suffix. The other bindsyms in the file use absolute literal
paths.

Fix: use `/home/kevin/scripts/kitty-opacity` literally in
`dot_config/i3/config.tmpl` and the live `~/.config/i3/config`.

The script also discarded `kitty @` stderr, so the first notification blamed
remote control. It now keeps per-socket stderr in
`$XDG_RUNTIME_DIR/kitty-opacity-last-error.log` and shows it in the
notification.

## Follow-up

- Run the real remote command once by hand before writing a wrapper around it.
- Verify script end to end before installing key bindings.
- Never append to `$scripts_path` in i3 bindsyms; it contains literal quotes.
- Press the real key (`xdotool key alt+o`) and check `journalctl --user` before
  calling a key binding done.

## Status

Verified.

- `i3-msg reload` returned `[{"success":true}]`.
- `xdotool key alt+o` 0.90→0.95; `alt+shift+o` →0.90, →0.85; `alt+p` →0.90
  (state file `$XDG_RUNTIME_DIR/kitty-opacity-live.value`).
- `journalctl --user -b --since -1min | grep -c kitty-opacity` returned 0.
- `kitty @ ls` reports one opacity value across all windows (0.90 after reset).
