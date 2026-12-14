# Kick VOD downloader

Download Kick VODs with audio at yt-dlp's best available quality, pick them
from a channel listing, and optionally transcribe each one locally at the
lowest priority. Install the required tools, list the channel, choose a VOD,
then read the download and verification result.

Run `kick-vod` after chezmoi apply (Python 3.9+, a current yt-dlp, ffmpeg, and
ffprobe on PATH; the local `whisper` CLI only for `--srt`). No sudo is needed.
The wrapper does not install or update dependencies.

```bash
kick-vod xqc --list
kick-vod xqc --date 2026-12-08
kick-vod xqc --index 1 --sample 60 --output-dir /tmp/my-vods
kick-vod xqc --index 1 2 --srt --output-dir /tmp/my-vods
kick-vod --url 'https://kick.com/xqc/videos/<36-character uuid>'
kick-vod --help
```

The default directory is `/mnt/linux-files-3/kick-vods`. Override it with
`-o DIR` or `--output-dir DIR`. The destination must be writable; filesystem
errors are reported without falling back to another drive. VOD pages resolve
at `https://kick.com/<channel>/videos/<uuid>`; the older `/video/<uuid>` shape
404s and is rejected. Ambient yt-dlp configuration is ignored.

## Selecting VODs

`--list` prints the 50 most recent VODs, newest first, with a 1-based index,
local start date and time, duration, views, and a truncated title; a
selection hint follows on stderr. Selectors are mutually exclusive:

- `--index N [N ...]` downloads those rows, in the given order.
- `--date YYYY-MM-DD [...]` downloads every VOD that started on those local
  dates; a miss lists the dates available in the window.
- `--title-match TEXT` requires exactly one case-insensitive substring match;
  ambiguity lists candidates with their `--index` rows.
- `--url` downloads one VOD page directly; the channel argument is not used.

Batch selections download in order with `[i/N]` progress. A VOD that fails
download or verification prints `FAILED [i/N] <id>: <reason>` and the run
continues; exit code is 0 only when every selection verified. A single-VOD
run propagates yt-dlp's nonzero exit code instead.

## Quality and filenames

The script uses `bv*+ba/b` with `--format-sort res,fps --format-sort-force`:
yt-dlp's best available quality, no resolution cap, matching the recorded
user preference. Kick VODs verified so far top out at 1080p60 avc1+mp4a, so
the merge target is MP4; concurrent fragment fetching (`--concurrent-fragments
5`) speeds long VODs. Immediately after each download, ffprobe checks that
audio is present and the saved resolution/frame rate meet the highest
reported format, allowing 1% frame-rate timing variation, and prints a
`VERIFIED` line. Existing same-name files are never overwritten; re-runs
re-verify and skip. Partial downloads remain for yt-dlp to resume.

Kick extractor warnings (browser impersonation, ignored HLS subtitle tracks)
are constant and benign, so they never fail a run; they stay hidden unless
`--details` is passed. Filesystem failures, mismatched metadata IDs, and
quality shortfalls return nonzero with no success path on stdout.

Filenames are `<local-date>_<title-slug>_<short-id>.mp4`, e.g.
`2026-12-08_liveclickdramanewsvideosgamesthingsstuffimportant-broa_01a25772.mp4`.
Emoji-only separators vanish from titles, so slugs can become long unbroken
words capped at 60 characters. `--sample SECONDS` (30-7200) downloads only
the opening section at full quality and appends `-sample<N>s` to the name.

## Subtitles

Kick provides no subtitles for these VODs (verified 2026-12-12: `--list-subs`
reports none; the manifest "subtitle" tracks are IVS timed metadata that
yt-dlp already ignores). `--srt` transcribes locally instead, after the VOD
download finishes and never blocking later downloads: each verified VOD queues
one `systemd-run --user` job in the shared `kick-srt.slice`, niced to 19 with
idle I/O, where the slice is capped at 25% of CPU cores and 25% of RAM
(`CPUQuota` 300% and `MemoryMax` 25% on a 12-core, 62 GiB host). The job runs
the local `whisper` CLI by absolute path with `--model <name>`
(`--srt-model`, default `small.en`; the first run downloads the model into
`~/.cache/whisper`), `--language en`, greedy beam, no conditioning, and
CPU-safe `--fp16 False`, then moves the result beside the media as
`<stem>.en.srt` and removes its temp directory. The first real use of
`small.en` fetches roughly 466 MB once. An existing `.en.srt` is never
redone; an already-active unit is not duplicated; a failed queue attempt is a
warning and never fails the verified download. Local whisper only — the
OpenAI transcription API is banned by standing workflow preference.

## Verification

```bash
python3 -m unittest discover -s tests -p 'test_kick_vod.py' -v
python3 tests/check_kick_vod_live.py
```

Offline tests run without network or installed downloader dependencies; fake
`yt-dlp`/`ffprobe`/`systemd-run`/`systemctl` binaries pin the full CLI
contract, including the transcription queue and caps. The opt-in live check
downloads a 60 s sample of a channel's newest VOD into a fresh
`/tmp/kick-vod-live-*` directory and prints PASS only after one stdout path,
a nonempty file, audio/video streams, a 45-90 s duration, and a full ffmpeg
decode. Verified live on 2026-12-14: a 60 s 1080p60 sample of xqc's newest
VOD decoded end to end, and a queued `base.en` job produced a real SRT beside
the sample with `CPUQuotaPerSecUSec=3s` and `MemoryMax=16827465728` on
`kick-srt.slice`.

The chezmoi source is `scripts/executable_kick-vod`, installed as executable
`~/scripts/kick-vod`. Run `refresh-config` to apply source changes. For
direct checkout execution, use `./scripts/executable_kick-vod`. The script
does not add a shell alias or alter the system PATH.

## Handoff

The [implementation plan](../plans/kick-vod-download.md) records evidence,
the 2026-12-12 research probes, and remaining limits. Suggested commit:
`feat: add tested Kick VOD downloader`. For Cursor review: "Review
scripts/executable_kick-vod and tests/test_kick_vod.py against
docs/kick-vod.md; run the offline suite and inspect live evidence in
plans/kick-vod-download.md. Preserve unrelated dirty changes and report
concrete correctness issues."
