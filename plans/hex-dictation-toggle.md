# Hex dictation toggle

Status: complete.

## Scope

Bind a key and a status-bar button in `linux-config` to toggle Hex voice
dictation, without touching the app's own `Super+Space` hold shortcut.

## Decisions

- A wrapper script (`scripts/executable_hex-dictation`) calls `hex dictation`
  over Hex's owner-only socket instead of patching Hex or rewriting its hotkey
  config, so the choice stays reversible and the app stays unmanaged.
- `Super+Shift+Space` is the i3 key: `Super+Space` is already Hex's global grab
  and `$mod+Shift+space` (`Mod1`) is i3's floating toggle, so `Mod4+Shift+space`
  is free.
- The `[mic]` block names its command explicitly because i3blocks' default
  `~/.config/i3blocks/scripts/$BLOCK_NAME` has no `mic` script.
- The block polls every 2 s and refreshes on `SIGRTMIN+1`, so states reached
  through the hotkey appear without a click.

## Checks

- [x] `python3 -m unittest tests.test_hex_dictation -v` — 14 tests pass.
- [x] `hex-dictation start` holds a recording, `stop` transcribes, `toggle`
      starts and stops.
- [x] `BLOCK_BUTTON=1 hex-dictation block` toggles through the running app.
- [x] `refresh-config` installed `~/scripts/hex-dictation`.
- [x] i3 config and both i3blocks configs carry the new binding and block.
- [ ] After `i3-msg reload`, the bar shows the `[mic]` block and the key toggles
      a real dictation (needs a spoken sentence).
