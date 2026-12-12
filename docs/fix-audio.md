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

For the complementary failure class — silent AUX speakers from wrong sink
routing, a service that needs restarting, or moving every stream to
another output — use the sibling helper
[`fix-aux-speaker-audio`](smoke-tests.md#audio) (`--fix`, `--restart`,
`--sink`). `fix-audio` handles per-stream invisible mutes;
`fix-aux-speaker-audio` handles routing and service state.

## Verification

```bash
python3 -m unittest discover -s tests -p 'test_fix_audio.py' -v
```

Eleven offline contract tests run against a fake `pactl` with no audio
server needed: healthy chain, muted-stream fix, check-only mode, corked
reporting, app filtering, default-sink mute fix, missing `pactl`,
`pactl` failure, plain mode, and help. Live verification on 2026-12-12:
a deliberately muted stream was flagged by `--check` (exit 1), restored
by default mode (exit 0), and a final `--check` passed clean.
