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

## Caption under the HUD

Hex's own pop-up (`hex-hud`, class `anomaly.hex`) is drawn inside its closed
binary: stable 3.9.1 exposes only `indicator_position` (top/bottom/off), and its
size sliders belong to a dev-build lab that `hex window show` cannot reach. So
the bigger label is ours, and Hex's HUD keeps its stock size and position.

`hex-hud-caption` draws one rounded pill under the live HUD and shows it only
while a dictation records or transcribes:

```bash
hex-hud-caption            # watch Hex and draw the pill while it dictates
hex-hud-caption --demo=6   # show the pill for 6 seconds, then quit
```

- The pill is an override-redirect window: it takes no focus, appears in no
  taskbar, and sits `10` points under the HUD, centred on it. Its position is
  re-read every `350 ms` tick, so it follows the HUD to whichever display Hex
  puts it on.
- Text is `hex dictating` while recording and `hex transcribing` while the
  text is still being produced; the pill unmaps when the dictation ends.
- `hex-hud-caption.service` (source `dot_config/systemd/user/`) starts it with
  `graphical-session.target` and waits for the display through
  `hex-wait-display`.

The live transcript is Hex's own **Labs › Live text**, not a second
transcription pass:

```bash
hex settings set labs.live_text on
hex settings set labs.faster_live_text on   # same words, sooner
```

Hex shows the provisional words beside its HUD while you speak, before any
paste happens; `logs/live.ndjson` and `hex status` carry only the finished text,
so nothing else on the machine can mirror partial words.

### Native alternative (source patch)

Hex is open source (`https://github.com/anomalyco/hex`, cloned at
`/home/kevin/coding/blood/official/hex`), so the HUD can also be changed in the
app itself instead of beside it. The written-but-not-yet-built change is kept
as `docs/hex-native-hud.patch`:

- Dot plate defaults grow from `112 x 26` to `196 x 38` (processing `76` to
  `132`, spacing `2.6` to `3.6`, `43 x 9` to `54 x 10` dots), and
  `PLATE_HEIGHT` from `26` to `38`.
- A new `src/rune_ui/dictation_caption.rs` draws `hex dictating` while
  recording and `hex transcribing` while the text is produced, placed just
  under the plate and unmapped when the last job closes.

Build it with `cargo build --release --locked` after unpacking the Linux dev
deps it needs (`libssl-dev`, `libasound2-dev`, `libvulkan-dev`, `glslc`,
`spirv-headers`, `spirv-tools`), then replace
`~/.local/share/hex/versions/<version>/hex`. Hex's auto-updates stay on, so the
next release replaces that build and the patch must be reapplied.

Install or check the service:

```bash
./scripts/executable_setup-hex-hud-caption          # install, enable, restart
./scripts/executable_setup-hex-hud-caption --check  # source valid and active?
```

## Verification

```bash
python3 -m unittest tests.test_hex_hud_caption -v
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

Nine offline caption tests import `hex-hud-caption` with stub `gi`, `hex` and
`xdotool` binaries: recording and dictating map to the record state,
transcribing and pending to the processing state, idle stays idle, Hex down and
unreadable JSON report nothing, HUD geometry parses, and a missing or truncated
HUD window reports nothing.

Live checks: caption pill measured at `188x47` at `930,644` on a
`428x113` HUD at `810,521` (10 points under, centred), absent while idle
(`xdotool search --onlyvisible --name hex-caption` empty), and drawn again on
the next `hex dictation start`.
