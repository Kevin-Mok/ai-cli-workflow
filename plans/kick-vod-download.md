# Kick VOD downloader

Add `kick-vod`: list a Kick channel's recent VODs and download any of them
with audio at yt-dlp's best available quality, always without a resolution
cap. First target is xQc's Roblox vibe-coding series start (2026-12-08,
`01a25772-e408-7433-a9a7-4fc7a1417baa`).

## Scope and decisions

- Wrap yt-dlp like `scripts/executable_yt-dl`: no new dependencies beyond a
  current yt-dlp, ffmpeg, ffprobe. VOD pages resolve at
  `https://kick.com/<channel>/videos/<uuid>` (the `/video/<uuid>` shape 404s;
  `api/v1/video/<uuid>` is gone). The channel listing is the videos page via
  `--flat-playlist`, newest first, capped at the 50 most recent VODs.
- Always the highest quality: `bv*+ba/b` with `--format-sort res,fps
  --format-sort-force`, mirroring the recorded 2026-12-12 user preference
  (feedback.log). No resolution-cap flag. The target VOD tops out at 1080p60
  avc1+mp4a, so the merge target is MP4.
- Kick extractor warnings (browser impersonation, HLS subtitle tracks) are
  benign and constant, so extraction warnings do not fail the run (unlike
  yt-dl); raw yt-dlp diagnostics appear only on failure or with `--details`.
- Kick provides no subtitles for these VODs (verified 2026-12-12:
  `--list-subs` reports none and metadata `subtitles`/`automatic_captions`
  are empty; the manifest "subtitle" tracks are IVS timed metadata that
  yt-dlp already ignores). No subtitle flag is added. Local/API
  transcription is a possible follow-up, out of scope here.
- Selectors: `--list`, `--index N...` (1-based, newest first), `--date
  YYYY-MM-DD...` (local VOD start date, all matches that day),
  `--title-match TEXT` (case-insensitive, exactly one match required),
  `--url` (direct VOD page). `--sample SECONDS` fetches only the opening
  section at full quality for cheap verification and previews.
- Filenames: `<local-date>_<title-slug>_<uuid8>.mp4` plus a `-sample<N>s`
  suffix when sampling. Existing files are never overwritten.
- Default output `/mnt/linux-files-3/kick-vods`, sibling of yt-dl's default.
- Initial Git state is heavily dirty with unrelated tracked edits and many
  untracked files; this task only adds new files and appends docs sections,
  and stages/commits nothing without explicit approval.

## Assumptions (grounded in this session's probes)

- xqc VOD `01a25772-...` exists at 1080p60/720p60/480p/360p/160p HLS
  (yt-dlp `-F`, 2026-12-12); ids/timestamps/durations/views confirmed via
  the flat listing (37841s = 10:30:41 matches the requested VOD).
- A 120s 360p section download of the target VOD succeeded
  (`--download-sections` with `--concurrent-fragments 5`), producing
  `/tmp/opencode/kick-sample-360p.mp4` (10,335,916 bytes, 120.02s, h264+aac).

## Checklist

- [ ] Record the highest-quality preference in feedback.log.
- [ ] Write offline contract tests (fake yt-dlp/ffprobe) and observe RED.
- [ ] Implement `scripts/executable_kick-vod`; offline suite GREEN.
- [ ] Add `tests/check_kick_vod_live.py`; run it against the real channel.
- [ ] Run refresh-config; verify installed `~/scripts/kick-vod` listing,
      a 60s best-quality sample, and repeat-run preservation.
- [ ] Document: `docs/kick-vod.md`, README bullet, smoke-tests entries.

## Verification and rollback

Offline: `python3 -m unittest discover -s tests -p 'test_kick_vod.py' -v`
(no network or real yt-dlp needed). Live: `python3 tests/check_kick_vod_live.py`
(downloads a 60s best-quality sample of xqc's newest VOD into
`/tmp/kick-vod-live-*`, checks streams, duration, highest reported
resolution, and a full decode). Installed-path check after `rf` per
`tasks/lessons.md` 2026-09-19. Rollback: remove the new script/tests/docs
and run `rf`.

## Observed results

- 2026-12-12: RED observed — all 21 offline tests fail with
  `scripts/kick-vod is not implemented` before the script exists.
