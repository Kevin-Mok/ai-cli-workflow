# 2026-12-12: xqc MKV audio static in mpv

## Symptom

- Playing `/mnt/usb-8tb/yt/xqc-vibe-coding/xqc-takes-his-vibe-coded-roblox-slop-for-a-test-run-4.mkv`
  in mpv produces audible static about every second. The same content played
  on YouTube in the browser has no audio problem.

## Impact

- The local copy of the xqc Roblox vibe-coding series is unpleasant to watch;
  unclear yet whether the defect is in the file, the mux, or the mpv playback
  chain. Twelve sibling MKVs downloaded 2026-12-12 16:04-16:34 may share the
  problem.

## Evidence

- Container/stream facts (ffprobe): Matroska, AV1 1920x1080 60fps video plus
  Opus 48 kHz stereo audio, 57:02 duration, YouTube DASH origin
  (`MAJOR_BRAND dash`, Google handler tags), muxed by Lavf60.16.100 via
  yt-dlp/yt-dl's MKV merge.
- `ffmpeg -nostats -v warning -t 300 ... -map 0:a:0 -f null -` (first five
  minutes): no warnings, exit 0 — clean demux+decode at the ffmpeg level.
- No USB or I/O errors in the recent kernel log.

## Evidence (continued)

- Whole-file 57-minute audio decode with `ffmpeg -nostats -v warning`: no
  warnings, exit 0 — the audio data in the file is intact end to end.
- mpv 0.37 (Ubuntu apt build) links the system libavcodec.so.60 — the same
  ffmpeg 6.x libraries as the CLI, so its decode of this Opus stream is the
  same code path that decodes cleanly.
- mpv's own chain rendered 60 s to PCM (`--ao=pcm --ao-pcm-file`): Peak/RMS
  match ffmpeg's direct extraction to within 0.00005 dB, both exactly
  2,880,000 samples. The file and mpv's decode are clean.
- AV1 1080p60 software decode measures 10.9x realtime (655 fps) on the Ryzen
  5 5500 — video decode load is ruled out as the audio-deadline trigger.
- Volume-0 mpv probe on the default sink showed a continuous A/V desync
  sawtooth (~0.05 s cycle, ~5 dropped video frames per second) — the player
  fights the audio clock the whole time.
- No yt-dlp/whisper/transcription processes were running during the tests; the
  sibling `.en.srt` files are YouTube caption fetches (yt-dl `--srt`), not
  local transcription, so no CPU contention was present.
- Audio topology: default sink `alc897_dual_output` is a **virtual null
  sink** (no hardware clock) whose two `node.dont-fallback` loopbacks feed
  the retasked ALC897 device at
  `alsa_output.pci-0000_30_00.6.pro-output-0` (Pro Audio profile, 4ch
  AUX0-3), via `pipewire-pulse` (PipeWire 1.0.5). Built by machine-local
  `~/.config/pipewire/pipewire-pulse.conf.d/60-alc897-dual-output.conf`,
  modified 2026-12-06 16:53 (not repo-tracked).
- pipewire-pulse journal `spa.audioconvert: out of buffers` starvation
  events: **987 since 2026-12-06 16:53; zero between 2026-12-01 and that
  timestamp.** Events recur continuously during mpv playback sessions.
  Starved converters keep the graph running with stale fill — the audible
  ~1 Hz static, matching the known pipewire-pulse crackling issue class
  (AskUbuntu 1525336; mpv issue #9992).

## Resolution

- A/B listening results (user-confirmed 2026-12-12): direct-to-pro-output
  still had static — the null-sink/loopback chain is exonerated as the sole
  cause; `mpv --audio-buffer=1.0` on the default route was clean ("pretty
  good" per the user). The pipewire-pulse journal logged 2 more
  "out of buffers" events during the direct-to-hardware listen, confirming
  the starvation tracks mpv's small client buffer, not the routing.
- Fix: `audio-buffer=1.0` in `dot_config/mpv/mpv.conf`, applied to
  `~/.config/mpv/mpv.conf` with a scoped `chezmoi apply` (full refresh
  avoided: the working tree carries ~180 unrelated dirty managed files).
- Verification: installed `~/.config/mpv/mpv.conf` byte-identical to the
  source (`cmp`); an mpv config parse and play check exited 0; the user's
  listening test was clean.
- Blocker found while applying (pre-existing, unrelated to this fix): the
  source tree now contains both `dot_claude/CLAUDE.md` (untracked, created
  2026-12-12 16:25) and `dot_claude/CLAUDE.md.tmpl`, so every chezmoi
  command — including `refresh-config` and target-scoped apply/diff — fails
  with "inconsistent state" until the owner resolves that pair. The mpv.conf
  deployment was therefore a direct, byte-verified copy of the
  already-edited repo source as a scoped workaround; a normal
  `refresh-config` should re-apply it unchanged once the pair is resolved.
- Status: verified_fix for the mpv path. Remaining limits and follow-ups:
  other small-buffer pulse clients may still starve — a pipewire-pulse
  `pulse.rules`/`pulse.min.req` bump is the next lever if that appears;
  long-session residual crackle is unverified; the machine-local
  `~/.config/pipewire/pipewire-pulse.conf.d` drop-ins (Dec 1-6) remain
  untracked and should move under repo `dot_config/` sources next time they
  are touched.
- Related in-flight work: the Kick VOD downloader
  (`plans/kick-vod-download.md`) resumes after this fix lands. The twelve
  local MKVs are clean and need no redownload.
