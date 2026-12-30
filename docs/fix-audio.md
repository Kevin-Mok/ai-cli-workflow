# fix-audio

Restore sound when a player looks fine but is silent. A stream muted at
the PipeWire/Pulse server layer is invisible to the playing client, so
mpv or any player shows normal output with no sound. Run `fix-audio` to
scan the whole chain, see every stream's true state, and clear
server-level mutes in one command; use `--check` when you only want a
report.

```bash
fix-audio
fix-audio --check
fix-audio mpv
fix-audio --watch
fix-audio --help
```

Requires `pactl` (from `pipewire-pulse`/`pulseaudio-utils`) on PATH; no
sudo. The chezmoi source is `scripts/executable_fix-audio`, installed as
executable `~/scripts/fix-audio`. Run `refresh-config` to apply source
changes.

`fix-audio` reports the default sink with its volume and mute state, then
one line per client stream: app name, routed sink, and whether it is
muted or paused. By default it unmutes server-muted streams and a muted
default sink — the invisible failure where the client itself shows no
muted state. `--check` changes nothing and exits 1 when any mute exists,
so it works as a scripted gate; an optional app-name substring (e.g.
`fix-audio mpv`) filters the report to matching streams.

Never changed: stream volumes, the default sink selection, stream routing,
and pause states. A corked stream is reported as `paused in its client;
press play there` — resume it in the player. When nothing is muted but a
specific media file is still silent, `--check` prints the file-level
hint: measure the file's actual levels with
`ffmpeg -ss 60 -t 30 -i FILE -af volumedetect -f null -` before
suspecting the audio chain.

Exit codes: 0 = nothing muted remains (clean or fixed), 1 = mutes remain
(`--check`) or a `pactl` call failed or produced unparseable output,
2 = usage error. Emojis decorate all human output; `--plain` or
`CLI_PLAIN=1` keeps it ASCII.

## Autofix service

`fix-audio --watch` only manages the default sink mute and never changes
stream or hardware-sink mutes, volumes, or routing. It runs at startup and
after each `pactl subscribe` sink or server event (client
connect/disconnect noise is ignored). If the default sink is muted without
the intentional-mute marker, it clears the mute and logs the sink name.

Super+M and the mute media key still work: `audio-mute` writes
`${XDG_RUNTIME_DIR:-$HOME/.cache}/audio-mute/intentional-default-sink-mute`
under the shared `audio-mute/lock` while the default sink is deliberately
muted, and the watcher leaves that mute alone. The marker is removed when
the sink is unmuted or when manual `fix-audio` clears the default sink.
Runtime-directory state resets at logout, so a mute restored across login is
treated as accidental and fixed.

The chezmoi source for the unit is
`dot_config/systemd/user/audio-autofix.service`, installed as
`~/.config/systemd/user/audio-autofix.service`. Apply changed scripts and
the unit, then reload and enable the service:

```bash
chezmoi apply ~/scripts/fix-audio ~/scripts/audio-mute ~/.config/systemd/user/audio-autofix.service
systemctl --user daemon-reload
systemctl --user enable --now audio-autofix.service
systemctl --user status audio-autofix.service --no-pager
journalctl --user -u audio-autofix.service -n 20 --no-pager
```

Limitations: a third-party mixer that mutes the default sink without
updating the marker is treated as accidental and unmuted. Suspend the
service before relying on such a tool for an intentional default-sink mute.

For the complementary failure class — silent AUX speakers from wrong sink
routing, a service that needs restarting, or moving every stream to
another output — use the sibling helper
[`fix-aux-speaker-audio`](smoke-tests.md#audio) (`--fix`, `--restart`,
`--sink`). `fix-audio` handles per-stream invisible mutes;
`fix-aux-speaker-audio` handles routing and service state.

## Microphone speech level

[`mic-level`](smoke-tests.md#audio) records a few seconds from the default
input and judges it the way a speech detector does, so a quiet microphone
shows up before dictation silently drops the audio:

```bash
mic-level                      # 6 s from the default input, then a verdict
mic-level --seconds 4 --plain  # ASCII report
mic-level --analyze talk.wav   # judge an existing recording, no capture
mic-level --devices            # list sources, * marks the default
```

Healthy peaks sit near −20 dBFS and averages above −45 dBFS; `--min-peak`
and `--min-mean` move those floors. Exit codes: `0` healthy, `2` usage,
`3` capture failed, `4` too quiet or clipping. Written for Hex dictation, where
a −34 dBFS capture was discarded as silence before transcription.

```bash
python3 -m unittest discover -s tests -p 'test_mic_level.py' -v
```

## Verification

```bash
python3 -m unittest discover -s tests -p 'test_fix_audio.py' -v
```

Nineteen offline contract tests run against a fake `pactl` with no audio
server needed: healthy chain, muted-stream fix, check-only mode, corked
reporting, app filtering, default-sink mute fix, missing `pactl`,
`pactl` failure, plain mode, help, and watch-mode behavior (unmarked mute
cleared, intentional marker respected, stale marker cleared, stream mutes
untouched, invalid flag combinations rejected). Four `test_audio_mute.py`
tests cover the shared marker and existing mute UI behavior. Live
verification on 2026-12-12: a deliberately muted stream was flagged by
`--check` (exit 1), restored by default mode (exit 0), and a final `--check`
passed clean.
