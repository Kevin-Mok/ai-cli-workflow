# Move from yt-dl to bxyt

Install [bxyt](https://github.com/blood-stack/bxyt) 0.2.0 or newer, choose your output directory and replace `yt-dl` with `bxyt`. Blood handles video, playlist and channel downloads. Existing channel archives work in place.

## Install and migrate

Run `scripts/install` from a bxyt checkout and put `~/.local/bin` on PATH.
Keep current [yt-dlp](https://github.com/yt-dlp/yt-dlp#installation), FFmpeg,
ffprobe and a supported JavaScript runtime available. No sudo is needed.
The deprecated `~/scripts/yt-dl` prints a warning to stderr and executes bxyt.
Its legacy default remains `/mnt/linux-files-3/yt-vids`. Pass `-o` or
`--output-dir` to override it. Without that override the launcher supplies
the old path explicitly, bypassing bxyt configuration and mount checks.
For direct bxyt calls, configure the YouTube directory and optional mount
in `~/.config/bxyt/config.json` or pass `-o`. Without settings bxyt uses
the current directory. Use the same folder to reuse archived IDs.

```bash
bxyt 'https://www.youtube.com/watch?v=oLOzkH0zVZo' -o /tmp/my-videos
bxyt --srt 'https://www.youtube.com/watch?v=oLOzkH0zVZo' -o /tmp/my-videos
bxyt --playlist 'https://www.youtube.com/playlist?list=EXAMPLE' -o /tmp/my-playlist
bxyt 'https://www.youtube.com/@xQcOW/videos' --latest 10 --srt -o /tmp/my-channel
bxyt --plain --help
```

## Video links

Watch, youtu.be, shorts, live, and embed video URLs are accepted. Playlist-only
URLs are rejected with a hint to add `--playlist`; playlist and tracking
parameters on video links are removed. Without the flag exactly one video is
downloaded. Ambient yt-dlp configuration is ignored; no
browser cookies are read unless `--cookies-from-browser` names a browser
profile (`chrome`, `firefox`, or `chrome:Default`; add `+gnomekeyring` for
GNOME keyring decryption, for example `chrome+gnomekeyring`). Cookies are
needed for YouTube's bot checks and subtitle rate limits; the scheduled channel
sync passes `--cookies-from-browser chrome+gnomekeyring`.

The script uses `bv*+ba/b`: yt-dlp's best available video, adding its best
audio-only stream when the video does not already contain audio, with a combined
format fallback. There is no resolution cap or MP4/M4A preference. Quality is
ranked with resolution then frame rate first (`--format-sort res,fps
--format-sort-force`), followed by yt-dlp’s other quality preferences; see the
[upstream selection rules](https://github.com/yt-dlp/yt-dlp#format-selection).
Separate streams merge into MKV without transcoding or quality loss. A combined
download keeps its original container. Files use only the video title in lowercase ASCII kebab-case,
e.g. `my-video-title.mkv`, without a video ID. Spaces and punctuation
become hyphens, accents are normalized, and empty slugs use `video`. Titles
are capped at 160 characters. No JSON sidecar is created: metadata is fetched
in memory for naming and quality verification. Existing media is not overwritten;
older ID-only files and old sidecars are left untouched. A changed YouTube
title or naming convention can produce a new filename on a later run.
Different videos can share a title; use separate `-o` directories in that case.
Existing same-name files are preserved, and the quality check does not prove
the identity of an existing file. Partial
downloads may remain for yt-dlp to resume. Keep output outside the repository.
Use a fresh output directory when upgrading an earlier download's quality:
existing same-name media is preserved, not automatically upgraded.

Stderr shows download percentages when available, elapsed updates while
waiting and verification results. Use `--details` for timings, child status
and recognized error hints. Raw provider diagnostics may contain credentials
and stay private. Use `--plain` to remove icons.
Success prints one absolute final media path to stdout. Diagnostics go to
stderr. Exit codes: 0 success, 2 argument error, 1 missing dependency/local
error; downloader failures preserve yt-dlp's nonzero code, and interruption
returns 130. Immediately after downloading or reusing an existing file, the command runs
ffprobe and fetches fresh yt-dlp formats. It verifies audio is present and the
saved resolution/frame rate meet the highest reported video format, allowing
1% frame-rate timing variation (for example, 29.808 average fps versus nominal
30 fps). Resolution is not relaxed, and substantial FPS drops still fail. A concise
`VERIFIED` message on stderr explicitly reports 4K dimensions (long edge at least 3840 pixels) or higher, or that
4K was not reported. Portrait videos use their shorter dimension for resolution.

A lower-resolution/FPS file, missing audio, probe failure, extraction warning,
or unavailable metadata returns nonzero and prints no success path. The file
is retained; use `-o` with a fresh directory to replace an older low-quality
download without overwriting it. This check uses fresh metadata, not an old
sidecar, and has 60-second probe and 180-second extraction timeouts.

## Playlist downloads

Add `--playlist` to download every listed video of a playlist instead of one
video. Accept either a `youtube.com/playlist?list=...` link or any accepted
video link carrying a `list=` parameter; entries are processed in listed
order. Each entry reuses the exact single-video pipeline: full metadata
fetch for naming, the same format selection and merge, and the strict
per-video quality verification, so every saved file meets the
resolution/frame-rate guarantee above. One absolute media path per verified
video is printed to stdout in playlist order; stderr shows `[i/N]` entry
progress and a final `playlist finished: N/M videos verified` summary.

The playlist is listed once with `--flat-playlist` before downloading. If
the playlist count reported by yt-dlp differs from the listed entries, the
run fails instead of silently downloading a subset. Listing-level warnings
are not fatal (real playlists emit benign "unavailable video is hidden"
notices); per-video format warnings stay fatal as before. An entry that is
unavailable, fails to download, or fails verification is reported as a
`FAILED [i/N] <id>: <reason>` line and the run continues with the next
entry. Exit code is 0 only when every listed entry verified, otherwise 1;
entries YouTube still lists as unavailable are a normal cause. Re-running
resumes: already-downloaded files are skipped and re-verified. Duplicate
titles inside one playlist collide under the preserved-name rule; use a
separate directory in that case.

## Channel downloads

A channel URL (`/@handle`, `/channel/<id>`, `/c/<name>`, or `/user/<name>`,
optionally with `/videos`, `/shorts`, or `/streams`) switches to channel
mode without `--playlist`; a bare channel URL defaults to its `/videos` tab
and query parameters are discarded. Channel mode lists the newest uploads
and processes them in that order. It defaults to the latest 30 entries so a
whole channel history is never downloaded; override the cap with
`--latest N`. `--latest N` also limits playlist mode to the first N listed
entries. Per-entry failures continue and exit 1 as in playlist mode; the
summary reads `channel finished: D downloaded, S already archived, F failed`.

Use `--latest` only for channels or playlists. Pass a channel URL without `--playlist`.

Channel mode keeps `<output>/.yt-dl-archive`, a yt-dlp-style text archive
of `youtube <id>` lines. Entries whose video ID is already recorded are
skipped without downloading or re-verification, so a later YouTube title
change does not cause a duplicate download. A video ID is recorded only
after its file passes verification, so failed or interrupted entries retry
on the next run. Deleting the archive file makes all listed entries
eligible again. Archived entries are not re-checked for subtitle backfill;
use the video URL or playlist mode for that.

### Scheduled channel sync

`yt-xqc-sync.timer` runs `yt-xqc-sync.service` every day at 10:00 local
time. The service uses the compatibility launcher with an explicit output
directory. It syncs the latest 30 uploads of
`https://www.youtube.com/@xQcOW/videos` with English subtitles into
`/mnt/usb-8tb/yt/xqc-vibe-coding`, skipping video IDs already recorded in the
channel archive. It reads Chrome cookies through the GNOME keyring
(`chrome+gnomekeyring`) to avoid YouTube bot checks and subtitle rate limits;
this needs the `secretstorage` Python package and an unlocked login keyring
(`python3 -m pip install --user --break-system-packages secretstorage`).
It is oneshot, nice 10, idle I/O, and takes a non-blocking
lock at `~/.cache/yt-xqc-sync.lock` so overlapping runs exit 0 without
downloading. The service is skipped when `/mnt/usb-8tb` is not mounted,
which prevents filling the root filesystem. Output appends to
`~/.local/state/yt-xqc-sync.log`, rotated at the start of a run once it
exceeds 5 MB.

```bash
systemctl --user list-timers yt-xqc-sync.timer
systemctl --user start yt-xqc-sync.service
tail -n 20 ~/.local/state/yt-xqc-sync.log
systemctl --user disable --now yt-xqc-sync.timer   # stop the schedule
```

The chezmoi sources are
`dot_config/systemd/user/yt-xqc-sync.service` and
`dot_config/systemd/user/yt-xqc-sync.timer`. Run `refresh-config`, then
`systemctl --user enable --now yt-xqc-sync.timer`.

### Vibe-coding gap sync

`xqc-vibe-sync` downloads only the missing vibe-coding uploads between the
newest video already on disk and xQc's newest upload. It lists the channel
newest-first with yt-dlp, stops at the first video whose ID is in
`.yt-dl-archive` or whose title stem matches a local media file, and filters
out reacts and unrelated titles with a default keyword regex. Each remaining
video goes through `bxyt --srt` in the target directory, and the script appends
its verified ID to the channel archive so reruns stop there. Transient bxyt
failures (bot checks, 429 rate limits) retry twice by default.

```bash
xqc-vibe-sync --dry-run
xqc-vibe-sync
xqc-vibe-sync --all --latest 50
xqc-vibe-sync --dir ~/vids --source @xQcOW --match 'roblox|unreal'
```

Defaults are the `@xQcOW/videos` channel and `/mnt/usb-8tb/yt/xqc-vibe-coding`.
`--all` ignores both title filters. `--cookies-from-browser`, `--retries`,
`--retry-delay`, `--json`, `--plain` and `--quiet` behave like the other
downloaders. Verified paths print to stdout; progress prints to stderr. Exit
codes: 0 ok, 2 usage or invalid input, 3 listing or download failure, 130
interrupted. The daily timer above still syncs every upload; repoint
`yt-xqc-sync.service` at `xqc-vibe-sync` if you want only vibe-coding titles
in the archive.

## Subtitles

Add `--srt` in either mode to also save English subtitles. After a video is
downloaded and verified, a separate best-effort pass fetches English
subtitles (manual first, auto-generated otherwise), converts them to SRT,
and writes them beside the video with the same title stem, e.g.
`my-video-title.en.srt`. The pass also covers already-existing videos, so
adding `--srt` to a completed run backfills subtitles without
redownloading. Subtitles never fail a verified video: when no English
subtitles exist or the fetch fails, the run prints a warning and continues.
The requested language is exactly `en` — broad patterns like `en.*` also
match YouTube's many auto-translated variants, which slows fetching and can
trip rate limits.

### Backfilling missing subtitles

`srt-backfill` fills gaps left after a download without touching media. It
scans a directory for `*.mkv`/`*.mp4` files whose sibling `<stem>.en.srt` is
missing or empty, maps each stem to a video ID from a channel or playlist
listing (same title-to-filename rule as `bxyt`), and fetches English
subtitles only.

```bash
srt-backfill /mnt/usb-8tb/yt/xqc-vibe-coding --source @xQcOW
srt-backfill ~/vids --source @someone --cookies-from-browser chrome --json
srt-backfill ~/vids --id my-video-title=dQw4w9WgXcQ --dry-run
```

A listing match uses the newest 30 entries by default; raise it with `--latest
N` or list everything with `--all`. Use `--id STEM=VIDEOID` (repeatable) when a
YouTube title changed or several uploads share a slug. Rate-limited subtitle
fetches retry with a growing delay (`--retries`, `--retry-delay`); cookies from
a browser are the reliable fix for HTTP 429 or the bot check. Media is never
downloaded or re-verified, so the script is cheap to rerun. Exit codes: 0 all
subtitles present or saved, 2 usage or invalid input, 3 unresolved stems or
fetch failures.

The script enables Node when installed; Deno remains enabled by yt-dlp by
default. Follow upstream version requirements. Verification means highest
resolution/frame rate **reported by the extractor**, not proof of every format
YouTube could offer, HDR/bitrate superiority, or full media integrity. Use the
live verifier for a full decode. A format-extraction warning deliberately makes
the quality result inconclusive instead of claiming success.

## Verification

```bash
python3 -m unittest discover -s tests -p 'test_yt_dl.py' -v
python3 -m unittest discover -s tests -p 'test_yt_dl_quality.py' -v
python3 -m unittest tests.test_srt_backfill -v
python3 tests/check_yt_dl_live.py
```

The first three commands run offline. The launcher tests use a fake bxyt.
The downloader integration tests need bxyt on PATH and supply fake media tools.
The last command is an optional live download. Only run it when authorized.
The additional quality-selection tests require the yt-dlp Python package in the
chosen Python environment (otherwise they explicitly skip). They exercise its
real selector against a 1080p MP4 / 4K WebM ladder with competing audio streams
and a combined-only fallback; no network or media download is involved.
The opt-in live check downloads the supplied video into a fresh `/tmp/yt-dl-live-*`
directory and retains the files. It checks ID, file size, video/audio streams,
duration within two seconds or 1% of source metadata, and a full ffmpeg decode.
The download and decode each have a 15-minute timeout. A platform/network error
fails the check; it is never reported as a passed media verification.

The chezmoi source is `scripts/executable_yt-dl`, installed as executable
`~/scripts/yt-dl` on GUI-enabled hosts. `scripts/executable_srt-backfill`
installs as `~/scripts/srt-backfill`. Run `refresh-config` to apply source
changes. For direct checkout execution, use `./scripts/executable_yt-dl`.
The script does not add a shell alias or alter the system PATH.

## Historical Python wrapper results

The installed yt-dlp 2025.10.22 failed the supplied URL with HTTP 403 during
verification. An isolated yt-dlp 2026.8.19 downloaded it successfully; see the
[live-download incident record](postmortem/2026-09-18-yt-dl-live-download.md).
Before the highest-quality selector revision, all live checks passed, including
full decode: 1,395,213,482 bytes, audio and
video streams, and 6351.238095 seconds versus source duration 6351 seconds.
The retained file is `/tmp/yt-dl-live-xurxudir/oLOzkH0zVZo.mp4`.
That version warned that no supported JavaScript runtime was enabled, so some
formats might be unavailable. Install a supported runtime following the upstream
instructions for reliable access to all formats.

After the highest-quality revision, a live format-selection check on the same
URL selected AV1 1080x1920 at 30 fps plus Opus audio (399+251), matching the
highest resolution listed by the extractor. The check used current yt-dlp with
Node enabled and did not download another copy; the prior MP4 remains unchanged.
All 15 CLI and real-selector tests passed in that runtime. See the
[plan](../plans/youtube-downloader.md) for exact commands and evidence.

The installed executable was updated to 2026.08.19 on September 19; see the
[installed-version follow-up](postmortem/2026-09-19-yt-dlp-installed-version.md).

See the [migration checks](../plans/yt-dl-deprecation.md) for current evidence
and the [original downloader plan](../plans/youtube-downloader.md) for historical tests.
