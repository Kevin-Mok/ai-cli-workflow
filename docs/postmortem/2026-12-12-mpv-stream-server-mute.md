# mpv silent despite selected audio: server-level stream mute

- Date: 2026-12-12.
- Symptom: `mpv xqc-tries-vibe-coding-a-roblox-game-1.mkv` showed a selected
  opus audio track and an open PipeWire AO, but no sound during playback.
  mpv's own status line showed no muted state, suggesting the file or
  pipeline was fine.
- Impact: A freshly verified playlist download appeared broken to the user
  while the media itself was intact.
- Evidence: `ffmpeg -ss 1800 -t 90 -af volumedetect` on the file measured
  mean -25.2 dB / max -5.8 dB (the adjacent playlist entry measured
  -25.1 dB / -5.7 dB), proving real audio signal in both downloads.
  `pactl list sink-inputs` then showed mpv's stream with
  `Mute: yes ... Corked: yes` at the PipeWire/Pulse layer, invisible to
  mpv's own UI; the default sink was unmuted at 47% volume.
- Root cause: The mpv sink-input was muted server-side (not by mpv), and
  the client was additionally paused (corked). The origin of the
  server-level mute was not identified in this session.
- Resolution: `pactl set-sink-input-mute 100010 0` cleared the stream mute;
  re-inspection showed `Mute: no` for mpv's sink-input. Uncorking (resuming
  the paused client) restores audible playback on the unmuted stream.
- Status: Resolved (stream unmuted; user resumes playback).
- Remaining limits: The delivered-download verifier proves an audio stream
  exists and its parameters, not audibility — consistent with its documented
  scope. If the server-level mute recurs, inspect wireplumber's restored
  stream state for the client before checking the media.
- Follow-up: When a delivered media file "has no sound", first measure the
  file's actual levels (volumedetect), then check the client's sink-input
  mute/cork state; do not blame the download first.

## Fix follow-up

The chat-only diagnostic sequence is now the reusable `fix-audio` script
(`scripts/executable_fix-audio`, installed as `~/scripts/fix-audio`). It
reports the default sink and every client stream with its true
server-level Mute and Corked state, unmuting server-muted streams (and a
muted default sink) by default; `--check` reports only and exits 1 while
any mute exists, and an app-name substring filters streams. Volumes,
routing, and pause states are never changed; corked streams are reported
as `paused in its client; press play there`.

Live verification on 2026-12-12: with the healthy chain, `fix-audio
--check` listed all streams and exited 0. After deliberately muting an
opencode stream (`pactl set-sink-input-mute 99779 1`), `--check` flagged
it and exited 1; default mode restored it and exited 0; a final
`--check` passed clean. Offline contract tests: 11 passing
(`tests/test_fix_audio.py` with a fake `pactl`). The sibling
`fix-aux-speaker-audio` covers the complementary routing/service failure
class (wrong sink routing, service restarts, moving every stream);
`fix-audio` covers per-stream invisible mutes. See
[the plan](../../plans/fix-audio.md).
