# Playlist live run fails on YouTube n-challenge solver

- Date: 2026-12-12.
- Symptom: The first live `yt-dl --playlist` run (Roblox Vibe Coding,
  `PLIHzwTND2wyI`) failed every entry at the metadata stage. yt-dlp 2026.10.26
  with the Node runtime logged
  `[youtube] [jsc] Error solving n challenge request using "node" provider ...
  TypeError: a.addOnDisposeCallback is not a function` followed by
  `n challenge solving failed: Some formats may be missing`; the wrapper's
  strict policy (extractor warnings are fatal) then reported
  `FAILED [i/12] ...: metadata extraction failed or warned` for each entry.
- Impact: No playlist video downloaded in that run; it exited 1 with all
  listed entries failed. The wrapper itself behaved as designed — it refused
  to claim success on incomplete format data.
- Evidence: failed-run log retained at
  `/mnt/usb-8tb/yt/xqc-vibe-coding.failed-run-2026-12-12.log` (background
  shell `sh_26c101d8d001FphV3dblrnu9wy`); effective binary
  `/home/kevin/.local/bin/yt-dlp` reporting 2026.10.26. Upstream:
  [yt-dlp#18123](https://github.com/yt-dlp/yt-dlp/issues/18123) — the same
  `addOnDisposeCallback` failure on November 2026 players
  (`05a4ffc0`, `b485e332`, `b17b74e6`, `92eef845`), fixed in stable
  **2026.11.23** via [yt-dlp/ejs#80](https://github.com/yt-dlp/ejs/pull/80)
  (keep top-level inheritance calls when preprocessing players). Latest
  stable is 2026.12.06.
- Lookup record: `postmortem_memory.py search "n challenge solving
  failed"` returned no applicable tracked finding (console-readiness and
  guest-password matches only). Closest tracked knowledge was the yt-dl
  installed-downloader-routing finding; the
  [2026-09-19 incident](2026-09-19-yt-dlp-installed-version.md) is the
  applicable precedent for the remedy. A fresh reproducer was used instead
  of assuming the old remedy.
- Root cause: Outdated installed yt-dlp/EJS solver versus a YouTube player
  change — same class as the Sep 19 incident, new upstream trigger.
- Resolution: `yt-dlp -U` updated the installed executable from 2026.10.26
  to stable 2026.12.06; the unchanged wrapper then extracted metadata
  cleanly.
- Verification: post-update reproducer
  `yt-dlp --ignore-config --no-playlist --js-runtimes node --skip-download
  --dump-single-json` on the first playlist entry returned 34 video
  formats, best 1920x1080@60, with zero bytes of stderr. The relaunched
  playlist run then downloaded entry 1 (1.26 GB MKV) without any extractor
  warning before an operator process kill (not a downloader fault)
  interrupted its verification pass; a `--no-overwrites` duplicate-skip
  probe (jNQXAC9IVRw) confirmed yt-dlp still writes the
  `after_move:filepath` report for existing files, so relaunches re-verify
  rather than fail. The completed playlist run evidence is recorded in
  [the plan](../../plans/yt-playlist-download.md).
- Status: Resolved.
- Remaining limits: n-challenge solving stays version-gated against future
  YouTube player changes; keep yt-dlp current when this wrapper reports
  metadata warnings. The strict no-warning policy means a genuinely
  intermittent verify-time extractor warning would fail that entry; no such
  organic flake was observed (the one occurrence was the operator kill
  above), so no retry logic was added.
