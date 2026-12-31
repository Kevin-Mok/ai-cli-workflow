# Hex dictation caption under its HUD

## Purpose and outcome

While Hex records a dictation, show a readable `hex dictating` caption pill
directly below Hex's own HUD at the top center of the screen, and let Hex show
its own live words beside the HUD so speech appears as it is spoken.

Observable outcome:

- Pressing the Hex dictation shortcut draws Hex's HUD (title `hex-hud`,
  class `anomaly.hex`) and, a few pixels below it, our caption pill.
- The pill disappears when the dictation finishes; nothing stays on screen.
- Hex's Labs live text shows the provisional transcript next to the HUD while
  speaking.

## Context

Hex 3.9.1 is a closed-source Rust/wgpu binary at
`~/.local/share/hex/current/hex`, driven over an owner-only socket by the
`hex` CLI. Its HUD size and text are compiled in: `hex settings` exposes only
`indicator_position` (top/bottom/off); the HUD size sliders seen inside the
binary (`dot-width`, `dot-height`, ...) belong to a dev-build lab that this
stable build does not expose (`hex window show` offers only settings, models,
modes, history, meetings panes).

Relevant existing pieces:

- `scripts/executable_hex-dictation`: reads `hex status --json`, maps
  `capture.state` to `recording`/`transcribing`/`idle`, posts dunst
  notifications.
- `scripts/executable_hex-wait-display`: waits for the X server, reused as
  `ExecStartPre`.
- `/home/kevin/.config/systemd/user/hex.service`: the app's own unit,
  `PartOf=graphical-session.target`.
- `dot_config/systemd/user/`: tracked user units deployed by `refresh-config`.

Scope boundaries: no change to Hex's binary, its settings other than
`labs.live_text`/`labs.faster_live_text`, or its HUD position.

## Assumptions and decisions

- The HUD cannot be resized on this build, so "bigger" is delivered by our own
  pill and by Hex's live words, not by resizing Hex's dot.
- The user chose "just label under Hex's dot": Hex's HUD stays exactly as is.
- The pill shows only while a dictation is active (recording or transcribing).
- The live transcript is Hex's own Labs live text, not a re-transcription:
  Hex emits no partial transcript on any public surface (`hex status`,
  `hex history`, `logs/live.ndjson` only carry completed text).
- Position is read from the live HUD window every tick, so it follows whichever
  display Hex's HUD is on.

## Phase 2: native (decided after the source clone)

Hex's source is public at `https://github.com/anomalyco/hex`; the checkout lives
at `/home/kevin/coding/blood/official/hex` (`dev`, `c072a864c`). Kevin chose a
native bigger HUD plus a native "hex dictating" line, and keeping Hex's
auto-updates on (so a later release replaces this build and the change must be
rebuilt).

Source edits:

- `src/rune_hud/dot_scope.rs`: Dot plate defaults grow from
  `112 x 26` / `76` processing / spacing `2.6` / `43 x 9` dots to
  `196 x 38` / `132` / `3.6` / `54 x 10`, and `PLATE_HEIGHT` goes `26 -> 38`.
- `src/rune_hud.rs`: `caption_margin()` places the caption just under the
  plate; `HudSender::send` drives the caption from the HUD's own events.
- `src/rune_ui/dictation_caption.rs` (new): click-through Rune overlay reading
  `hex dictating` while recording and `hex transcribing` while the text is
  produced; it unmaps when the last job closes.
- `src/rune_ui.rs`: declare and install the caption on Linux.

Install: build `cargo build --release --locked`, back up the installed
`versions/3.9.1/hex`, install the built binary over it, restart
`hex.service`, and verify the HUD geometry grows and the caption tracks it.

## Implementation checklist

- [x] Record the starting state (clean tree, Hex running, HUD observed at
      428x113 at 3754,17 on the 3840x2160 display).
- [ ] Enable Hex Labs live text: `hex settings set labs.live_text on`,
      `hex settings set labs.faster_live_text on`.
- [ ] Add `scripts/executable_hex-hud-caption`: GTK3 pill, override-redirect,
      top-center under the HUD, poll `hex status --json`.
- [ ] Add `dot_config/systemd/user/hex-hud-caption.service` and enable it.
- [ ] `--demo` mode for a manual look without speaking.
- [ ] Verify: service active, pill mapped only while dictating, geometry
      centred under the HUD, live text visible in Hex's HUD.
- [ ] Document in `docs/` and commit with push.
- [ ] Phase 2: native HUD size and native caption from the Hex source.
- [ ] Phase 2 verification: build green, installed binary runs, HUD geometry
      ~196 pt wide, caption mapped under it only while dictating.
- [ ] Retire the GTK pill (`hex-hud-caption` script, unit, setup script,
      tests, docs section) once the native caption is proven.

## Risks and rollback

- An override-redirect window cannot be focused or moved by the WM; if it
  misbehaves the pill is invisible to clicks by design.
- Polling spawns `hex status` twice a second; it exits 3 harmlessly when Hex is
  down, and the loop backs off instead of spinning.
- Rollback: `systemctl --user disable --now hex-hud-caption`, delete the two
  files, `hex settings set labs.live_text off`.

## Progress and evidence

- [x] GTK caption pill built, installed as `hex-hud-caption.service`, and
      verified live: pill `188x47` at `930,644` under a `428x113` HUD at
      `810,521`, absent while idle, back on the next `hex dictation start`.
- [x] Nine offline tests pass (`python3 -m unittest tests.test_hex_hud_caption`).
- [x] Hex Labs live text turned on (`labs.live_text`, `labs.faster_live_text`).
- [x] Native source edits written in the clone; kept as
      `docs/hex-native-hud.patch` (265 lines).
- [ ] Native build and install: `cargo build --release --locked` still
      compiling; the installed `versions/3.9.1/hex` is untouched.
