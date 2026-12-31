# hex-dictation

Toggles Hex voice dictation from i3 and from the status bar, so a key and a
button drive the same recording the app's own shortcut starts. Hex keeps
`Super+Space` as its hold-to-talk shortcut; this wrapper only calls
`hex dictation` over Hex's owner-only socket.

## Usage

```bash
hex-dictation            # toggle: start when idle, stop when recording
hex-dictation start      # start and lock a recording
hex-dictation stop       # finish and transcribe it
hex-dictation cancel     # discard it
hex-dictation status     # print the state
hex-dictation block      # i3blocks mode: draw the state, act on BLOCK_BUTTON
```

Exit codes: `0` done, `2` usage, `3` Hex is not running or refused, `130`
interrupt. `--json` prints the state, `--plain` keeps the output ASCII,
`--quiet` prints nothing.

## Terminal and Vim paste

Hex pastes each dictation with `Ctrl+V`. Discord and other browser-style apps
accept that, but kitty, Vim and nvim treat `Ctrl+V` as literal-next, so the
text never lands there. Turn on Hex's Terminal paste setting so dictation sends
`Ctrl+Shift+V` instead:

```bash
~/scripts/fix-hex-terminal-paste            # turn it on, idempotent
~/scripts/fix-hex-terminal-paste --dry-run  # show the change only
```

The setting is `paste_with_shift`; `hex settings get paste_with_shift` reads it
and `hex settings set paste_with_shift true` is the script's one write. Rerun the
script after a Hex reinstall or a settings reset.

Tradeoffs: apps that do not accept `Ctrl+Shift+V` need the setting off again.
Terminals, Vim, browsers, Discord and VS Code accept it. While it is on, Labs ›
Transform typed text refuses to run, because its `Ctrl+V` would become
`Ctrl+Shift+V`.

## Bindings

- i3: the **Menu** key (right app key) runs `hex-dictation toggle`; `Super+Menu`
  still opens the old Speechnotes helper, and `Super+Shift+Space` toggles Hex
  too. `Super+Space` stays Hex's own hold shortcut.
- Status bar `[mic]` block: shows `🎙 idle`, `🔴 dictating`, `⏳ transcribing`,
  or `🚫 no model` with the model name; left click toggles, right click opens
  Hex's window. It polls every 2 s and refreshes on `SIGRTMIN+1`, so the
  hotkey's state shows up without waiting for a click.
- The toggle notifies through dunst and refreshes the bar immediately.

Both block entries name the command explicitly, because `[mic]` has no script
under `~/.config/i3blocks/scripts`:

```ini
[mic]
command={{ .chezmoi.homeDir }}/scripts/hex-dictation block
interval=2
signal=1
```

## Verification

```bash
python3 -m unittest tests.test_hex_dictation -v
python3 -m unittest tests.test_fix_hex_terminal_paste -v
mic-level --seconds 4    # the input Hex will hear; healthy peak >= -20 dBFS
```

Fourteen offline tests run against a stub `hex` binary: help, unknown action,
missing `hex`, status text, status JSON, toggle, start/stop/cancel passthrough,
Hex down, refusal, block markup with a left click, block without a click,
`--plain` without glyphs, missing model, and `--quiet`. Live checks on
2026-12-30: `start` held a recording for 6 s and transcribed on `stop`, the
toggle started and stopped a dictation, and `BLOCK_BUTTON=1 hex-dictation block`
toggled through the running app.
