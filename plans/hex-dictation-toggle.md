# Hex dictation toggle

Status: complete.

## Scope

Bind a key and a status-bar button in `linux-config` to toggle Hex voice
dictation, without touching the app's own `Super+Space` hold shortcut.

## Decisions

- A wrapper script (`scripts/executable_hex-dictation`) calls `hex dictation`
  over Hex's owner-only socket instead of patching Hex or rewriting its hotkey
  config, so the choice stays reversible and the app stays unmanaged.
- The Menu key that opened the Speechnotes Chrome page now runs the toggle,
  with `Super+Menu` keeping the old helper reachable. `Super+Shift+Space` also
  toggles; `Super+Space` is Hex's own grab and `$mod+Shift+space` (`Mod1`) is
  i3's floating toggle.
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
- [x] `i3-msg reload` loaded the Menu binding; `xdotool key Menu` started a
      dictation and a second press stopped it (live events: dictating →
      transcribing).
- [ ] A spoken sentence transcribed through the key needs a human voice check.
- [ ] The `[mic]` bar button needs the `bar` app, which hard-codes its own blocks
      instead of reading i3blocks (follow-up in `~/coding/blood/bar`).
