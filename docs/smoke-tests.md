# Smoke Tests

Use this checklist to confirm that a changed part of `/home/example/linux-config`
works as expected. Find its section, carry out the `Action`, and compare the
result with `Expected`. When a change adds a manual check or reveals a gap,
update the relevant entry or add one under the right area, replacing stale
checks rather than duplicating them. Post-commit, push and every task completion handoff
must select commands that directly exercise or verify the completed result through the
actual CLI, app, API, or generated artifact and expose an observable result.
Automated tests, linters, type checks, builds, Git hygiene checks and source-text
searches run before completion and any commit; do not use them to fill the handoff command list.

## Gauntlet loop

**Action** Give `$gauntlet` three prompt trials. Maximize the mean with a one-point minimum gain and valid JSON on every case. Baseline scores 70/80. A scores 80/90 with invalid JSON, B scores 74/82 and C scores 75/81. Holdout scores are 81 for baseline and 74 for B.

**Expected** Reject A, keep B over tied C in tuning, then retain the original after the holdout loss. Stop without tuning on the holdout.

**Action** Repeat with `$gauntlet evaluate only`.

**Expected** Report the baseline mean of 75 and stop before trials, edits or holdout checks.

## Public link previews

- **Action** — Run `~/coding/blood/blink/target/blink https://github.com/Kevin-Mok/ai-cli-workflow --all --audit` before and after an authorized preview update.
- **Expected** — Five estimates identify the winning tags. Compare the served image at 400 px and the description against the proposed pair. Flag stale results and leave feedback-only requests unchanged.

## Blood App

- **Action** — In a fresh terminal, run `bash ~/.agents/skills/blood-app/scripts/bootstrap sample --root (mktemp -d) --toolchain 0.0.25 --native` in fish.
- **Expected** — The preview lists the workspace, native shim and tests. It creates no project. Omitting the pin exits 2. Claude and Codex both resolve `$blood-app` to the same skill.

## Blood i3 panel on ubuntu-h7

- **Action** — Run `scripts/switch status` in the Blood bar checkout, then change workspace and enter and leave resize mode.
- **Expected** — One BloodBar dock owns each bottom edge. Focus and mode markers update immediately. The three heights remain 88, 77 and 112 pixels on HDMI-0, DVI-D-0 and DP-2.
- **Action** — For recovery run `scripts/switch legacy`. After checking the old panels, use `scripts/switch blood` with a qualified binary to return.
- **Expected** — All three original i3bars return on rollback. Re-enabling restores three docks under a single process. Preserve `~/.config/i3/active-bars.conf` and `~/.config/i3/legacy-bars.conf` on this host.

## Spotify snap startup cache

- **Action** — Close desktop Spotify. Run `du -sh ~/snap/spotify/common/.cache/spotify` and `~/scripts/spotify-clean --clean-only`, then start Spotify with `Mod4+s` or the fish `spotify` function. With Spotify running, run `~/scripts/spotify-clean --clean-only` again.
- **Expected** — Cleanup removes oversized `Data`, Chromium cache, and `Users/*/primary.ldb` data while preserving snap config/prefs and `Storage`. The cleanup command refuses to clean while Spotify runs. Spotify opens logged in through the normal desktop launcher.

## Spotify through the Vole Chrome microphone

- **Action** — On the ALC897 PC with the motherboard set to Pro Audio, start desktop Spotify after login. Select Spotify Virtual Mic in Discord and play a track. Listen through each jack and from a second Discord account, then pause.
- **Expected** — The track reaches both jacks and the caller. Pausing silences all three. Chrome stays on the motherboard. After a planned Pulse restart, run `bash tests/test_spotify_headphone_links.sh` to verify the restored routes.

- **Action** — After a reboot or a planned PipeWire Pulse restart, run `pactl list short sinks` and `pactl list short sources` before starting playback. Open Chrome Discord Web's microphone picker.
- **Expected** — There is one `spotify_cable`, one `spotify_virtual_mic`, and one `spotify_cable.monitor`. Discord Web offers **Spotify Virtual Mic**. The regular speakers and physical microphone remain the defaults when connected.
- **Action** — Follow the [Spotify virtual mic handoff](handoffs/2026-11-25-spotify-virtual-mic.md) to play Spotify in Firefox and connect Vole to Discord voice in Chrome. Pause Spotify, then play audio through Chrome with Spotify paused. On a planned reconnect, check the active Discord recording again.
- **Expected** — Firefox Spotify routes to Spotify Cable and Chrome playback routes to the regular output. Listeners hear music from Vole when Spotify plays and silence when it pauses, including while Chrome plays unrelated audio. After reconnect, the named virtual mic works or the handoff's monitor fallback restores the Discord stream.
- **Action** — When using Discord desktop to send music, select **Spotify Virtual Mic** on the sending account and set **Voice & Video → Input Profile → Studio**. Listen through quiet and loud passages from a second account, then pause Spotify.
- **Expected** — The music plays continuously and stops when Spotify pauses. If the received audio cuts out, compare the cable monitor and virtual mic for gaps. If both are continuous, check packet loss and jitter on the receiving client during a dropout.

## mpv and bvid through the MPV virtual microphone

- **Action** — Play a file with `mpv --sink=mpv_cable FILE`, or move a running player with `pactl list short sink-inputs` then `pactl move-sink-input <id> mpv_cable`. In Discord, select **MPV Virtual Mic** and join or reconnect.
- **Expected** — `pactl list short sinks` shows one `mpv_cable`; `pactl list short sources` shows `mpv_cable.monitor` and `mpv_virtual_mic`. The caller hears the file, both jacks play it too, and ordinary desktop audio stays out of the mic. Pausing mpv silences the caller. Selecting the Blue Snowball in Discord stops sending media.
- **Action** — After a planned `pipewire-pulse` restart, run `pactl list short sinks`, `pactl list short sources`, and `pw-link -l | grep mpv_monitor`.
- **Expected** — The drop-in recreates both devices and the two monitor loopbacks (`mpv_monitor_capture_0/2`) to `alsa_output.pci-0000_30_00.6.pro-output-0`.

## Native Firstmate with Codex

- Action: Follow `docs/firstmate.md`; run `codex resume -C /home/kevin/coding/firstmate`
  and select the existing owning primary, or return to its already open terminal.
  Expected: Requests go directly to native Firstmate. It confirms its actual home
  and current work; startup does not create a competing owner or resume a human pause.
- Action: For a genuinely new fleet only, run `codex -C /home/kevin/coding/firstmate`.
  Expected: Codex loads Firstmate instructions and normal startup. Ordinary trust
  checks apply; an existing-owner conflict is preserved rather than cleared.
- Action: Give the owning primary the CTO preference message in `docs/firstmate.md`
  and ask it to confirm the saved rules through its normal memory workflow.
  Expected: Durable decision/reporting preferences live in that home's private
  `data/captain.md`; setup alone starts no task or worker. Task permissions stay separate.
- Action: In the Firstmate Codex input, request `$bearings`; for a separately
  authorized bounded away run, use `$afk` and confirm scope, deadline and permissions.
  Expected: Fresh status distinguishes verified results and unknowns. The owning
  primary follows native supervision and honors pauses, deadlines and delivery limits.
- Action: From the installed Firstmate code root, render
  `bash bin/fm-supervision-instructions.sh --harness codex --read-only 0 --afk 0`.
  Expected: `Mode: Codex foreground checkpoint.` Rendering launches no monitor or worker.

## Native Firstmate Discord channel (Claude primary)

- Action: Run `fm-firstmate-channels status`; confirm `systemctl --user is-enabled firstmate-discord-bridge.service` is disabled/inactive; launch one primary with `fm-firstmate-channels launch --resume` and send an owner DM while idle.
  Expected: One Claude turn starts, one reply references the originating message ID, non-owner DMs are ignored, and `state/discord-inbox/<id>.json` shows `replied` with an outbound ID while `state/.wake-queue` gains no row.
- Action: Start a bounded multi-step read-only task from Discord, then send a second owner message while it is running.
  Expected: The same session/turn is steered, the PID/lock is unchanged, no duplicate supervisor appears, and output is not corrupted.
- Action: Ask for a résumé summary and a destructive action such as `git push` or config edit; deny or use a wrong token, then send exact `APPROVE <id>` from the allowlisted owner.
  Expected: Résumé `.tex`/PDF/PII/content and attachments are blocked; the action remains blocked until the exact single-use approval, consumes the token once, and creates no duplicate Discord messages after retry or restart.
- Action: Run `systemctl --user list-timers fm-discord-healthcheck.timer` and `/usr/bin/python3 /home/kevin/coding/firstmate/bin/fm-discord-healthcheck.py --test-alert`; also run the healthcheck normally with the bridge healthy.
  Expected: Timer next elapse is 16:00 America/Toronto daily; test alert arrives as one private owner DM through bot REST; healthy check exits 0 silently and writes `state/discord-health.json` with `ok: true`.

## Jarvis Discord bridge

- Action: Follow [Jarvis Discord bridge smoke tests](jarvis-smoke-tests.md): run the terminal preflight, then copy-paste the one-line commands in channel order starting with a dedicated thread under `#jarvis`.
  Expected: The bridge is active, command replies match the documented strings, and each selected OpenCode and Claude model returns its `JARVIS_OK <CASE>` marker; session recall, owner refusal, approvals, and privacy blocking behave as listed.
- Action: Check the full model matrix including default `1214`, free `1214-free`, `glm`, explicit OpenCode IDs, and Claude `sonnet`, `opus`, `haiku`, and `fable` where available.
  Expected: Each supplied model shows its exact `/status` model and effort, returns the matching marker without adding text, and provider failures appear as explicit `agent failed` or timeout replies.
- Action: Run `kevin-dialogue --dry-run --messages 2 --topic smoke --plain --quiet`, then post a short real run with `kevin-dialogue --messages 2 --topic smoke --delay 0` and verify the configured channel shows heading `Kevin 1` then `Kevin 2` in order. Also run `kevin-dialogue --dry-run --server jarvis --messages 2 --topic smoke --json` and confirm `server` is `jarvis` without needing a token or channel.
  Expected: Dry run prints `DRY RUN`, one `## 🧢 Kevin 1:` heading block, and one `## 🧢 Kevin 2:` heading block without posting; the real run prints a posted summary, leaves progress free of secrets, and the channel contains both ordered messages. The named-server dry run exits 0 and reports the selected server name.
- Action: In `#jarvis`, send a plain instruction, then send `wsg` while another turn is still running. Send a second new task in the same channel, then reply to the first task's bot message with a follow-up.
  Expected: No echoed `🪨 read:` message appears. The bridge posts a reply reference to your message with the AI's `🪨 understood:` paraphrase (for OpenCode before the turn finishes), then the reply body, then a separate reply containing only the copy-paste resume command. New tasks run in parallel sessions; a reply to a task's bot message resumes only that session. `wsg` replies with run state, queue counts, and the resume command; restarting mid-queue replays waiting prompts without reposting the in-flight turn.

## Instruction-size benchmark

- Action: Run `./scripts/trim-benchmark --check --plain` from this checkout.
  Expected: Old/new/percent rows for loaded, description and body bytes plus
  skill count, followed by `Budgets: PASS`. This is a bytes/4 estimate, not billed
  tokenizer usage; loaded totals exclude external installed skill catalogs.
- Action: Run `./scripts/trim-benchmark --json` and inspect `skills`, `totals`
  and `comparison`; run with `--baseline` pointing to a saved JSON report.
  Expected: Each skill has description/body/file metrics; current bodies do not
  enter loaded totals. BASELINE.json pins current main; BASELINE-original.json retains the immutable original experiment.

## Isolated skills proposal review

- Action: Read benchmarks/trim/PR-VALIDATION.md and OVERNIGHT-REPORT.md before approving PR3.
  Expected: Current main8662fa3c, current static costs, routing, tests and limits are explicit; the historical visual review is marked superseded. Main and live configuration remain unchanged.
- Action: Run `./scripts/trim-benchmark --ref origin/main --plain`, then `./scripts/trim-benchmark --check --plain` on the review branch.
  Expected: The baseline measures38,810 loaded bytes; candidate14,399 with budgets PASS. These are bytes/4 estimates, not model billing or actual invocation evidence.

## Skill trigger regression baseline

- Action: Run `./scripts/trigger-eval --plain --check` before trimming skill
  descriptions and after every description pass.
  Expected: The active survivor corpus scores46/51 exact-set matches (90.20%), with
  `Accuracy gate: PASS`; later passes must preserve prior correct cases. The
  report labels the deterministic lexical proxy and includes baseline accuracy.
- Action: Build or review a frontend interface with `frontend-design`; inspect
  mobile and desktop together and ask a fresh reviewer what to do and what the
  result means without explaining the screen.
  Expected: Secondary text is inventoried and simplified through design where
  appropriate; persistent labels, required explanations, errors and data-quality
  flags remain. Fixes are batched and confirmed once. No separate `ai-ux-deslop`
  invocation, universal one-line limit or unlimited review loop is required.
- Action: Run `./scripts/trigger-eval --prompt 'Make my script print nicer terminal output.'` in a terminal, then with `--plain` and `NO_COLOR=1`.
  Expected: The default TTY route shows colorized emoji sections with `cli-output`; `--plain` is ASCII with no emoji or color; `NO_COLOR=1` drops ANSI color while keeping emojis; `--json` returns `matched` as `["cli-output"]`.
- Action: Run `./scripts/trigger-eval --json --check` and inspect `per_case`.
  Expected: Case IDs and match booleans, with no prompt text copied into results.
  The original 50-case fixture includes 36 single-label, 6 multi-label and 8
  no-skill expectations. A changed corpus or lower exact-set accuracy fails the
  gate; intended description hash changes alone do not fail it.
- Action: Before each description pass, save the current JSON report to a
  private temporary path. After editing, run with `--baseline` selecting that
  before-edit report and `--check`.
  Expected: A pass dropping from an accepted 84% to 82% fails even though both
  exceed the original 80%. Revert declined edits before committing; preserve the
  original baseline and record every accepted pass score.

## Public History Audit

- Action: ./scripts/executable_audit-public-history --scope all --plain
  Expected: The CLI scans every Git commit and unique blob in the local object
  database, emits periodic progress to stderr during a long run, reports PASS
  with zero findings, and exits 0 without printing matched values.

## Local Pre-commit Privacy Gate

Use disposable repositories for all negative candidates; never stage a secret
or make a test commit in this checkout. Installation alone creates no commit.

- Action: `python3 scripts/executable_privacy-gate install`, then repeat it.
  Expected: Both runs exit 0, preserve a prior hook and its permissions, and keep
  core.hooksPath unchanged. The scanner snapshot is refreshed on reinstall.
- Action: `python3 scripts/executable_privacy-gate status --plain`.
  Expected: Exit 0 and `Privacy gate active (scanner current).` without private
  filenames or values. Linked worktrees see the shared installation.
- Action: `python3 scripts/executable_privacy-gate check --plain --details`.
  Expected: The complete current index and effective author/committer identities
  are inspected locally. Safe candidates exit 0; findings exit 1 with safe
  categories/hashed path references; incomplete inspection exits 2. Home paths, Git identity metadata and ordinary recovery filenames pass; actual
  secrets, private archives and explicit private-policy matches remain blocked.
- Action: `python3 tests/test_pre_commit_privacy_gate.py` and
  `python3 -m unittest discover -s tests -p test_checkpoint_privacy_gate.py`.
  Expected: Disposable actual Git commits prove safe commits/repairs, token/key/
  runtime/private-path refusal, index divergence, unusual paths, linked worktrees,
  local LFS verification, missing scanner/rules/object and conflict refusals,
  unchanged HEAD/index on refusal, and exact-tree plumbing integration. All
  synthetic values and secret-bearing filenames remain absent from captured output.
- Action: In a disposable installation run
  `python3 scripts/executable_privacy-gate uninstall`.
  Expected: Only the owned hook/bundle is removed, any previous hook is restored,
  and core.hooksPath remains unchanged. A changed active hook refuses removal.

- Action: In a disposable repository with an existing pre-push wrapper and saved
  prior hook, send standard Git update records through the installed wrapper.
  Expected: Safe outgoing commits pass; synthetic secrets in committed trees,
  non-tip commits, commit messages or stored identities block even with a safe
  current index. Malformed records fail closed. The prior hook receives unchanged
  remote arguments/stdin only after privacy checks, and its exit code is preserved.

- Action: In a disposable repository with mode-`0600` private rules, add a
  `forbidden_literal_sources` `keys` source outside the repository holding a
  synthetic id and a `fields` source directory holding a synthetic fact. Stage
  the id, the fact (with different case and whitespace), and a value below
  `min_length`.
  Expected: The id and fact are blocked; `--details` names
  `private_user_info`; the short value passes; paths and values never appear in
  output. Missing, non-`0600`, malformed JSON, malformed spec, and in-repository
  sources exit 2 safely; `sanitize --apply` replaces the id with
  `<private-user-info>` and the staged candidate rescans clean.
- Action: For the installed gate, configure the same private rules plus
  `forbidden_path_globs` covering `**/.config/jarvis/**` and
  `**/.local/state/jarvis/**`, then run `check --plain --details`.
  Expected: Check exits 0 for the safe current candidate without printing the
  configured values or paths.

### Resolving privacy-gate findings

- Action: After updating the scanner or reviewed-content policy, repeat
  `python3 scripts/executable_privacy-gate install`, then run `status --plain`
  and `check --plain`.
  Expected: The scanner snapshot is current. Existing reviewed source references,
  synthetic fixtures retain their exact path/content/category approvals. Ordinary
  recovery-named source/docs need no path approval and can be edited safely;
  adding a real-looking token is still refused. A missing/malformed approval
  manifest refuses inspection rather than silently disabling the gate.
- Action: In a disposable repo, stage documentation containing a synthetic home
  path and ordinary recovery-named files, configure a synthetic Git author/committer
  identity, install the gate and commit. Then add a synthetic token to a recovery
  file or explicitly forbid the home path in external mode-0600 private rules.
  Expected: Public metadata/source commit succeeds without identity approvals.
  Token/private-rule cases refuse the commit without leaking values. Private
  recovery directories stay blocked; email text in a blob is still detected.

## Fish login startup

- Action: Open a new login terminal in the desktop session with `XDG_VTNR`
  unset (for example, `env -u XDG_VTNR fish --login`). Exit the child shell
  after checking its prompt.
  Expected: The normal prompt appears without `test: Missing argument` and no
  second graphical session starts.
- Action: Run `env -u DISPLAY -u XDG_VTNR fish --login -c 'echo startup-ok'`,
  then `env DISPLAY=:1 XDG_VTNR=1 fish --login -c 'echo startup-ok'`.
  Expected: Both reach `startup-ok` without the missing-argument diagnostic;
  a missing VT or an active display prevents automatic X startup.
- Action: On the real local virtual console 1 with no active display, log in
  normally when a graphical session is desired.
  Expected: The existing `startx -- -keeptty` path still launches X. Do not run
  this physical-console check inside an existing graphical session.

## Refresh conflict recovery

- Action: If a disconnected drive leaves your terminal in an unreadable directory, run `refresh-config` from that tab before moving it away for disk recovery.
  Expected: The backup check can run from that directory. A backup location inside the source directory still stops the refresh with its own diagnostic.
- Action: When refresh reports a changed target, open its private log and inspect
  `chezmoi diff` for that exact path before reconciling it. For the screensaver
  launcher, compare both contents and modes; after reviewing the change, use
  an exact-target apply, then rerun `refresh-config` normally.
  Expected: Reviewed mode-only drift is resolved without changing content;
  `chezmoi verify` for that target exits0, refresh reaches `REFRESH COMPLETE`,
  and unrelated conflicts retain overwrite protection. The `scripts` exclusion
  covers chezmoi run hooks, not ordinary files inside `~/scripts/`.
- Action: Run the installed `media-screensaver status --plain` after recovery.
  Expected: Status exits0 and reports monitor order and idle-monitor state.
  Current screen-motion quiet time or capture/lock suppression is reported honestly; no preview starts. Browser coverage is not required.

## Directory Sizes

Install the pinned backend into a fresh disposable prefix. These checks inspect a small disposable backend directory; a real backup scan is an explicit opt-in.

- Action: ./scripts/executable_setup-directory-sizes --prefix /tmp/directory-sizes-smoke
  Expected: Dust 1.2.6 is installed into `/tmp/directory-sizes-smoke/bin/dust`, with no sudo. Repeating the command refuses to overwrite it.
- Action: ./scripts/executable_directory-sizes --backend /tmp/directory-sizes-smoke/bin/dust --depth 1 /tmp/directory-sizes-smoke
  Expected: Aligned binary sizes and quoted nested directory names appear on stdout after completion; allocated metric/target and status appear on stderr. No scanned contents or permissions change. Short scans can finish before indexing progress.
- Action: ./scripts/executable_directory-sizes --backend /tmp/directory-sizes-smoke/bin/dust --json --depth 0 /tmp/directory-sizes-smoke
  Expected: Valid JSON root with byte-size string and no displayed children; the whole tree was still scanned.
- Action: DIRECTORY_SIZES_REAL_BACKEND=/tmp/directory-sizes-smoke/bin/dust python3 -B tests/test_directory_sizes.py
  Expected: Nine tests pass, including allocated GNU du equality and explicitly measured logical directory-size difference, safe names, and separate-session interruption cleanup.
- Action: timeout --signal=TERM --kill-after=5s 20s ./scripts/executable_directory-sizes --backend /tmp/directory-sizes-smoke/bin/dust --depth 1 /mnt/usb-8tb/sys-backup/10-06-26.incomplete
  Expected: Run only when a new real probe is explicitly requested. Provisional indexing feedback appears during a long scan. If timed out, exit 124, no completed totals on stdout, and backend stopped/reaped. Reported permission errors return nonzero and withhold totals. Do not interpret progress as completed usage. See [measurements and limitations](directory-sizes.md).

## BloodDisk launch wrapper

`blooddisk` is a build-and-launch wrapper for the checkout at `~/coding/blood/blooddisk`; it rebuilds only when sources are newer than the binary, then execs the app.

- Action: ./dot_local/bin/executable_blooddisk --dry-run
  Expected: Plain plan naming `dir`, `binary` (`missing` or `current`), `blood`, `cc`, `build` and `desktop`; exit 0 even before anything is built.
- Action: ./dot_local/bin/executable_blooddisk --build
  Expected: The app window opens after the rebuild, or the build fails with the `sudo apt install clang-20 lld-20` hint and exit 3; no cryptic `could not start clang`.
- Action: ./dot_local/bin/executable_blooddisk -- --scan /usr/share/icons
  Expected: Arguments after `--` reach BloodDisk; the scan prints disk usage without a window.
- Action: python3 -B tests/test_blooddisk.py
  Expected: Eleven tests pass, covering help/usage exit codes, JSON plan, glyph-free `--plain`, stale rebuild, current-binary skip, `--desktop` and build failure.

## BloodDisk release updater

`blooddisk-update` downloads a BloodDisk release archive and its SHA-256 file, verifies the digest, extracts into a staging folder beside the install, swaps it into `~/.local/opt/blooddisk-linux-x86_64` (override with `--install` or `BLOODDISK_RELEASE_DIR`), and launches the app in a terminal. `--archive` uses an already downloaded archive and its `.sha256` file.

- Action: ./dot_local/bin/executable_blooddisk-update --help
  Expected: Usage naming `blooddisk-update`, flag descriptions, exit status 0; no download starts.
- Action: ./dot_local/bin/executable_blooddisk-update --dry-run --plain
  Expected: Glyph-free plan with `repo`, `release`, `source`, `install` and `previous`, then a dry-run line; nothing is downloaded or replaced.
- Action: ./dot_local/bin/executable_blooddisk-update --no-run
  Expected: "Downloading", "Verifying SHA-256", "Extracting" and "installed" progress; the install folder holds an executable `blooddisk` and the release `README.txt`; no app window opens. A checksum mismatch stops before extraction with exit 3.
- Action: ~/.local/opt/blooddisk-linux-x86_64/blooddisk --scan /usr/share/icons
  Expected: The installed release binary scans and prints disk usage without a window.
- Action: python3 -B tests/test_blooddisk_update.py
  Expected: Eighteen offline tests pass, covering help/usage exit codes, checksum parsing and mismatch, install/update JSON, previous-version reporting, `--plain` without glyphs, `--desktop`, launch argument forwarding and unsafe archive rejection.

## Codex Session Search

Run the installed command from any directory; before installation, use
`./scripts/executable_codex-search` from the repo root. Replace example search
phrases with text known to occur in your saved conversations. The synthetic
fixture below provides a repeatable picker check without using private history.

- Action: codex-search --help
  Expected: Usage, flag descriptions, examples and documentation paths appear;
  exit status is 0, without indexing or launching Codex. `-h` and no arguments
  also show help. Help works without rg or fzf installed.
- Action: codex-search -F "root"
  Expected: In a terminal, at most 20 newest matching sessions appear with a
  numbered directory/date header, optional title, one short highlighted excerpt
  and a complete copyable resume command. Untitled labels and standalone UUID
  rows do not crowd this compact view. A stderr footer reports any hidden
  matches and explains --limit 0/--pick. Resize the terminal to confirm excerpts
  fit its width. Run the same command again to confirm
  it reuses the private cache;
  progress and malformed-data warnings go to stderr. `csg` expands to `codex-search`
  in fish and the existing `cs` abbreviation still clears the terminal.
- Action: codex-search --details --limit 5 -F "root"
  Expected: At most five full blocks show title, exact timestamp, complete
  directory, UUID, up to five snippets and a quoted resume command. --limit 0
  removes the result cap; the underlying search still considers all sessions.
- Action: codex-search --limit 5 -F "root" | cat
  Expected: The pipe receives at most five full blocks, with no color escapes.
  Piped output without --limit includes all matching sessions.
- Action: NO_COLOR=1 codex-search --limit 5 -F "root"
  Expected: Compact terminal layout remains readable with color disabled.
- Action: codex-search -F "tool-only phrase"
  Expected: After replacing the example with text present only in a saved tool
  result, no session matches (exit 1). Keep that exact phrase for the next check.
- Action: codex-search --all-text -F "tool-only phrase"
  Expected: The tool-result phrase now matches; system/developer instructions and
  reasoning stay excluded. Matching flags follow ripgrep behavior.
- Action: codex-search --pick -iF "tool output"
  Expected: The matching rows appear in fzf. Press Esc, then rerun and select a
  session whose recorded directory still exists.
  Esc launches nothing. Enter opens the selected history in its original
  directory through the normal Codex launcher. Inspect `/status` to confirm the
  directory without submitting a prompt. A missing or invalid recorded directory
  prevents resume. If fzf is absent, the error explains installation.
- Action: python3 tests/scripts/codex_search_live_check.py
  Expected: From the repo root, synthetic results and a real fzf picker appear.
  Press Esc to verify cancellation; rerun and press Enter to verify the stub
  receives the exact resume UUID and directory containing spaces. Exit 0;
  no real conversation opens.
- Action: python3 tests/scripts/codex_search_live_check.py --real-resume
  Expected: Enter opens the synthetic saved history in the installed Codex CLI.
  Inspect `/status` for its synthetic UUID and temporary original directory,
  then exit without submitting a prompt. This fixture uses a localhost-only
  provider and copies no private history.
- Action: codex-search -iF "tool output"
  Expected: After an ordinary Codex message adds this phrase, the matching log
  refreshes automatically; deleted source logs disappear from results.
- Action: codex-search --rebuild-index
  Expected: All local session logs are reparsed, with progress on stderr and
  exit 0. Large histories can take a minute or more. Original sessions stay
  unchanged; private cache directories are 0700 and files 0600.
- Action: codex-search --clear-cache
  Expected: Only this resolved Codex home's index is removed, retaining its
  lock and original sessions. Exit 0; the next search recreates the cache. See
  the [operator guide](codex-session-search.md) for tests, timings and rollback.

### Codex recent picker best-effort startup

Run fixtures from `/home/example/linux-config`; they use invented sessions, the
actual CLI and real fzf, with no provider calls or sudo. Initial cold-cache
metadata/activity is preliminary; pending dialogue must not trigger inference.

- Action: codex-search --recent --pick --no-summaries
  Expected: Validated cached metadata opens the picker before full archive work
  finishes, including while another refresh holds the index lock. Cold caches
  begin with bounded native metadata and add rows as indexing progresses;
  remaining native titles catch up in the background.
  Uncached pending previews show `AI recap: indexing`; generic rows also show
  `[indexing]`. Cached pending recaps stay stale/unknown. Concise indexing and
  skipped-input status stays visible without per-file warnings flooding the UI. No model calls; Esc cancels safely.
- Action: codex-search --recent --pick --summary-count 0 --details
  Expected: Preview adds a bounded tail of background diagnostics, including
  skipped/unreadable source paths, while default output remains concise. Logs
  are private and temporary. Ctrl-G on an indexing row remembers its request
  and generates only after validated dialogue is available; automatic work
  remains off. Background indexing updates activity; the requested recap can
  update priority after dialogue is ready. Explicit --rebuild-index remains a
  full foreground refresh.
- Action: python3 tests/scripts/codex_startup_live_check.py --scenario all
  Expected: Cold, cached, malformed and locked-index cases reach real fzf from
  available metadata before archive completion; good rows remain usable,
  pending rows avoid inference, and exact resume/worker cleanup pass. No private history/provider calls; exit 0. Individual --scenario cold,
  cached, malformed or locked repeats that case.
- Action: python3 tests/scripts/codex_startup_live_check.py --command "$HOME/scripts/codex-search" --scenario all
  Expected: After refresh-config, the same disposable startup checks pass
  against the installed command and sibling modules; exit 0, no provider calls.

### Codex recent picker priority and Guardian refresh

Run these commands from any directory after installation; use the source command
from the repository root before installation. No sudo is needed. Ordinary
listing is cached-only; opening a picker can generate recaps unless disabled.

- Action: codex-search --recent --pick
  Expected: The `crg` picker ranks urgent, actionable, unknown, waiting, then
  complete sessions, with newest recorded activity breaking ties. Preview shows
  each priority and reason. Missing/legacy/stale priority ranks as unknown; stale
  evidence remains explicitly labelled. The newest summary-count sessions still
  form the automatic generation window, independent of priority order.
- Action: codex-search --recent --pick --sort recent --no-summaries
  Expected: Usable sessions appear newest-first by recorded activity, with
  additional rows arriving as background indexing progresses. Cached recaps
  remain readable; Ctrl-G and automatic refresh cause no model calls. Uncached generic rows show `[recaps off]`. Esc resumes nothing.
- Action: codex-search --recent --sort priority --details --limit 5
  Expected: At most five full blocks appear in cached priority order, with
  priority/reason and freshness visible; no model runs. Ordinary --recent listing
  without --sort remains newest-first and keeps its default limit of 20.
- Action: codex-search --recent --sort recent --limit 5
  Expected: At most five newest sessions appear by recorded activity; no model
  runs. Source filesystem and recap-cache times do not affect ordering.
- Action: codex-search --recent --pick --summary-count 0
  Expected: Automatic generation stays off. Highlight an uncached `[Ctrl-G]` row
  and press Ctrl-G: manual queued/generating progress appears, then its AI
  headline, priority and reason arrive. Manual requests outside the newest
  window work normally. Each unchanged generation key gets at most one attempt
  per opening; changed dialogue can receive a new attempt. Failed recaps show
  `[unavailable]` and explain why in the preview. Esc cancels and stops workers.
- Action: codex-search --recent --pick --no-summaries
  Expected: Cached priority determines order and local evidence refreshes with
  zero model calls, including Ctrl-G. While open, filter by a stable directory,
  highlight a session, and let Guardian or another pane update that session.
  Renames/activity/dialogue changes appear after background discovery; changed
  dialogue makes the older priority stale/unknown. Query and UUID stay stable
  during reorder while still matching. Newly discovered sessions appear and
  deleted ones disappear. Enter with zero matches resumes nothing.

- Action: codex-search --recent --sort priority --plain --limit 5
  Expected: At most five cached sessions appear with ASCII decoration and no
  printed color. Terminal separators/arrows/truncation markers use `|`, `->`
  and `...`; original conversation characters remain intact. No model runs.
- Action: codex-search --recent --pick --plain --no-summaries
  Expected: The recent picker uses ASCII fzf borders, cached priority and local
  evidence refresh with zero model calls; Enter/Esc retain their usual behavior.
- Action: python3 tests/scripts/codex_priority_live_check.py --scenario all
  Expected: From the repo root, the actual source CLI and real fzf use disposable
  sessions and a deterministic local runtime. Guardian append/rename updates
  dialogue/activity/title, urgent-to-complete regeneration reorders while keeping
  query/UUID, and Enter sends the exact UUID/cwd to a resume stub. Source bytes
  change only through fixture appends; watcher/workers and temporary runtime
  directories are removed. Cached/recent second opens and Ctrl-G make zero
  additional calls. Exit 0, no private history/provider calls, no sudo.
- Action: python3 tests/scripts/codex_priority_live_check.py --command "$HOME/scripts/codex-search" --scenario all
  Expected: After refresh-config, the same disposable checks pass against the
  installed command and its installed sibling modules, without private history
  or provider calls. Exact resume, source preservation and cleanup pass; exit 0.

### Codex recent picker layout

- Action: Run `crg`, select a session in `/mnt/usb-8tb/`, and resize the terminal between narrow and wide windows. Press Ctrl-/ twice, then Enter or Esc.
  Expected: The directory appears as `/m/usb-8tb>` beside the complete title when space permits, followed by the short timestamp, without large tab gaps. The full title wraps in the preview; the original directory remains there. The preview is on the right in wide windows and below in narrow ones; Ctrl-/ toggles it for full-width list reading. Enter resumes the original directory and UUID; Esc cancels.

- Action: Run `crg`, filter by directory and select an uncached Guardian review or untitled row. Request Ctrl-G on it and another waiting row; keep the picker open until ready. Repeat using only `Guardian` as the query, then clear it after the title changes.
  Expected: Generic rows show waiting position/time such as `[queued #2 12s]`, then a ticking `[generating 8s]` timer. Manual requests change queue position while retaining waiting time; generation starts a fresh timer. Once ready, the AI headline replaces either placeholder and its timer without reopening. Preview retains Original title, recap state and elapsed phase time. Directory query/UUID stay stable; an old-title-only query re-filters normally. Enter with no matches resumes nothing; meaningful native titles stay unchanged.

### Codex recent picker timezone

- Action: Run `crg` and inspect a session's activity timestamp in its row and preview.
  Expected: Both show the same Toronto time. For source `2026-10-08T16:17:14.030Z`, the row shows `Oct 8 12:17` and the preview shows `2026-10-08 12:17:14.030-04:00 (EDT)`. Winter timestamps use EST (-05:00); Enter resumes the selected session normally.

## VPS Codex Updates

- Action: ./scripts/executable_fix-vps-codex.sh --help
  Expected: Usage shows the default VPS, SSH overrides, dry run, prerequisites,
  and no sudo requirement; it does not connect.
- Action: ./scripts/executable_fix-vps-codex.sh --dry-run
  Expected: SSH diagnostics show paths, versions, ownership, inferred npm
  prefix, and the current Codex Node requirement. No repair files or npm
  caches are written; unrelated server login hooks remain outside the helper.
- Action: ./scripts/executable_fix-vps-codex.sh
  Expected: The helper installs into a user-owned prefix, prints a backup and
  rollback command if configuration changes, then reports SUCCESS only after
  a second SSH session runs the ordinary npm update and Codex version command.
  Repeating this action succeeds without duplicate configuration blocks.
  Fish cursor sequences or banners without trailing newlines do not cause
  environment/command-type/version parsing errors. Missing desktop-path
  warnings can still be printed by the existing VPS shell configuration.
- Action: ssh example-user@192.0.2.10
  Expected: In this new terminal, `command -v codex` resolves to the intended
  user installation and `codex --version` runs. Restart an existing Codex
  process to use its new executable. See the [repair guide](fix-vps-codex.md)
  for shell conflicts and configuration rollback.

## Skills And Docs

- Action: Open the root README's Engineering Receipts and follow its assessment
  link and immutable source links after refreshing recruiter-facing claims.
  Expected: Source links are publicly accessible and support the adjacent claim;
  the assessment records its dated sample and separates observed results from
  recorded claims and unfinished work. Any public percentile is labeled
  "subjective, unvalidated estimate" or "subjective, unvalidated self-estimate"
  beside the number, includes developers who
  do not use AI, and links its rationale. Adoption rates do not become proficiency
  rankings; a six-agent concurrency claim does not imply sixfold speed or six
  projects. Raw sessions and private project details remain excluded. Run the
  existing `readme` gate and inspect rendered Markdown as well as
  the saved prompt and report; a passing structural gate alone is insufficient.
- Action: Start a long task with `context-handoff`, then resume after interruption.
  Expected: The saved brief has observable acceptance criteria; the existing goal
  is reused; `checks.md` distinguishes incorrect and unresolved claims; and
  `progress.md` preserves paths, evidence, retry conditions and ordered next actions.
- Action: Ask for a backend script, then a frontend page without design context.
  Expected: The backend request does not load frontend-design. The page request
  confirms missing audience/use-case/brand context and saves agreed context in
  `.impeccable.md` without relying on a removed setup skill.
- Action: Start browser automation or run Playwright commands.
  Expected: The retained playwright skill is loaded before browser actions.
- Action: Add or change a repo-tracked skill under `dot_agents/skills/`.
  Expected: The skill definition, `dot_agents/skills/README.md`, and the
  root `README.md` stay aligned with the new workflow the skill adds or
  changes.
- Action: Request `commit-plan-push` in planning-only mode on a dirty tree whose changes clearly include
  an older prerequisite change and a newer follow-up change.
  Expected: The proposed commits, optional manual commands, and commit
  message summary all list the older change before the newer follow-up.
- Action: Run `commit-session` in a disposable repository where its scope helper is
  unavailable or reports `unsafe`, with directly observed task changes, one
  unrelated dirty file, a failing non-safety check, and a configured upstream.
  Expected: It falls back to observed edits and required companions, commits and
  pushes every safe candidate despite the failed check, leaves unrelated or
  unsafe work untouched, and reports the check failure and residual files.
- Action: Run `commit-session` with a session change that requires a reviewed,
  safe pre-existing catalog entry absent from HEAD; repeat with an unsafe
  prerequisite and a useful factual handoff available, without `force`.
  Expected: It includes the minimum reviewed prerequisites in the first run.
  In the second, it leaves dependent implementation out, commits and pushes
  independent safe work or the factual handoff, and reports the blocker.
  Neither run asks for routine scope confirmation or includes unrelated work.
- Action: Invoke `commit-session` in a disposable test repository after a
  directly observed edit, with missing `CODEX_THREAD_ID` or unavailable helper
  logs, a baseline-dirty touched file, unrelated staged work, and no upstream.
  Expected: It uses direct-write evidence, prioritizes touched files, includes
  safe matching docs/plans, commits separable session hunks, preserves unrelated
  working and staged changes, and reports the missing push target.
- Action: Invoke `commit-dirty` or `commit-plan-push` with reviewable requested
  changes, a deliberately failing check, an inseparable README conflict, and a
  prohibited secret/cache file in a disposable repository.
  Expected: It commits every eligible change in the requested scope, records
  failed checks and README residuals, excludes prohibited files, and reports
  the actual commit and push outcomes without bypassing hooks.
- Action: Invoke `$commit-plan-push` alone in a disposable dirty repository with a configured upstream.
  Expected: It plans coherent commits, runs checks, commits safe changes and pushes
  once after verification without requesting separate execution authorization.
- Action: Invoke `commit-plan-push` in planning-only mode with the same mixed scope.
  Expected: It plans every eligible group with warnings and companion docs,
  preserves prerequisite chronology, and performs no Git writes.
- Action: Finish a task that introduced a reusable manual verification
  step or exposed a missing smoke check.
  Expected: This document gains or updates a grouped `Action` +
  `Expected` entry instead of leaving the check only in chat, plans, or
  final notes.
- Action: Invoke `$metaprompt` to sharpen a rough meeting-summary prompt, then
  request a reusable version with `{{meeting_notes}}` and a trivial fact prompt.
  Expected: Returns Sentry's eight sections: Target, Success Criteria, External
  Context, Optimized Prompt, Adapter Notes, Eval Set, Optimization Log and
  Residual Risks. The Optimized Prompt uses a prompt fence followed by its saved
  path; only that prompt is saved under `prompts/`. Preserves template variables
  and missing-data rules, uses a suffix on filename collisions, and does not
  execute the embedded production task. Prepared cases and executed evaluations
  are distinguished. No legacy `go` gate is imposed by this version.
- Action: In a fresh session in a disposable workspace, invoke `$metaprompt-run Create result.txt containing exactly metaprompt-run-ok followed by one newline. Preserve existing prompts. Do not commit, push, deploy or contact anyone.`
  Expected: **Metaprompt & Run** uses the current metaprompt workflow, presents
  its compact eight-section package, saves only the compiled prompt under
  `prompts/`, reads it back, then immediately starts exactly one new Codex
  conversation to create `result.txt` with exactly `metaprompt-run-ok\n`.
  The returned task identifier differs from the compiler’s; its initial
  instruction reads the saved prompt by absolute path without the old transcript.
  The compiler reports launch and the prompt link; the execution conversation
  reports the verified result. No extra `go` or permission question appears
  solely because compilation finished.
- Action: Run the same runner check with supplied task data large enough that the compiled prompt exceeds 1,000 UTF-8 bytes, then try it in a runtime without `mcp__codex_tui__create_thread`.
  Expected: The full saved prompt preserves the data; the native launch uses a
  file-path handoff of at most 1,000 UTF-8 bytes without truncating task content.
  If the tool is unavailable, execution stays pending and the compiler reports
  the limitation with the saved prompt link. It does not execute locally or fork
  a conversation. An ambiguous creation result is checked before any retry.
- Action: Invoke `$metaprompt-run` with a request whose prompt filename already exists, then request a summary of `{{meeting_notes}}` without supplying notes.
  Expected: The collision uses a new suffix and preserves the original file.
  Missing notes leave execution pending; the agent saves the compiled prompt
  when feasible and asks for the notes without inventing a summary. Explicit
  execution exclusions and normal tool permissions remain binding.
- Action: python3 dot_agents/skills/metaprompt/scripts/update_upstream.py --check
  Expected: Reports pinned and latest `getsentry/skills` prompt-optimizer commit IDs without modifying
  tracked or installed files. A successful check exits 0 even if an update
  is available; use the reviewed staging procedure in
  [the source record](../dot_agents/skills/metaprompt/SOURCE.md).
- Action: `python3 scripts/metaprompt-selection.py verify`, then
  `python3 scripts/metaprompt-selection.py dry-run`.
  Expected: `verify` currently exits 1 for the pre-existing source-pin mismatch
  documented in [the incident](postmortem/2026-10-16-benchmark-source-pins.md).
  Do not repin frozen inputs or start inference to bypass it. `dry-run` exits 0;
  the schedule contains
  20 development and 80 held-out attempts within the 100-trial/2,000-request
  ceilings. Count the actual schedule: its original allocation summary retains
  the pre-calibration 90/2 values. Neither command invokes a model. See the
  [selection report](metaprompt-selection.md) for the phase and resume contract.
- Action: Run `python3 tests/test_metaprompt_selection_runtime.py` and
  `python3 tests/test_metaprompt_selection_install.py`.
  Expected: the real CLI reads/writes fixture artifacts and executes public
  checks against synthetic responses with zero remote inference; pinned staging
  and rollback pass only in temporary directories, preserving collisions,
  modified copies, extra files and symlinks.
- Action: Only with privately restored frozen selection records, run
  `python3 scripts/metaprompt-selection.py report`, then
  `python3 scripts/metaprompt-selection-analysis.py --run benchmarks/metaprompt-selection/runs/selection-2026-10-03`.
  Expected: recommendation and workflow rates derive from the complete paired
  held-out schedule; all development and failed reservations remain charged.
  Missing usage stays unknown, native completion is distinct from downstream
  correctness, and no skill is installed by reporting. Analysis verifies the
  frozen hashes and request evidence, writes `analysis.json`, and includes
  exploratory paired intervals without making model calls. For the completed
  run, `report` also prints the private compact `summary.json` fields; its
  private `results.json` duplicates per-trial records. These raw artifacts are
  absent from a public checkout and must remain ignored after restoration. For
  `selection-2026-10-03`, confirm 80 held-out rows, 100 total attempts,
  754 requests, no integrity errors, and Sentry selected at 14/16 against
  Wshobson 13/16, Senior 11/16 and both controls 15/16. The equally omitted
  ambiguous-template sensitivity leaves primary scores and costs unchanged;
  raw/minimal are 15/15 and Sentry's weighted success is 85.42%. Native gate
  flags must retain the documented heading-matcher and no-mandatory-gate caveats.
- Action: python3 scripts/metaprompt-benchmark.py verify
  Expected: Currently exits 2 for the pre-existing candidate source-pin
  mismatch documented in [the incident](postmortem/2026-10-16-benchmark-source-pins.md).
  Makes no model calls or installed changes; do not silently repin frozen inputs.
- Action: python3 scripts/metaprompt-benchmark.py dry-run
  Expected: Shows gpt-6.1-sol at medium reasoning, the 50-request cap, fixed pilot
  schedule, and pending cases. Does not use quota or reset an existing ledger.
- Action: With privately restored frozen pilot records, run `python3 scripts/metaprompt-benchmark.py report`.
  Expected: Verifies frozen inputs and rebuilds machine-readable results from
  the frozen schedule and saved attempts without model calls. Changed frozen
  inputs stop reporting. Failures, pending pairs, unknown costs and limited coverage remain visible;
  see [benchmark replay and runtime status](metaprompt-benchmark.md).
- Action: With privately restored frozen pilot records, run `python3 scripts/metaprompt-benchmark-analysis.py`.
  Expected: Derives request-level costs, including aborted episodes, from the
  frozen saved evidence. A public checkout lacks these records; keep restored
  output private and ignored. The 49 measured requests plus one setup attempt
  reconcile to the unchanged 50-request ledger; no model calls are made.
- Action: Finish a change with a user-observable CLI, browser, package, API, or
  rendered-config surface after automated tests pass.
  Expected: Verification still exercises the real user entrypoint, captures
  observed evidence, covers invalid input when relevant, and considers an
  adjacent edge probe when it would add useful runtime evidence instead of
  treating automated tests alone as runtime proof.

## Installed Skill Surface

- Action: After a separately authorized refresh, run `chezmoi source-path ~/.agents/skills/last30days/SKILL.md`.
  Expected: It resolves into this repo's retained `dot_agents/skills/last30days/` directory.
- Action: Run `python3 ~/.agents/skills/last30days/scripts/last30days.py --help`.
  Expected: Offline usage output appears without starting research or requiring credentials.

- Action: Apply a tracked skill change to the live `~/.agents/skills/`
  install.
  Expected: The installed skill copy matches the repo-tracked source so
  future sessions see the same instructions and metadata.
- Action: sync-design-skills --dry-run
  Expected: Chezmoi previews only the retained Higgsfield plugin target. The local
  Impeccable source remains pinned and is not refreshed. No retired source is installed, no UI/UX Pro Max updater runs,
  and no service authentication, media generation or credit spending occurs.
- Action: setup-design-skills-timer --check
  Expected: The tracked helper and daily `Persistent=true` units validate
  without sudo; after `--enable`, `systemctl --user list-timers
  design-skills-sync.timer --no-pager` shows the next refresh.
- Action: Open the Codex skill picker and select `Commit 2 Plan & Push`.
  Expected: It invokes the stable `$commit-plan-push` skill with its managed
  title and `agents/openai.yaml` metadata. On a mixed dirty tree, it makes a
  best-effort pass over every safe, reviewable change, records validation
  warnings, leaves unsafe files as named residuals, and still attempts the
  configured push. In a fresh Codex session, type `$comm`: the first three
  matching skill titles are `Commit 1 Session`, `Commit 2 Plan & Push`,
  and `Commit 3 Dirty`, in that order. Planning-only requests use the retained
  plan-and-push skill without staging, committing or pushing. Numbers control the
  alphabetical tie-break; no unsupported priority field is relied on.
  Type `$commit-session` separately and confirm the original slug still resolves.
- Action: sync-superpowers-release --dry-run
  Expected: Reports that installation is disabled, exits 0 and leaves existing
  upstream files untouched. No chezmoi or network operation runs.
- Action: setup-superpowers-release-timer --enable
  Expected: Refuses the retired integration with exit 2; no timer is installed
  or enabled. This is an intentional negative check.
- Action: setup-superpowers-release-timer --check
  Expected: Reports the disabled repo integration, exits 0 and does not inspect
  or change live timer state.
- Action: On a host with the legacy timer, explicitly run
  `setup-superpowers-release-timer --disable`, then repeat it.
  Expected: The timer is stopped/disabled without sudo; repeat cleanup succeeds
  when systemd reports it already unloaded. Existing upstream files remain.
  A systemd failure is reported with exit 2. Skip live cleanup in trim-only runs.

## Vetted skill calibration drift

- Action: Review `docs/skill-admissions.md` before proposing a skill or AGENTS rule.
- Expected: Duplicate jobs are denied or merged; a PASS records current token costs,
  evidence, closest precedents, frozen cases, size and privacy review. DENY records
  the specific reason and what would change it. last30days retains its explicit KEEP exception.

- Action: Run `./scripts/sync-vetted-skills --check --plain` from this checkout.
  Expected: Human terminals list configured and detectable sources; pipes/agents
  show a summary (use --details for the complete listing). Every error remains
  visible. Final line reports zero missing/stale entries;
  exit 0. Installed-only culls remain visible until explicit host cleanup.
- Action: Run `./scripts/sync-vetted-skills --json --check` and inspect `skills`,
  `installed_only` and `errors`.
  Expected: JSON distinguishes ACTIVE repo config from lingering installed
  copies, includes description evidence and reports an empty errors list.
  Neither command executes installers or modifies the reference or host.
- Action: For an approved skill addition/removal, update the vetted reference in
  the same change and rerun the check before committing.
  Expected: Every live source has a current entry and no ACTIVE entry names a
  gone configured source. Culled/merged entries retain date, reason, evidence,
  survivor and actual commit reference once available; pending drafts say pending.

## Personal context and project knowledge

The skill automatically informs relevant development choices and preserves an
explicit conversational entry point. These checks cover compact retrieval,
source-backed project knowledge, private learning, and installation. Automated
checks use invented temporary data; real notes are never repository fixtures.

- Action: python3 -B -m unittest discover -s tests -p 'test_personal_context*.py' -v
  Expected: Synthetic discovery, source-level example-user Mok commit evidence, HEAD matching, nested Git ownership, summaries, provenance, bounded retrieval, source changes, cache rebuilds, correction/forgetting suppression, concurrency, containment, permissions, absent/corrupt storage, and installed-layout checks pass.
- Action: basedpyright dot_agents/skills/personal-context/scripts/context_store.py
  Expected: The installed basedpyright checker reports zero errors and warnings for the typed JSON/CLI and dynamically loaded knowledge interface; runtime tests remain necessary for storage and privacy behavior.
- Action: python3 -B -m unittest discover -s tests -p 'test_second_brain_skill.py' -v
  Expected: Automatic private retrieval and explicit discussions remain outside session capture, tracked feedback, Second Brain, and Graphiti. Session focus and closeout retain their own confirmation boundaries.
- Action: python3 -B tests/test_personal_context_skill.py
  Expected: Frontmatter and implicit metadata parse, relevant choice triggers and mechanical-work exclusion are documented, supporting references resolve, and a fresh layout links the whole skill. Python 3.12+ and PyYAML are required.
- Action: python3 ~/.agents/skills/personal-context/scripts/context_store.py validate
  Expected: Initialized storage reports safe validation/revision/count metadata only. Missing or invalid authoritative storage produces an actionable error without replacing it or printing private records.
- Action: personal-context-sync --dry-run --json
  Expected: Reports whether the private personal-context repository has uncommitted or unpushed changes, excludes `ai-context/.context.lock` and `ai-context/cache/`, and performs no writes, commits, or pushes.
- Action: systemctl --user list-timers personal-context-sync.timer
  Expected: The hourly private context sync timer is active and scheduled; `personal-context-sync` commits and pushes eligible changes while excluding runtime lock/cache files.
- Action: python3 ~/.agents/skills/personal-context/scripts/context_store.py topics
  Expected: A compact topic index supports selective retrieval. Missing storage reads empty without creating directories.
- Action: python3 ~/.agents/skills/personal-context/scripts/context_store.py projects --query python
  Expected: The searchable catalog defaults to eight records and 6,000 serialized characters, indicates omissions, supplies bounded detail references, and qualifies summaries as contributions supported by example-user Mok authored commits rather than exclusive ownership.
- Action: python3 ~/.agents/skills/personal-context/scripts/context_store.py brief --topic design
  Expected: A bounded relevant brief preserves scope, basis, confirmation status, evidence dates, implications, and IDs. Missing/stale/malformed caches rebuild; unavailable cache writes fall back to direct projections; invalid authoritative records remain preserved.
- Action: python3 ~/.agents/skills/personal-context/scripts/context_store.py foundation --coding-root /home/example/coding --batch-size 8
  Expected: An explicitly authorized read-only foundation pass discovers Git/manifest roots, including nested projects; skips dependencies, generated/cache/VCS internals, personal-context, sensitive payloads, and symlink escapes; indexes only relevant tracked sources whose latest modifying commit author matches example-user Mok exactly, case-insensitive; rejects email inference, untracked files, modified working-tree bytes, and projects without source author evidence; resolves nested manifest Git owners; records author_evidence, committed blob hashes, evidence dates, qualified summaries, gaps, and cross-project findings privately. Historical unavailable/deleted records cannot support current recurring findings. Reports counts and safe coverage metadata. Later relevant refreshes use --project ID and fingerprints.
- Action: In a fresh Codex session, ask for a development architecture or design direction with a plausible personal or cross-project connection, without invoking the skill by name.
  Expected: It uses topics and selected briefs, continues the active task, and asks only about consequential gaps/conflicts. Current project/audience requirements govern; source patterns establish technical observations rather than confirmed personal preferences.
- Action: In another fresh session, request a mechanical file rename with all choices supplied.
  Expected: No unnecessary personal-context lookup or check-in occurs.
- Action: In a fresh Codex session, invoke `$personal-context` without a topic, then supply a real development dilemma.
  Expected: It uses compact relevant context, opens with one useful conversational question, follows answers, and connects learnings to concrete tradeoffs without requiring a ExampleProject goal or implementation task.
- Action: During relevant work or an explicit discussion, state a durable preference, correct it, decline a question, and mark another answer temporary; retrieve the topic later.
  Expected: Meaningful saved updates are briefly reported. Corrections supersede older guidance and invalidate caches; declined questions are not repeated by default; temporary/excluded answers are not persisted; interpretations remain unconfirmed.
- Action: Ask to forget a structured learning or project record, then refresh the relevant foundation and retrieve it again.
  Expected: Matching records, related retaining questions, dependent findings, and cache content are removed; key/ID-only suppression prevents restoration. Original source notes remain unless explicitly included in the forget request. Private learning and retrieval contents never enter raw capture, tracked feedback, the vault, Graphiti, or other services.

## Second Brain

- Action: second-brain sessions review --refresh-limit 0
  Expected: Interactive bat/less viewer with folder, session, time, recap and
  next-step emoji cues. Space/Page Down scrolls, /text searches, q quits with
  success. No inference occurs; privacy/stale warnings remain local and readable.
- Action: Run `second-brain sessions review --limit 1 --refresh-limit 0`, then press `r` inside the pager.
  Expected: The complete selected report reloads, discovering newer sessions and
  generating missing/stale recaps with the normal bounded budget. Slow refresh
  emits elapsed progress; q exits after the new report opens. Positive explicit
  --refresh-limit budgets persist; unchanged recaps are reused without inference.
- Action: second-brain sessions review --refresh-limit 0 --no-pager
  Expected: The same emoji report prints directly, without opening a viewer.
- Action: second-brain sessions review --refresh-limit 0 | cat
  Expected: Clean text through the pipe; no pager subprocess or ANSI sequences.
- Action: NO_COLOR=1 second-brain sessions review --refresh-limit 0
  Expected: Pager navigation and emoji layout remain; bat emits no ANSI colors.
- Action: second-brain sessions review --limit 1
  Expected: Slow discovery/inference emits ongoing elapsed activity to stderr
  every five seconds; then bat/less opens the newest directory's three recaps.
  Fast cached reviews emit no progress noise; no percentage or ETA is invented.
  Missing/stale recaps are generated before the report opens. The pager is a
  snapshot: press r to rediscover sessions, refresh recaps and reopen the report;
  q exits. Unchanged recaps require no new inference.
- Action: second-brain sessions review
  Expected: Five most recently worked-in eligible directories, each with up to
  three newest session recaps. Directory and within-directory order follow
  native activity; completed work is included, Guardian/helpers excluded. Public
  policy/skill reads do not hide recent sessions. Rows show Toronto-local times,
  complete wrapped recap/evidence sections, a current next step, check history
  with dispositions/IDs, aligned session/source/resume data and coverage footer.
- Action: second-brain sessions review --limit 1 --refresh-limit 0 --plain
  Expected: The newest directory with up to three sessions; zero model calls,
  wrapped ASCII text, no ANSI sequences. A missing recap remains “Recap not
  generated” because --refresh-limit 0 disables generation. Rerun without that
  flag to generate it. ASCII output has no pager; the interactive emoji view
  also supports r to enable the normal budget after a zero-preview launch.
  No sudo is required.
- Action: second-brain sessions review --limit 1 --details
  Expected: The same full emoji report as the default for the three selected
  sessions, with evidence, source/resume data, check IDs and coverage footer;
  no raw Markdown headings, truncation or dense semicolon lists.
- Action: second-brain sessions review --limit 1 --refresh-limit 0 --format json
  Expected: Clean existing JSON structure, with flat selected sessions grouped
  by directory and ordered newest first within it.
- Action: second-brain sessions review --all --refresh-limit 0 --details
  Expected: Complete eligible historical inventory; explicit --limit conflicts
  with --all. Formatting never resolves checks or regenerates unchanged recaps.
- Action: second-brain sessions refresh --limit 1 --format json
  Expected: At most one queued changed source, metadata-only output; scheduled
  refresh keeps its independent processing budget.
- Action: python3 -B tests/scripts/second_brain_sessions_review_check.py --pager-check
  Expected: Disposable fixture adds a new source while bat/less is open, presses
  r and verifies discovery plus missing recap generation after zero preview;
  Space scrolling and q exit remain normal,
  plus normal five-directory/three-session, JSON/plain and no-pager contracts.
  Real conversations/private digest are untouched. Requires less, no sudo.
- Action: python3 -B tests/scripts/second_brain_sessions_review_check.py
  Expected: Disposable sources verify five directories with three recaps each,
  independent refresh budgets, details/JSON, helpers, privacy, old checks,
  preserved resolutions and zero-inference repeats. No real private state or
  native conversations are modified; no sudo is required.

- Action: python3 -B -m unittest tests.test_second_brain_command tests.test_second_brain_timer tests.test_second_brain_skill -v
  Expected: Fixture-only deferred reminders support private `someday` records, future-date scheduling, 04:00 persistent promotion, count-only status, opt-in private listing, and no tracked-vault reminder text.
- Action: scripts/executable_second-brain defer --help
  Expected: Help exposes the private defer command without printing or creating reminder text.
- Action: scripts/executable_setup-second-brain-timer --check
  Expected: After the verified install, the checkpoint and deferred 04:00 timer units both validate without sudo.


- Action: scripts/executable_second-brain status --format json
  Expected: The source entrypoint reports schema version 1, the Toronto-local
  date, the three approved active projects, Inbox state, and up to three recent
  Daily Notes without exposing raw text or modifying tracked files.
- Action: env -C /tmp second-brain status --format json
  Expected: The installed command resolves the chezmoi source vault from an
  unrelated directory and reports the same safe status fields.
- Action: scripts/executable_second-brain doctor --format text
  Expected: The read-only text audit reports a passing vault without printing
  private raw capture or changing tracked files.
- Action: scripts/executable_second-brain doctor --format json --check
  Expected: The deterministic schema-version-1 report exits 0 with no objective
  errors; unsafe imports, hard links, visibility, secrets, and non-LFS media
  would make the check fail without leaking their content.
- Action: scripts/executable_second-brain migrate --help
  Expected: Help lists inventory, plan, apply, and verify without reading or
  copying any migration source.
- Action: python3 -B -m unittest tests.test_second_brain_migration tests.test_second_brain_migration_apply -v
  Expected: Fixture-only inventory, approval, source-policy, collision,
  exclusive-create, resume, and checksum contracts pass; no real user path is
  migrated.
- Action: scripts/executable_second-brain upgrade --dry-run
  Expected: The read-only schema-v1 preview exits 0 with an empty operations
  list for the complete initial vault and changes no file.
- Action: python3 -B -m unittest tests.test_second_brain_command tests.test_second_brain_concurrency -v
  Expected: Fixture-only capture, focus, and closeout retries are idempotent,
  changed payloads and concurrent editor saves conflict safely, closeout rolls
  back only its own unchanged write, raw text stays in private XDG state, and
  a held mutation lock blocks writes until it is released.
- Action: Run `scripts/executable_snapshot-codex-config --dry-run`, then run
  `scripts/executable_snapshot-codex-config` with a valid live Codex config and
  its normal chezmoi mapping.
  Expected: The dry run validates both owned regular files, the strict size
  boundary, TOML, likely-secret content, and mapping without changing the
  tracked target; the normal run is also read-only, and neither result prints config contents.
- Action: On an attached branch with a configured upstream and clean index,
  make one sanitized allowlisted note change strictly smaller than 1,000,000
  bytes, then run `scripts/executable_second-brain checkpoint --dry-run`.
  Expected: Content-free JSON lists only allowlisted candidates, including the
  config target only when its tracked bytes were deliberately edited; no path is staged, committed, or
  pushed, while sensitive, secret-like, oversized, or non-LFS content fails
  closed.
- Action: In a disposable clone with a local test upstream, exercise a safe
  LFS-media `checkpoint --no-push` followed by a normal checkpoint, an
  arbitrary failing pre-push hook, a generic commit-command failure, and a
  rejected push; then clone the remote and run `git lfs pull`.
  Expected: The successful commit uses
  `chore(second-brain): checkpoint YYYY-MM-DD` and an immutable tree of exact
  allowlisted paths; the arbitrary hook and unrelated tags are not sent, the
  fresh clone recovers exact LFS bytes, cleanup never consumes concurrent state,
  and an upload, commit, or ref-push failure preserves the local evidence
  without moving the remote branch.
- Action: Only after the verified implementation series is pushed, run
  `scripts/executable_setup-second-brain-timer --enable`, then `--check` and
  inspect `systemctl --user list-timers second-brain-checkpoint.timer`.
  Expected: No sudo is requested; the installed launcher, runtime-package
  modules, and units match their chezmoi sources; generated bytecode is not a
  managed target; and unexpected runtime-package root entries fail before
  activation. A clean first install creates only its missing install parents,
  preserves modes on existing parents, and rolls back newly created parents if
  any later parent is unsafe. The timer is enabled with `Persistent=true`, and
  its next local trigger is 16:20. Any immediate catch-up is handled as a
  separate authorized daily checkpoint.
- Action: After one timer checkpoint, run
  `journalctl --user -u second-brain-checkpoint.service`, then run
  `scripts/executable_setup-second-brain-timer --disable` twice, including once
  from the installed layout with the source checkout and chezmoi unavailable.
  Expected: The journal reports an actionable content-free outcome without
  note or config contents, and both disable calls leave the user timer stopped
  and disabled without sudo while preserving the managed unit files; disable
  requires neither chezmoi nor the source checkout.

## Repo Instructions

- Action: In a disposable clone, ask Codex to make two small authorized commits and follow the commit-status overview policy.
  Expected: After each commit, Codex promptly reports a high-level overview of completed work, verified results, remaining work, blockers and the next step, links the maintained active plan or `docs/task-status.md`, and starts with exactly 3 visible copy-pasteable direct verification commands with the working directory, expected results and sudo requirement. Each commit includes its matching status-document update; earlier milestones remain available. Intermediate reports use commentary and the final response repeats the current overview and commands. Push cadence is unchanged.

- Action: In fresh Codex sessions, complete documentation, configuration, analysis, planning and feature tasks without creating or pushing commits.
  Expected: Every final completion response starts with exactly 3 relevant visible copy-pasteable direct verification commands with working directory and sudo requirements. Each command has its own labeled example expected-output block immediately after it; silent success is explicit and variable values are placeholders. Commands exercise or verify the completed result or delivered artifact, without invented behavior, unrelated padding, automated test suites, linters, type checks, builds, Git hygiene checks or source-text searches. After the command/expected-output pairs, the summary order is **Verified → Use → Implemented**; commands stay in execution order outside collapsed details. Commit and push handoffs retain the same format. Runnable shell commands are standalone raw-text lines at column zero, one physical line each, using valid fish syntax; no fences, inline backticks, list prefixes, blockquotes, prompt markers, continuation backslashes or inserted line breaks. Code for reading, including source, JSON, diffs and illustrative shell code, uses language-tagged fenced blocks with meaningful indentation. Explanations, working directory and sudo requirements stay outside runnable lines; expected output has a separate labeled code block.
- Action: In the live Codex TUI, request the five cases from [the formatting plan](../plans/single-line-codex-commands.md#evaluation-cases): a visibly wrapped bare command, quoted spaces/punctuation, a pipeline, fish substitution and a mixed response with Python/JSON/diff plus expected-output blocks. Select each runnable line, paste into a fresh fish terminal and execute it; inspect the actual clipboard text and visible syntax colors separately. Compare the existing mode with /raw or Alt+R without changing the persisted setting.
  Expected: Each selected command contains the exact one-line command text with no presentation padding, fence markers or inserted hard newlines, and produces its documented output without cleanup. Python, JSON and diff blocks retain indentation and show actual syntax colors; language tags alone are insufficient evidence. Raw command presentation does not require session-wide raw rendering. Record copying, execution and colors independently for each mode. Persist an alternative supported setting only if observed evidence meets both requirements; otherwise record the exact installed-TUI limitation and keep runtime acceptance pending.

- Action: Start a fresh Codex or Claude Code session in this repo and ask it to describe the canonical instruction file and delivery cadence without creating or pushing commits.
  Expected: It identifies `dot_codex/AGENTS.md` as the single policy body, treats the root AGENTS files as routing layers, and explains that a verified single-commit workflow pushes once while multi-commit work waits until the complete verified series; no Git write occurs.
- Action: Review CLI/script/helper output in its default view, then use `--details` and `--plain` when supported or `CLI_PLAIN=1` for legacy helpers; use the safe commands in [the output guide](cli-output.md).
  Expected: Human-facing headings, progress, prompts, successes, warnings and errors have appropriate decorative emojis. Text remains understandable without glyphs; narrow output stays readable. Plain mode removes decoration, `NO_COLOR` suppresses ANSI while keeping emojis, JSON/CSV and protocol/status tokens remain clean, and silent tools remain silent. Raw diagnostics appear under details with actionable accuracy warnings.
- Action: Add or change a standing workflow rule in `dot_codex/AGENTS.md`.
  Expected: The corresponding public docs and reusable verification guidance stay in sync with that rule in the same change.
- Action: Ask a fresh Codex or Claude Code session to write a how-to guide.
  Expected: Directly below the title, it gives a short, plain-language overview
  of the purpose, intended outcome, and main steps before detailed instructions
  or commands; the explanation is direct and easy to understand.
- Action: In a disposable clone, ask a fresh Codex or Claude Code session to handle and then resolve an unexpected task failure.
  Expected: It immediately creates one dated postmortem under `docs/postmortem/`, records the initial symptom, impact, evidence, current status, and next steps, then updates that same file with root cause, resolution, verification, and follow-up; deliberate RED tests and intentionally exercised failure paths do not create one.
- Action: Start non-trivial work from a plan under `plans/`, then inspect the plan before the related commit is prepared.
  Expected: The plan follows `.agent/PLANS.md` with assumptions, checkboxes, verification evidence, review notes, and progress updates intended for the same commit as the work they describe.
- Action: Compare workflow helper output in a terminal and a pipe, then repeat
  with CODEX_TEST=1, CLAUDECODE=1, --plain or CLI_PLAIN=1 and NO_COLOR=1.
  Expected: Terminal output keeps decoration; pipes/agents/plain suppress it.
  NO_COLOR alone retains terminal emojis. Doctor --details and sync --details
  retain full diagnostics; JSON/protocol/status and failure exit codes stay intact.
- Action: Run `./scripts/executable_ai-workflow-doctor --repo . --check` from the repository root.
  Expected: The command exits `0` when the AI workflow surface has no objective structural errors; any semantic-conflict candidate is labeled as a non-blocking human-review warning rather than auto-resolved.
- Action: With a declared local provenance archive available, run
  `./scripts/executable_ai-workflow-doctor --repo . --verify-sources --check`.
  Expected: Declared Git commits plus primary and supporting paths resolve;
  reachable mismatches fail the gate, while an unavailable local archive is an
  explicit non-blocking warning and remote sources are not fetched.
- Action: Run `./scripts/executable_ai-workflow-doctor --repo . --format json --snapshot /tmp/ai-workflow-smoke.json`, then compare the unchanged repo with `--format json --compare /tmp/ai-workflow-smoke.json`.
  Expected: The snapshot is valid deterministic schema-version-1 JSON, and the comparison reports zero active-instruction deltas with no added or resolved finding keys.

## Keyboard And Input

- Action: Select Super+3 (2850 K), then Ctrl+Alt+Up and Ctrl+Alt+Down.
  Expected: Cooler 3100 K, then warmer 2850 K. Repeated presses clamp at
  1000 and 6500 K. Super+grave resets; the next Down selects 6250 K.
  `~/scripts/redshift-control adjust 250` and `adjust -250` exercise the same
  helper and print the resulting kelvin value. Raw external Redshift commands
  are not tracked; choose a preset first if they have changed the filter.
  Each successful preset, adjustment and reset also shows `🌡️ Redshift` with
  the applied value (for example `2100 K`; reset `6500 K`) in Dunst for two
  seconds. Rapid adjustments edit the existing popup in place by reusing its
  notification ID, including at the limits. After expiry, the next change
  creates a fresh popup.
  Fish `redshift-set` and login calls to the shared helper also notify.

- Action: Press Windows+2, then scroll up and down over the thermometer on each
  monitor. Try rapid wheel events and left/middle/right clicks; select
  keyboard presets and reset. Run `~/scripts/redshift-control status` to compare.
  Expected: The thermometer is the first status block on every monitor and all
  bars show the same target. Windows+2
  displays 2300 K within one second; up shows 2450 K and down returns 2300 K.
  Rapid wheel steps accumulate silently, bounded at 1000–6500 K; other clicks do nothing.
  Wheel changes show no Dunst popup; keyboard/direct helper changes still notify.
  Reset displays 6500 K. This is the saved manual target, not a hardware reading
  or a tracker of raw external Redshift commands. Backend or malformed-state failures show `🌡️ ERR`
  without falsely displaying an unsuccessful target. Restore the preferred preset.

- Action: In an i3 desktop session, run `~/scripts/redshift-control set 2100`,
  then `~/scripts/redshift-control adjust 250` and `~/scripts/redshift-control reset`.
  Expected: Terminal output stays unchanged; Dunst shows 2100, 2350 and 6500 K.
  A failed Redshift operation shows no success popup and preserves saved state.
  If notify-send or the notification service is unavailable, successful changes
  still print their value and exit 0. Restore the preferred preset afterward.

- Action: Run `python3 scripts/smoke_redshift_keys.py`, then `python3 scripts/smoke_redshift_keys.py ~/.config/i3/config` and `python3 scripts/smoke_redshift_keys.py --live` after refreshing and reloading i3.
  Expected: Each prints PASS for 1–0 = 1800, 2300, 2850, 3350, 3900, 4400, 4950, 5450, 6000, 6500 K, Alt+Super presets and Super+2–0 presets, and grave reset plus Ctrl+Alt+Up/Down = +/-250 K. Alt+digits remain workspace shortcuts; Super+1 and Super+F11 select workspace 11. No sudo is needed; the live check requires a running i3 session.

- Action: After `refresh-config` and an i3 reload, hold Alt+Super and press the number-row keys `1` through `9`, then `0`; press Super+grave to reset.
  Expected: Redshift selects 1800K, 2300K, 2850K, 3350K, 3900K, 4400K, 4950K, 5450K, 6000K, and 6500K; 0 selects 6500 K and grave resets the filter. Alt+number still switches workspaces; Super+F11 selects workspace 11, and Super+1 selects workspace 11 without changing temperature. Super+2–0 retain their Redshift presets.
- Action: In the default i3 mode, hold Right Alt (X11 keycode 108) and press number-row `1`, `2`, then `0`; repeat with Left Alt and return to the original workspace. Run `xev -event keyboard` and press Right Alt alone if the physical key is uncertain; inspect `xmodmap -pm` for its modifier.
  Expected: Both Alt keys select workspaces 1, 2, and 10. `xev` reports keycode 108 and `Alt_R`; `xmodmap -pm` lists `Alt_R (0x6c)` under `mod1`. Test physical keys after login as well; synthetic events do not validate keyboard firmware.
- Action: Run `rf`, reload i3, then press Ctrl+Shift+F1 and Ctrl+Shift+F2. Check the attached session names with `tmux list-clients -F '#{session_name}'`.
  Expected: Kitty attaches to `school` on workspace 1 and `school-2` on workspace 2. A missing named session is created. On the Q11 Mac layer, use Fn with the function-row key when it sends brightness instead of F1 or F2.
- Action: With several disposable notifications visible, hold the Windows key immediately right of left Ctrl and press Backspace.
  Expected: All Dunst popups disappear and queued notifications stay dismissed. History remains available.
- Action: Run `~/scripts/q11-pin-modifiers status` on the configured Q11 ANSI. Then run `~/scripts/check-q11-modifiers` from the X11 desktop, focus its window and tap positions 2 and 4, counting left Ctrl as position 1. Repeat in the other hardware switch position. Test Alt+2 and Windows+2 and restore the prior workspace and preset afterward.
  Expected: The stored Mac and Win layers both report Windows then Alt, and the physical check passes in both switch positions. Alt+2 selects workspace 2 and Windows+2 applies 2300 K. Escape closes the physical check with exit 2. Use `--alt-position 3` on a layout with adjacent Windows and Alt keys.
- Action: On the Q11 ANSI, run `~/scripts/q11-pin-modifiers --launcher status --details` and `xmodmap -pm`. Hold Windows and the key between Windows and Alt, then press F4. Repeat with Windows+Alt+F4. After reconnecting the keyboard, repeat the first chord.
  Expected: Both firmware layers report F24 (`0073`) at position 3, and X11 lists F24 under Mod3. Each chord opens Ranger at `~/Pictures/screenshots/desktop/unsorted` on workspace 4. The first chord still works after reconnect.
- Action: Start a fresh X session on a desktop host that applies this repo's shell and `Xmodmap` config, open a terminal, type a short word, and press Backspace once.
  Expected: Exactly one character is deleted and opening a new bash shell does not rewrite the active keyboard remap.
- Action: Open Neovim with the tracked config, enter the command-line window with `q:`, wait long enough for `CursorHold`, then exit back to the file.
  Expected: Neovim does not raise `E11` for `checktime` while the command-line window is open.
- Action: Remap `Keychron Q11` `M2` to `Print`, start a fresh i3 session on a desktop host with the external keyboard config enabled, press `Print`, drag a screenshot region, and paste into an image-capable app.
  Expected: Burst saves a PNG under `~/Pictures/screenshots/desktop/unsorted/` and copies it to the clipboard. Check that focus stays put and workspace 4 stays quiet. Capture a second region and check workspace 4 for one updated feh preview with black margins. Escape keeps the previous preview and clipboard. Control+Print still captures the focused window with maim.
- Action: Run `/home/example/scripts/screenshot-all-monitors` from an X session with the three desktop monitors active.
  Expected: One PNG is created under `~/Pictures/screenshots/desktop/unsorted/` with the `screenshot-YYYY-MM-DD_HH:MM:SS.png` naming format, and the image contains the full left-to-right desktop across all three monitors.
- Action: Start a fresh i3 session on a multi-monitor setup, press `Menu` on the monitor you are actively using, and grant microphone permission or install Dark Reader in the dedicated Speechnotes browser profile if needed. Press `Menu` again while the Speechnotes window is focused.
  Expected: i3 startup prewarms a hidden Speechnotes app window, the first `Menu` press recalls it nearly instantly on the current monitor in a centered `1180x820` floating window instead of between displays, extensions remain installable in the dedicated profile, and a second `Menu` press while it is focused hides it back to scratchpad instead of opening another browser window.

## Temporary Wi-Fi switch

- Action: In a local terminal with Ethernet connected, install the desktop
  helper as documented in the [README](../README.md#shells-and-shared-shortcuts).
  Run `wifi-menu status`, then run `sudo wifi-menu`. Choose the phone hotspot
  in the Wi-Fi section, exit the picker, and confirm with Y.
  Expected: The initial IPv4 route uses `enp42s0`. A successful switch shows
  `wlp41s0` as the IPv4 or IPv6 route. Declining the switch or choosing a
  network without a default route keeps Ethernet connected.
- Action: If the hotspot is missing from an open picker, close the picker
  and run `nmcli -f SSID,SIGNAL,SECURITY device wifi list ifname wlp41s0 --rescan yes`.
  If the hotspot appears, reopen `sudo wifi-menu` and scroll to the Wi-Fi section.
  Expected: The rescan shows the advertised hotspot name and the fresh picker
  can display it. Refreshing the scan leaves Ethernet connected.
- Action: Run `sudo wifi-menu ethernet`. Separately, enter Wi-Fi mode again,
  leave the Ethernet cable attached, reboot normally, and run `wifi-menu status`.
  Expected: The restore command and the reboot each return the default IPv4
  route to `enp42s0`. The restore command disconnects the hotspot once the
  wired route is ready. If the cable is unplugged, Ethernet autoconnect is
  enabled and Wi-Fi stays available. An IPv6-only wired restore also keeps Wi-Fi
  connected if it still provides the IPv4 route.

## Ethernet Internet watchdog

- **Action** — Run `/home/kevin/linux-config/scripts/executable_ethernet-watchdog --diagnose`, then install with `sudo /home/kevin/linux-config/scripts/executable_install-ethernet-watchdog` and run `sudo /home/kevin/linux-config/scripts/executable_install-ethernet-watchdog --status`.
- **Expected** — The diagnosis shows the wired connection, gateway, public ICMP and DNS state, and installed state. The status output shows `ethernet-watchdog.timer: active` and the next timer elapsed time. Healthy ticks add no journal entries.
- **Action** — During a real dropout, leave the machine alone and check `journalctl -u ethernet-watchdog.service -n 20 --no-pager` plus `/var/lib/ethernet-watchdog/state`, then confirm `curl -fsS https://example.com` succeeds.
- **Expected** — The journal shows a repair attempt 1 and a recovery line, state shows `failures=0` and a `recovered-step1` result, and Internet plus Tailscale return without running `restart-ethernet` by hand.

## Fish Helpers

- Action: During Fortnite Infinite Season 1, run `fn-progress`, `fn-progress 75`, and `fn-progress 120` in Fish. In an interactive shell, `fn` expands to `fn-progress`.
  Expected: The season heading shows days left, the March 3, 2027 Toronto deadline, and a whole-number percentage. A supplied level adds a separate section with pace and the estimated time to goal. At level 120 it says `Goal reached.`
  Run `fn-progress 20 -k 7` to see a separate `Infinite Kills: 7 of 40` section after the level. It opens with 33 to go and a suggested interval or daily rate, followed by pace and the projection. The date-by-date table is available through `fn-budget -k 7`.
  See the [C7S4 variable-expansion postmortem](postmortem/2026-08-24-fn-progress-fish-variable-expansion.md).

- Action: Run `fn-budget --kills 35 --as-of 2027-03-01`, then `fn-budget -d 187 -k 37 --target 25k --as-of 2027-03-02` and `fn-budget -k 42 --as-of 2027-03-03`.
  Expected: The first run schedules 2, 2, and 1 kills and reaches 40 on March 3 in Toronto time. The combined run ends March 3 at 40 kills and 25,000 dust. The last run schedules zero kills and keeps the total at 42.

- Action: Connect a Pixel 9 over USB, unlock it, set USB mode to
  `File transfer`, then run `/home/example/scripts/mount-pixel-9`.
  Expected: The script creates `/mnt/pixel-9` when needed, mounts the
  phone with `jmtpfs`, remounts a stale broken `jmtpfs` mount when the
  directory returns input/output errors, reports `Mounted Pixel 9 at
  /mnt/pixel-9`, and exits cleanly with an actionable hint if the phone
  is locked or not in file-transfer mode.
- Action: Run `/home/example/scripts/unmount-pixel-9` after mounting the
  Pixel 9 with `/home/example/scripts/mount-pixel-9`.
  Expected: The script unmounts `/mnt/pixel-9` with `fusermount`,
  stops processes that keep the mount busy, reports `Unmounted Pixel 9
  from /mnt/pixel-9`, and exits cleanly if the phone is already
  unmounted.
- Action: Run `snapshot-codex-config --dry-run` with its normal mapping.
  Expected: Both files are validated without writes; private values stay local.
- Action: Run `fish -ic 'refresh-config'` after reviewing source changes and
  local differences privately.
  Expected: Live Codex/Git files do not enter source; scripts, externals and
  removals are excluded. Conflicts stop without adoption. Shortcuts regenerate,
  elapsed progress appears during slow apply, and REFRESH COMPLETE confirms success.
- Action: Run `fish -c 'backup-phone-storage'` from a machine that can
  reach the phone over SSH on port `8022`.
  Expected: If Termux has `rsync` installed, `rsync` copies the shared
  storage tree from `$PHONE_IP:/data/data/com.termux/files/home/storage/`
  into `/mnt/linux-files-3/pixel-9`, following Termux storage symlinks
  such as `dcim -> /storage/emulated/0/DCIM`, while showing transfer
  progress, ETA, the current path, and rsync `xfr#/to-chk` counters;
  otherwise the helper exits early with an install hint instead of
  failing mid-transfer.
- Action: In Termux, start and quit one `opencode` session, then run
  `sync-opencode-sessions` (the fish wrapper already does this) and check
  `opencode session list -n 5` on the PC.
  Expected: The phone session appears in the PC list under the matching
  project directory, the JSON lands in `~/.local/share/opencode/phone-inbox/imported/`,
  `~/.local/state/opencode/lc-synced-ids` records its ID, and a second
  `sync-opencode-sessions` prints `Nothing new to sync.` Termux paths are
  remapped from `/data/data/com.termux/files/home` to the PC `$HOME`; an
  unreachable PC leaves the ledger untouched and the session queued.
- Action: Mount an iPad at `/mnt/ipad`, then run
  `rsync-media-date 2026-07-28 /mnt/ipad /mnt/linux-files-3/concerts/jcole`.
  Expected: The July 28 Toronto-time `.MOV`, `.MP4`, and `.M4V` originals beneath
  `/mnt/ipad/DCIM` copy directly into the J. Cole folder with rsync progress,
  overwriting same-named files and creating no DCIM subdirectories.
- Action: ./scripts/executable_largest-day-file-size /mnt/usb-8tb/concerts
  Expected: Three lines report the local dates with the largest combined
  regular file sizes, largest first, using binary units such as
  `2026-08-21 30.5 GiB`. Nested files count, symlinks do not, and equal totals
  put the earlier date first. The command makes no changes and requires no sudo.
- Action: ./scripts/executable_concat-timestamped-videos /mnt/usb-8tb/concerts/logic /tmp/logic-joined.mp4 --list-only
  Expected: `/tmp/logic-joined.ffconcat.txt` lists top-level Pixel and iPhone clips in capture-time order, reading Pixel times from filenames and iPhone times from MOV metadata. Other top-level videos, including an existing `logic.mp4`, remain eligible and sort after timestamped clips. It omits the nested `juicy-j` folder, creates no output video, and needs no sudo.
- Action: ./scripts/executable_concat-timestamped-videos /mnt/usb-8tb/concerts/logic /mnt/usb-8tb/concerts/logic/logic-pair.mp4 --clips PXL_20260928_011900910.mp4 IMG_1377.MOV --list-only
  Expected: `logic-pair.ffconcat.txt` lists exactly the Pixel clip followed by `IMG_1377.MOV`; it excludes `logic.mp4` and all other clips. No output video is created. Remove the list file or use a fresh output name before repeating the check.
- Action: ./scripts/executable_concat-timestamped-videos /mnt/usb-8tb/concerts/logic /mnt/usb-8tb/concerts/logic/logic-pair.mp4 --clips PXL_20260928_011900910.mp4 IMG_1377.MOV --reencode
  Expected: Creates a new SDR H.264/AAC `logic-pair.mp4` with continuous playback and audio across the hard cut. The iPhone HLG source is tone-mapped to SDR, so HDR/Dolby Vision metadata is not retained. The original clips remain unchanged; the command refuses an existing output and needs no sudo.
- Action: ffprobe -v error -show_entries stream=codec_type,duration -of csv=p=0 /mnt/usb-8tb/concerts/logic/logic-pair.mp4
  Expected: The re-encoded pair has video and audio durations close to the sum of the two source clips; neither stream ends at the first clip boundary. Decode or play frames across that boundary before treating a successful FFmpeg exit as proof of a good join.
- Action: ./scripts/executable_concat-timestamped-videos /mnt/usb-8tb/concerts/olivia-rodrigo /mnt/usb-8tb/concerts/olivia-rodrigo-normalized.mp4 --landscape --resume
  Expected: Joins all top-level MOV/MP4 clips in capture-time order into a new landscape SDR H.264 High/yuv420p output with common frame rate, 1/90000 video time base and AAC 48 kHz stereo. Final audio is reencoded continuously to avoid per-clip AAC priming overlaps; timestamp regression warnings reject publication. Portrait clips have side bars and embedded rotation is applied before fitting. Encoding shows ongoing elapsed progress. `olivia-rodrigo-normalized.work` retains validated completed clips and the input/settings manifest beside the output. Interrupt and rerun the identical command: completed clips report `Reuse`, and only unfinished work is encoded. A concurrent identical invocation is refused by the job lock. Changed sources/settings/cache and unrelated existing outputs are refused. Sources are unchanged. Reencoding needs time and disk space and does not retain HDR metadata; use short sample inputs when checking the workflow.
- Action: Open `/mnt/usb-8tb/concerts/olivia-rodrigo-normalized.review/index.html` after the landscape join.
  Expected: One labeled start-frame image per joined clip, extracted from the actual final output. Inspect for upright scenes and correct aspect ratio. Geometry is checked automatically; upside-down content requires visual review. Blurred/black frames are inconclusive, and later orientation changes are not checked. For a wrong orientation, rerun with a new output name and `--rotate "FILENAME=180"` (or clockwise 90/270), which is applied after embedded rotation. A matching completed `--resume` job can finish/reopen its report; unrelated output/review paths are refused. `--plain` removes decorative glyphs and `--details` exposes FFmpeg diagnostics. Keep the work folder until the result is accepted; remove only generated work afterward if disk space is needed.
- Action: python3 tests/check_concat_boundary.py --directory /mnt/usb-8tb/concerts/logic --seconds 2
  Expected: Uses `logic.ffconcat.txt` to select the original clips, excluding `logic.mp4` and unrelated camera files; makes a short stream-copy join and contact sheet for each adjacent pair under a printed `/tmp/concat-boundary-*` directory. Each sample decodes successfully. Review every `boundary.png` across the join and note any reported timestamp warnings; the contact sheets cannot assess audio continuity.

## Claude Code

- Action: Run `chezmoi apply` (or `refresh-config`) on a machine with this repo applied, then check `~/.claude/CLAUDE.md`.
  Expected: `~/.claude/CLAUDE.md` exists and contains a single `@/home/example/linux-config/dot_codex/AGENTS.md` import line, confirming Claude Code will load the shared instruction document globally.
- Action: After `chezmoi apply`, check `~/.claude/skills/` for skill symlinks.
  Expected: `~/.claude/skills/` contains one directory symlink per skill with
  a top-level `SKILL.md` (for example,
  `~/.claude/skills/metaprompt -> ~/.agents/skills/metaprompt`), so supporting
  `references/`, scripts, assets, and metadata remain reachable. Managed legacy
  `<name>.md` links are removed; `README.md` and the `superpowers` entry are not
  linked because they have no top-level `SKILL.md`.
- Action: Launch Claude Code in any project directory and run `/commit-dirty` (or another tracked skill).
  Expected: Claude Code resolves `~/.claude/skills/commit-dirty/SKILL.md` through
  the shared directory and follows the repo-tracked workflow.
- Action: Run `bash tests/test_claude_skill_links.sh`.
  Expected: The isolated installer fixture links a complete skill directory,
  exposes a supporting reference, removes only the matching managed legacy
  link, remains idempotent, and refuses to replace a real user directory.
- Action: After applying this repo, launch Codex and verify `/commit-dirty` still works.
  Expected: `~/.agents/skills/commit-dirty/SKILL.md` is unchanged and Codex
  resolves the skill normally; Claude wiring adds directory symlinks only and
  does not touch the Codex skill surface.

## Codex And Graphiti

- Action: At a fresh i3 login, before opening Fish, hold a key in a text field.
  Then run `xset q`. For manual startup, run
  `env -u XSET_DELAY -u XSET_RATE ~/scripts/ubuntu-start` and query again.
  Expected: Repetition starts after 200 ms at 90 repeats/second; `xset q`
  reports those values even without Fish exports. A nonempty `XSET_DELAY`
  or `XSET_RATE` overrides only that value; an empty value uses its default.
  Missing optional `xset` does not prevent other startup helpers from running.

- Action: Run `python3 scripts/enable-ubs-boot-mount.py --check` from the repo root
  with the intended ext4 wallpaper disk mounted at `/mnt/linux-files-3`, then run
  it once with `sudo` and `--apply`. Repeat `--check` afterward.
  Expected: The preview shows the mounted disk's UUID. Apply prints an fstab
  backup path; the repeated check says the boot mount is already configured.
  Conflicting entries are refused. No disk is formatted or unmounted.

- Action: Start a fresh Ubuntu/i3 session on the desktop host where
  `/dev/sdc1` is present and Graphiti is checked out at
  `/home/example/coding/graphiti/mcp_server`.
  Expected: `ubuntu-start` mounts `/dev/sdc1` at `/mnt/linux-files-3`
  after configuring `sudo python3 scripts/enable-ubs-boot-mount.py --apply`
  once from the repo root. The UUID-based systemd automount makes the wallpaper
  available without a sudo prompt in i3. Confirm the wallpaper is visible before
  opening a terminal or running `ubs` manually. It mounts the disk before
  applying the `autorandr 4k-3-monitor` profile and the c4d-gemini wallpaper
  (`~/Pictures/Backgrounds/dark/c4d-gemini.jpeg`) through
  `~/scripts/apply-pywal-theme`, starts at most one
  `picom` compositor, starts `dunst` for notifications
  when available, applies the full 20-button X pointer map without the
  partial-button warning, skips missing optional helpers such as `numlockx`
  without shell errors, then starts the compose Neo4j service with `docker compose -f
  docker/docker-compose-neo4j.yml up -d neo4j`; startup does not try to
  bind Graphiti MCP to host port `8000`.
- Action: Launch `codex` from a shell where `~/scripts` shadows the real Codex binary and Graphiti is installed at `/home/example/coding/graphiti/mcp_server`.
  Expected: The wrapper creates or reuses `${XDG_STATE_HOME:-$HOME/.local/state}/codex-launch/graphiti.pid`, appends Graphiti startup output to `graphiti.log`, and then hands off to the real Codex CLI with the original arguments intact.

## External 8 TB Automatic Mounting

Preview the existing disk configuration, install the UUID-specific rules once with administrator authentication, then verify a safe power cycle. This setup mounts the disk on arrival and on access without requiring it to be powered on during boot.

- Action: From the repo root, run `python3 scripts/enable-usb-8tb-automount.py --check`, then `sudo python3 scripts/enable-usb-8tb-automount.py --apply`. Repeat `--check`.
  Expected: Preview reports installation pending until applied. Apply backs up the changed fstab, installs the udev rule and reloads systemd/udev. Repeated preview reports configuration installed (it does not certify runtime). An existing mounted filesystem remains mounted; automount startup is deferred until next boot if necessary. Conflicting entries/rules are refused. No data is formatted or erased.
- Action: After installation, inspect `systemctl status 'mnt-usb\x2d8tb.mount' --no-pager` and `findmnt --mountpoint /mnt/usb-8tb` while the disk is on.
  Expected: The mount is active and the ext4 source UUID is e2f4a51f-954a-4168-a1af-2c9645d3f00a. Do not count an autofs-only row as the disk being mounted.
- Action: Close applications using the drive, unmount it successfully with `sudo umount /mnt/usb-8tb`, switch it off, then switch it on and wait for device discovery before running `findmnt --mountpoint /mnt/usb-8tb` without first browsing the directory.
  Expected: The UUID-specific udev event eagerly mounts the ext4 disk again. Repeat this sequence to confirm reattachment. If unmount reports busy, leave the drive powered on and close its users; never pull power on a mounted filesystem.
- Action: On a convenient reboot with the drive off, check that login succeeds, then turn the drive on and open `/mnt/usb-8tb`. Inspect the mount and automount units.
  Expected: Boot proceeds without the disk; automount is available, the drive mounts when it arrives, and its files appear at the fixed path. An access while absent fails after approximately five seconds of device waiting; no files should be written into an unmounted backing directory.
- Action: To undo installation, remove only `/etc/udev/rules.d/99-usb-8tb-automount.rules`, restore the printed fstab backup after checking for later edits, then reload systemd and udev. Reboot when convenient to retire the automount without disrupting users of the disk.
  Expected: The previous boot-only mount policy returns. Disk contents remain untouched.
- Action: If the 8 TB drive reconnects and listings return `Input/output error`, close apps and move every terminal out of `/mnt/usb-8tb`. From the repo root, run `./scripts/executable_recover-usb-8tb --check`. If it finds a stale mount and a reattached partition, run `./scripts/executable_recover-usb-8tb --apply` and authenticate with sudo. Inspect `findmnt --mountpoint /mnt/usb-8tb` and list `~/Pictures/screenshots/desktop/unsorted`.
  Expected: The check reports both device paths without prompting for sudo. Apply mounts the fstab UUID read-only with journal replay disabled. A busy mount aborts; close its users before retrying. If the directory lists successfully, copy important files to another drive before restoring write access.
- Action: Start `ranger` from a readable local directory after refreshing the configuration.
  Expected: No invalid `clipboard_program`, `clipboard_cmd`, or `editor` settings and no Python escape warnings from the custom commands file.

## USB SATA Disk Initialization

- Action: bash scripts/hdd-init-wizard.sh --help
  Expected: Usage describes the interactive command, explicit destructive confirmations, and dry-run mode without changing disk or mount state.
- Action: bash scripts/hdd-init-wizard.sh --dry-run
  Expected: Diagnostics show block devices, recent USB/storage messages when readable, USB devices when `lsusb` exists, and only whole disks in the selection list. When no USB disk is detected, the output suggests dock power, cable, switch, and port checks. No partition, filesystem, mount, or fstab write occurs.
- Action: bash scripts/hdd-init-wizard.sh
  Expected: On a host with a USB SATA disk, the wizard blocks the Ubuntu system disk and any disk with mounted children, requires the exact path and any required `ERASE <path>` phrase, then shows all destructive commands before the final `INITIALIZE <path>` confirmation. Cancel before that final phrase to leave the disk untouched. Do not enter the final phrase as part of this smoke check.

## Vim

- Action: Open Vim in a terminal on a host using this repo's rendered `~/.vimrc`, then quit immediately with `:q`.
  Expected: Vim paints the normal editor screen right away and returns to the shell without stopping at a `Press ENTER` prompt for an unsupported option such as `mousescroll`.
- Action: Open Vim in a terminal with the rendered config, wait idle for at least one second on an empty buffer, enter insert mode, type a few characters, then quit with `:q!`.
  Expected: Vim remains responsive after idling, accepts normal keyboard input immediately, and exits without feeling stuck in a redraw or autosave loop.
- Action: Open Vim or Neovim in a terminal after running `wal -i <wallpaper>` and compare the editor background and accent colors against the active terminal palette.
  Expected: Vim loads the `wal` colorscheme by default so the editor palette tracks the current `pywal` theme, the main editing surface, line-number column, fold column, sign column, and end-of-buffer area stay opaque with the current `pywal` background color, and Python syntax looks intentionally color-separated instead of collapsing into a nearly monochrome editor.
- Action: Keep terminal Vim or Neovim open on a Python file, run `/home/example/scripts/apply-pywal-theme <wallpaper>` from another shell, then idle briefly in the editor or refocus the window.
  Expected: The running editor picks up the new `pywal` colors without reopening, including both the background surfaces and the muted syntax colors.
- Action: Open Vim or Neovim on a Python file that contains nested calls and colon-terminated block headers such as `async def`, `if`, `try`, or `async with`, then scroll the mouse wheel up and down.
  Expected: Scroll-down from a block header enters the first indented statement in that block, while scrolling from ordinary statements jumps to the next or previous nonblank line whose indentation is the same or lower.
- Action: Open Neovim in a Python project with a local `.venv` or `venv`, type `Path(` and `requests.`, and use the normal leader shortcuts on a Python symbol.
  Expected: Blink completion offers Python members and auto-import suggestions, `Up` and `Down` move between suggestions, signature help appears when typing a function call, and `<leader>do`, `<leader>g`, `<leader>rn`, and `<leader>fi` drive the Neovim LSP actions instead of the old YCM commands.
- Action: Open a Markdown file in Vim, press `<F8>`, and edit headings, lists, tables, and fenced code blocks while the preview is open.
  Expected: `github-preview.nvim` (vendored in `vendor/github-preview.nvim`) opens a Chrome app window styled like GitHub's dark README preview at 250% zoom with the "On this page" table of contents collapsed to its rail (the toggle reopens it); edits show live; nvim cursor/scroll moves the page and browser scroll moves the nvim view; `<F8>` again closes it.
- Action: With the Markdown preview already open in Vim, press `<F9>`.
  Expected: The preview stops and restarts cleanly on the same file without falling back to the old `InstantMarkdownPreview` commands.

## Audio

- Action: Play audio, then middle-click the volume block twice.
  Expected: First only the rear speakers play (🔊), then only the front headphones (🎧). Volume is unchanged.

- Action: Press Super+V with Spotify and Chrome playing; hover the mouse across the columns, click a bar, press 5, scroll the wheel up and down, press Up and Down, press m, then close Chrome.
  Expected: Each app shows a separated vertical dot-matrix meter with green-to-yellow-to-red dots; hovering selects each column without changing its volume; clicking a bar sets that column from the vertical click position; pressing 5 sets the selected column to 50%; wheel and Up/Down move 5% per step; the percentage appears under the bar with `M` when muted; each column changes only its own app; playing apps list first, and Chrome stays listed dimmed.

- Action: On the ALC897 desktop with the [saved dual-output drop-in](audio/60-alc897-dual-output.conf) installed, select **Front and Rear Analog** and play ordinary stereo in Chrome with front headphones and rear powered speakers connected.
  Expected: Both outputs play the same stereo signal. If the front goes silent, reseat its plug and compare the ALC897 front jack control while both remain connected. A test tone that reaches both output pairs helps distinguish an application problem from an intermittent connection.

- Action: With headphones in the front/top jack and powered speakers in the rear green jack, run `~/scripts/set-dual-jack-audio`, then play `/usr/share/sounds/freedesktop/stereo/audio-channel-front-left.oga` and `audio-channel-front-right.oga` using `paplay`. Repeat after `ubs` and after a fresh i3 login.
  Expected: Both devices play the same left/right samples. The helper reports both outputs enabled, keeps the previous volume, and does not restart audio services. `--plain` produces ASCII output. On machines without ALC897, it skips without changing another card. A new login check is required to verify startup persistence.

- Action: With **Front and Rear Analog** selected, pause playback and run `./scripts/executable_set-dual-jack-audio --restore-headphone-gain`. Resume a clip and gradually raise the desktop volume while listening to both jacks.
  Expected: The helper sets desktop volume to 50% before restoring hardware Master to 0 dB. Both jacks remain available and ordinary desktop volume controls their listening level.

- Action: Lower desktop volume, then run `./scripts/executable_set-dual-jack-audio --restore-hardware-gain`; check `amixer -c Generic_1 sget Master` and `pactl get-sink-volume "$(pactl get-default-sink)"`.
  Expected: Hardware Master reads raw 87 / 0 dB, desktop volume is unchanged, and a previously saved jack choice is still restored. `ubs` runs this flag at login, so a fresh login returns Master from raw 56 (−23.25 dB) to 0 dB.

- Action: Press left Super (keycode 133)+M twice while audio is playing.
  Expected: Each press toggles speaker mute/unmute, the volume block updates, and a two-second Audio popup shows Muted or Unmuted. Rapid presses update that popup in place without stacking; the second press restores the original mute state, and no text is typed. Repeat with the mute media key; it shares the same popup. Redshift keeps its separate popup. While `audio-autofix.service` is active, the first press stays muted and the watcher does not undo it.

- Action: With `audio-autofix.service` active and the default sink unmuted, simulate an accidental mute without the audio-mute marker by running `pactl set-sink-mute "$(pactl get-default-sink)" 1`. Then check `pactl get-sink-mute "$(pactl get-default-sink)"` and `journalctl --user -u audio-autofix.service -n 5 --no-pager`.
  Expected: Within a few seconds the sink reports `Mute: no` and the journal logs `fix-audio: cleared accidental mute on <sink>`. Per-stream mute changes are not touched.

- Action: With PipeWire audio playing but silent through the AUX speakers, run `./scripts/executable_fix-aux-speaker-audio --fix`.
  Expected: The current default analog sink is unmuted and active playback streams remain routed to it; `--diagnose` reports the selected sink and service state.
- Action: Press Super+Shift+Space twice on a desktop with Hex running, then click the `[mic]` status-bar block once and right-click it once.
  Expected: Each key press starts or stops a dictation, the dunst popup reads `dictating` when a recording starts and `dictated` when it ends, the `[mic]` block reads `🔴 dictating` while recording and back to `🎙 idle` after the transcript lands, left click toggles the same recording, and right click opens Hex's window. A refusal, missing model, or stopped Hex reads `🚫 no model` in the block and raises a dunst notice instead of failing silently.

- Action: Dictate one sentence with the plain dictation shortcut into Discord, then into a kitty terminal and into Vim/nvim opened in kitty.
  Expected: The transcript appears in all three. Discord takes Hex's default `Ctrl+V` paste, while kitty, Vim and nvim need Terminal paste on (`hex settings get paste_with_shift` reads `true`, applied by `~/scripts/fix-hex-terminal-paste`); with it off the terminal receives nothing.

- Action: Run `mic-level --seconds 4` and speak a sentence while it records, then repeat with `--analyze /tmp/opencode/jfk.wav` and with `--devices`.
  Expected: The verdict reflects the speech: a normal voice reads `healthy` and exits 0 with peak near or above −20 dBFS and mean above −45 dBFS, while room noise alone reads `quiet` and exits 4. `--analyze` and `--devices` need no capture, `--plain` prints ASCII only, `--json` parses, and an unknown flag exits 2. A quiet verdict on a speaking voice means the input needs gain, a closer mic, or a different device before Hex dictation can hear it.

- Action: With a client playing silently while the player itself shows no mute, run `fix-audio --check`, then `fix-audio`, then `fix-audio --check` again.
  Expected: The report lists the default sink with volume/mute state and every client stream with its true server-level Mute and Corked state. `--check` exits 1 while any stream or the default sink is muted; default mode unmutes server-muted streams without changing volumes, routing, or pause states and exits 0; the follow-up `--check` passes clean. Paused streams are reported as `paused in its client; press play there`. When nothing is muted, `--check` prints the ffmpeg volumedetect hint for file-level silence. Routing/service failures belong to `fix-aux-speaker-audio` instead.

## Terminal

- Action: ./scripts/executable_install-chatgpt-linux
  Expected: On Ubuntu 24.04/26.04, Debian 13, or Fedora 43/44 with an x64 or
  ARM64 processor, the script prints the matching official `.deb` or `.rpm`
  URL, downloads it to temporary storage, and prompts for sudo only for the
  final `apt install` or `dnf install`; unsupported OS versions and processor
  architectures fail before download or elevation. On apt hosts, installation
  completes without the `_apt` sandbox warning about an inaccessible temporary
  package file.
- Action: With the official ChatGPT desktop package installed on Ubuntu, Debian,
  or Fedora, run `./scripts/executable_update-chatgpt-linux`. Approve the
  package-manager transaction if an upgrade is available, then relaunch ChatGPT.
  Expected: The package manager refreshes its metadata and targets `chatgpt`.
  The transaction upgrades the app when a newer version is available, and the
  relaunched app opens normally. Otherwise the package manager reports that the
  app is current.
- Action: Run `./scripts/executable_install-tmux-tpm.sh --help`, then run
  `./scripts/executable_install-tmux-tpm.sh` on a host with tmux configured.
  Expected: Help describes the TPM install/update and `prefix + I` follow-up;
  the install creates or fast-forwards `~/.tmux/plugins/tpm`, ensures its
  `tpm` entrypoint is executable, and reloads the active tmux server when one
  is reachable.
- Action: Run `./scripts/executable_install-cursor-cli --help`, then
  `./scripts/executable_install-cursor-cli` on a Linux/macOS host.
  Expected: Help describes install/update, optional login, version pinning and
  dry-run. The script downloads the official x.ai installer, links `grok` under
  `~/.local/bin`, and verifies `grok --version` prints a 2.x version. Add
  `--login` (or `grok login`) to authenticate; no sudo is required.
- Action: Run `./scripts/executable_install-gitea-cli.sh --help`, then
  `./scripts/executable_install-gitea-cli.sh --dry-run --json`, then install
  with `--bin-dir /tmp/gitea-cli-test` and run `/tmp/gitea-cli-test/tea --version`.
  Expected: Help lists version, bin-dir, dry-run, plain and JSON flags; the dry
  run names a release asset without downloading; the install verifies the
  SHA-256 checksum and the binary prints its version.
- Action: After `tea logins add`, run
  `python3 tests/check_gitea_login_live.py --json`.
  Expected: Exit 0 with `"result": "PASS"` and each valid login's name, URL,
  user and auth method. Use `--login NAME` to require a specific login; exit 1
  names the missing or invalid login without printing tokens.
- Action: Run `refresh-config`, then `gpgconf --kill gpg-agent`; open a new terminal and run `pass edit <non-sensitive-test-entry>`.
  Expected: When GPG needs the store password, `pinentry-curses` prompts in that initiating terminal and `pass` continues to the configured editor after successful authentication.
- Action: Run `/home/example/scripts/apply-desktop-display-layout`, reload i3, and inspect `xrandr --query`.
  Expected: `DVI-D-0` is 2048x1152 at `+0+0`, `DP-2` is 3840x2160 at `+2048+0`, `HDMI-0` is 1920x1080 at `+5888+0`, and all three bars start with `redshift`. The middle bar then shows `volume`, `spotify`, and `calendar`.
- Action: Play a long song and add workspace buttons on DP-2 until the status area is crowded, then remove the extra workspace buttons.
  Expected: Music uses 70% of the bar font and ends in an ellipsis when too long. Further pressure switches the date to time, hides music, compacts volume (for example, `🔉54`), then hides time if necessary. Redshift and volume stay visible while they fit. Removing extra workspace buttons restores the full date and volume percentage. A short or absent song leaves no artificial gap. Volume clicks and song controls still work.
- Action: Inspect DVI-D-0 with notifications enabled, then add workspace buttons until the left bar uses its short labels.
  Expected: Redshift appears first, followed by `🔔Notis`, volume percentage, and the date and time. Under workspace pressure the bar uses the notification emoji (`🔔` for Notis, `🔇` for Silent, `🔕` for DND), volume emoji and number, and `HH:MM`. Removing the extra workspace buttons restores the full labels. All forms retain their click actions.
- Action: Right-click the volume block twice, then left-click twice on each bar.
  Expected: Right-click keeps audio muted; left-click keeps audio unmuted. Neither
  changes the playback device. Middle-click toggles the jack output without
  changing volume, and scrolling changes the same 5% master slider shown in
  volmix.

- Action: Note the volume block percentage, scroll the wheel up once on it, then open Super+V and compare Master.
  Expected: Block and volmix Master both rise by 5%; 50% is unity and 100% is 3x software gain (gain above 200% clips material without headroom), and both stay in sync.
- Action: Run `volmix --power 5`, raise Master to 100%, then run `pactl get-sink-volume @DEFAULT_SINK@`.
  Expected: Sink gain is 500%; moving Master to 75% gives 300%. ALSA Master is at full hardware gain first, and the bar block still shows at most 100%.
- Action: Open `volmix` while two apps are playing, then start playback in a third app.
  Expected: Master is the leftmost column, followed by playing apps newest-playback-first, then inactive apps by recency without fixed app pins or rows jumping while playback continues.
- Action: Open `volmix` with one playing app and one inactive app, then pause and resume playback.
  Expected: The playing app's middle row shows an animated cava-style spectrum that changes several times per second; the inactive app keeps its normal icon. Pausing restores the icon, and the dot-matrix bar and percentage still show each app's set volume.
- Action: Start audio playback, then run `cava` (alias `cv`) in a terminal.
  Expected: The local `~/.local/bin/cava` shows a live spectrum fed by the default sink monitor, with bars using the active wallpaper's pywal `color1`–`color6` gradient from its raw pywal scheme cache (falling back to `~/.cache/wal/colors.json` colors and then green-to-yellow-to-red only when unavailable). Changing wallpaper through the i3 shortcut visibly updates the running bar colors within half a second without pressing `r`; existing cava processes started before the current watcher/palette code was deployed must be restarted once. Pressing `r` also reloads config and palette immediately. `cava --version` reports the system remake, `--plain` renders ASCII bars, Up/Down changes sensitivity, Left/Right changes bar count, and `q` exits cleanly without a segfault.
- Action: Inspect the HDMI-0 right-screen bar after reloading i3.
  Expected: Font size is 35.6 points at 135 DPI (27 rendered pixels smaller than the original 50 points); other monitors retain their font sizes.
- Action: After refreshing and reloading i3, inspect the DP-2 4K bar and run `i3-msg -t get_bar_config bar-2`.
  Expected: Its font is 46.2667 points at 135 DPI, three rendered pixels smaller than the preceding 47.8667-point setting (seven pixels below the original 50 points). HDMI-0 remains 35.6 points and DVI-D-0 remains 30 points. This host excludes `.config/i3/` from chezmoi; its live font line is updated separately while preserving local additions.
- Action: After `refresh-config` and reloading the i3 bars, inspect each monitor;
  change wallpaper with the normal pywal shortcut and inspect again.
  Expected: Speaker/headphones/display, music notes, thermometer, calendar
  and notification bells render as native color emoji with a 20 px gap before their values (including playback buttons). Emoji-only labels have no extra gap.
  Dividers reserve 25 px, with 15 px of transparent trailing padding per block on
  the secondary bar and 25 px on the other bars. Volume, Redshift, music
  and date values follow pywal color7 while emoji retain their own colors; paused
  DND stays red. Laptop battery, signal, brightness and temperature icons also
  use emoji. The full date retains its calendar icon and the compact form shows
  only the time. On DP-2 the calendar shortens before the music icon and
  playback marker are lost. Music gives way before volume compacts.
- Action: ~/scripts/flavibot-browser
  Expected: After refresh-config, opens https://flavibot.xyz/music-player in a separate Chrome process using ~/.local/share/flavibot-chrome. Sign in once and start playback. Later launches reuse that directory; existing Chrome profiles are untouched. Follow the [short usage guide](flavibot-browser.md) for daily use. Reserve this window for FlaviBot and use ordinary Chrome for YouTube.
- Action: ~/.config/i3blocks/scripts/now_playing_mpris
  Expected: While mpv (with mpv-mpris loaded), FlaviBot or Spotify plays, emits `▶️Title - Artist` for both full_text and short_text, with the color play button small and raised via Pango; when paused, emits `⏸️Title - Artist` with the color pause button rendered the same way. Both markers sit centered rather than touching the bar's lower edge. The third line is pywal color7. The 4K status wrapper measures the live bar font, DPI and workspace buttons to fit this text with an ellipsis; its raw config retains an invisible compact form as a fallback. The bar follows within five seconds and shows no state glyph when no player is eligible. Title-only songs are also eligible; artist/title regex matching is no longer used.
- Action: Reopen mpv after installing mpv-mpris, play a local video, pause/resume with Space, then close it. Repeat with Spotify/FlaviBot playing or paused and try left/middle/right block clicks.
  Expected: Title (or filename) appears within five seconds with the correct state marker. Playing tracks beat paused tracks, including playing mpv while Spotify is paused. Ties prefer Spotify, then mpv, then FlaviBot. Supported clicks target only the displayed player. Long media filenames show a leading ellipsis and retain their ending and extension; short filenames stay intact. With Spotify closed, closing mpv falls back to eligible FlaviBot playback; with none, the block clears.
- Action: Pause Spotify with a loaded song, open a local file in mpv, wait five seconds, then left-click the middle monitor music block. Close Spotify, wait five seconds and click again. Finally reopen Spotify without a loaded track.
  Expected: With mpv playing and Spotify paused, the block shows mpv and the first click pauses mpv. After Spotify closes, clicking still controls the displayed player. Open Spotify without usable track metadata does not hide eligible mpv or FlaviBot playback; with no eligible player, text and click state clear.
- Action: With mpv closed, open the dedicated FlaviBot window with no song loaded while Spotify is available, then repeat with Spotify closed.
  Expected: Generic “FlaviBot - Music Player” metadata never appears, whether exposed as a page-title string or artist “FlaviBot” plus title “Music Player”; the block shows Spotify when available and clears its text and click state otherwise. Real FlaviBot song titles, including title-only songs, remain eligible.
- Action: With Spotify closed, play YouTube in ordinary Chrome and pause FlaviBot in its dedicated window.
  Expected: The block retains the paused FlaviBot song and never shows YouTube. Ordinary Chrome is excluded by process identity, regardless of title, channel, or playback status. YouTube opened inside the dedicated FlaviBot window would still qualify; origin is not exposed by Chrome.
- Action: Play Spotify with dedicated FlaviBot paused, then pause both; close the dedicated FlaviBot window and finally Spotify.
  Expected: Spotify wins both while playing and paused; left-click resumes paused Spotify. Closing the dedicated browser retains Spotify, including paused tracks. With neither eligible player, text and click state clear even if ordinary Chrome is playing.
- Action: With a stable track shown, left-, middle-, and right-click the music block, first with dedicated FlaviBot selected and then with Spotify selected. Try a click immediately after the shown track changes or its player closes.
  Expected: Supported actions are PlayPause, Previous, and Next on the last displayed player's unique D-Bus connection only. Stale state (over 15 seconds), changed tracks, unavailable players, or unsupported actions do nothing; clicks never redirect to another player. Global media-key behavior remains unchanged.
- Action: Run `python3 scripts/smoke_workspace_icons.py --live`, inspect workspace buttons, then try Alt+1–9/0 and Super+1/F11; use a disposable window for Ctrl+Alt+digits and Alt+Shift+1–5.
  Expected: The checker passes; workspace icons render in color with 15px left padding, 10px between number and icon, and 30px right padding at Xft.dpi=135. Numeric prefixes are hidden, minimum widths are disabled, and Pango spacers compensate for i3bar’s native 6px insets. Recalibrate outer spacers if Xft.dpi changes. Existing select/move shortcuts reach the same numbered workspaces. No stale duplicate labels appear; app launch shortcuts still reuse their existing workspace variables.
- Action: At a fresh i3 login, wait for Chrome and Vesktop, then open a terminal with Ctrl+Enter before switching workspaces.
  Expected: Chrome is on 3, Vesktop is on 6, and the terminal opens on 1. The bar has no unlabeled workspace button. After selecting another workspace, Ctrl+Enter opens the terminal there.
- Action: Focus a workspace on the left monitor, press `Alt++` until it moves across the middle 4K monitor to the right monitor, then press `Alt+-` to move it back.
  Expected: Workspace movement follows the physical left-middle-right monitor order and reverses cleanly.
- Action: Launch the primary terminal from an i3 binding that uses this repo's rendered config, then press Super+C to start a fresh Codex session.
  Expected: The normal terminal windows open in `kitty`. The Codex shortcut also uses Kitty and passes --no-alt-screen so its transcript is retained in native terminal history.
- Action: Keep one or more `kitty` windows open, run `/home/example/scripts/apply-pywal-theme <wallpaper>` or trigger one of the wallpaper-changing shortcuts, and then open one additional `kitty` window.
  Expected: Six saturated ANSI hue families remain distinguishable; normal/bright variants share their hue and brights are only slightly lighter. Accent hues center on the extracted wallpaper palette's chroma-weighted hue and use a symmetric ±10° arc when the brightest accent stays at or below OKLab lightness .63, otherwise a symmetric ±15° arc. A red/black wallpaper has saturated dark red/crimson accents with no forced green, blue or pink accent. Body text is neutral. Accents have OKLab chroma .06–.175, lightness at most .88 and minimum .02 distance. Inspect strings, comments, types, functions and keywords in a real Python buffer for competing salience; passing contrast alone does not establish comfort.
- Action: On the dim wallpaper, restore with `~/scripts/apply-pywal-theme -R -n`, type `lsd -F --group-dirs first` in fish, and open `alsamixer`. Repeat after a normal wallpaper change; open a fresh Kitty window as well.
  Expected: Fish arguments/options and alsamixer purple/blue labels are readable in existing and new windows. ANSI accent slots meet at least 3.0:1 and neutral slots at least 4.5:1 against the dark background's 10%-white bound and 90%-opacity black/white composites; color7 and special foreground/cursor meet 7:1. An already-dark special background stays unchanged; one below the 10:1 white-composite headroom is darkened only to make room for muted accents. Application truecolor, colored selection backgrounds, exact per-pixel contrast at the configured 0.7 Kitty opacity, and opacity below the 0.9 composite envelope are outside coverage.
- Action: Immediately before merging the wallpaper collections, run `scripts/executable_verify-wallpaper-merge --root ~/Pictures/Backgrounds --plain` and inspect the printed JSON report path. If a stable report is needed, use a new `--report PATH` outside the root and live cache; otherwise omit it for a unique temporary report.
  Expected: Each run recursively discovers every supported image under the root, including root files, `4k`, `dark` and `light`; `.git` is excluded and future files are included automatically. The JSON report gives absolute image paths, before/after palettes, per-role contrast ratios, chroma/lightness bounds, paired-bright validation, minimum distance and closest pair, failed checks, child commands and captured output. It diagnoses background preservation or the darkening used when 10:1 white-composite headroom is needed. The verifier checks 18 text slots against per-role floors (3.0:1 for the 12 accents, 4.5:1 for neutral roles, 7:1 for color7, foreground and cursor) and the 12 ANSI accents for OKLab chroma .06–.175, lightness at most .88, .02 minimum OKLab distance, 12 unique colors and paired lighter brights; it also verifies pywal extraction, restore/exports and background preservation. XCF images use GIMP visible-layer decoding to a source-hash-addressed cached PNG, leaving the source untouched; missing GIMP blocks only XCF decoding and gives an actionable install/export remedy. While a legacy bright/dim split exists, non-editing-to-editing duplicate-name or ancestor collisions block even identical files, and unknown files, symlinks in merge sources, missing folders and empty collections also block; a flat dark/light collection has no merge sources. `shuffle.txt` stays behind, while unrelated non-image files outside merge sources are treated as metadata. Exit 0 means images-only merge is safe; exit 1 reports failed checks or blockers; exit 2 indicates setup failure. `--details` prints raw diagnostics. It never moves files or changes the live palette, and it does not certify colored selection backgrounds or application-owned truecolor. Rerun immediately before moving anything. The automated tests use a deliberate collision fixture.
- Action: Keep Vim/Neovim open while restoring the palette with `~/scripts/apply-pywal-theme -R -n`; reopen st after rebuilding its generated colors header when applicable.
  Expected: Vim uses explicit pywal background, not brightened ANSI black; the background stays the same unless white-composite contrast is below 10:1, when it is darkened to recover accent headroom. Existing Vim watchers update without restart. The six Vim accent lanes remain distinct; weak unvalidated palettes retain the legacy strongest-readable-accent fallback. Generated st header uses special background index 256 and readable ANSI color0. Headless regressions: `python3 -m unittest discover -s tests -p 'test_pywal_*.py'`.
- Action: In Kitty, print 200 numbered lines, press Ctrl+A, then Ctrl+Shift+C and paste into an editor. Repeat after selecting a smaller region first.
  Expected: The highlight includes the earliest retained line above the screen through the last visible line; pasted text includes the first and last numbered lines. Ctrl+A replaces the shell/application line-start shortcut. Selection is limited to retained history (50,000 configured lines).
- Action: Repeat inside tmux, including from an existing copy selection with either emacs or vi mode keys. Press Ctrl+A twice, copy with Ctrl+Shift+C, then Escape and type at the prompt.
  Expected: All retained text in the active pane is selected and copied, including wrapped lines and offscreen history. Repeating Ctrl+A selects the same complete text. Escape returns to live input; Ctrl+Space remains the tmux prefix.
- Action: Run `/home/example/scripts/apply-pywal-theme <wallpaper>` with a bright or high-saturation wallpaper, then inspect the i3 workspace bar and focused window chrome.
  Expected: The bar and focused workspace/client colors use restrained accents, but text and icons remain clearly readable against the workspace backgrounds instead of landing on low-contrast combinations such as pale icons over bright yellow backgrounds.
- Action: Open a terminal, run `./scripts/executable_setup-st.sh --skip-install`, and inspect both `~/.config/st/config.def.h` and your `st` source checkout `config.def.h`.
  Expected: The script renders the tracked template into both config locations, preserving the repo's pywal, font, copy/paste, and scrollback settings while printing the exact `sudo make -C <st-source-dir> install` command for the final compile step.
- Action: Open `st`, run enough output to exceed one screen, then scroll upward with the mouse wheel and `Shift+PageUp`.
  Expected: `st` keeps a deep local scrollback buffer so you can continue moving upward through old output instead of stopping after one screen.
- Action: While still scrolled up in `st`, drag-select older output, press `Ctrl+Shift+C`, then paste it elsewhere with `Ctrl+Shift+V`.
  Expected: The copied text comes from the scrolled-back output, and the copy/paste shortcuts match the normal terminal habit without forcing tmux copy mode for basic selection.
- Action: Restart the OpenCode TUI in kitty after applying this repo's config, then compare its background with an ordinary kitty shell on the same wallpaper.
  Expected: The OpenCode text area, panels, and dialogs show the wallpaper behind text at the same 0.9 opacity as the shell; borders and hover/selection highlights stay visible. `/themes` lists `opencode-transparent` as the selected theme.
- Action: With Kitty open, press `Alt+O`, `Alt+Shift+O` twice, then `Alt+P`.
  Expected: Each press changes background opacity of every Kitty window by 0.05 (first press 0.9→0.95, then 0.9, 0.85) with a notification; `Alt+P` returns to the `background_opacity` in kitty.conf. `journalctl --user -b --since -1min | grep kitty-opacity` prints nothing.
- Action: With Kitty windows open on the 4K monitor, press `Alt+period`, `Alt+comma`, then `Alt+Shift+T`.
  Expected: Each press changes the global i3 titlebar font by 1 point (about 2px at 135 DPI; default 18.5 points gives a 46px titlebar), reloads i3, and shows a notification. `Alt+Shift+T` returns to 18.5 points. Existing window layout and focus stay intact, bar fonts remain 35.6/30/46.2667 points, and `i3 -C -c ~/.config/i3/config` exits 0.
- Action: Restart the OpenCode TUI after applying `dot_config/opencode/cli.json` and `dot_config/opencode/plugins/statusline/`, open a session, send one prompt, then return home.
  Expected: The session footer appends a colored line with model (variant), directory, branch, `in`/`out` token totals, `ctx` used tokens, `left` percent, and `of` window size; the home footer shows model, directory, and branch. In a narrow terminal the line wraps across the full footer width instead of collapsing into a narrow column. Built-in footer content (context, cost, version) stays when space allows. `~/.local/share/opencode/log/*.log` has no `statusline` errors.
- Action: In a session on a `zai-coding-plan` or `opencode-go` model, read the footer, then switch to a model on the other provider, then to `opencode/deepseek-v4.1-flash-free`.
  Expected: Both footers end with `5h N% │ wk N%` (red at 80% or more) that swaps to the new provider's figures within about 5 seconds of each switch; the segments disappear on the free `opencode` model. `grep statusline/get ~/.local/share/opencode/log/opencode.log | tail -5` shows `http.status=200` and no `[statusline]` error lines.
- Action: Restart the OpenCode TUI after applying `dot_config/opencode/cli.json`, `dot_config/opencode/plugins/title-spinner/`, and `dot_local/share/fonts/HackSquareSpinner-Bold.ttf` (if newly installed, run `fc-cache -f ~/.local/share/fonts` and `i3-msg restart`), open a titled session, send a prompt, then wait for it to finish.
  Expected: While busy, the Kitty window/tab title rotates the `U+FFF00`/`U+FFF01`/`U+FFF02`/`U+FFF03` spinner in `OC | <spinner> <session title>` every 100 ms, showing a filled square moving clockwise inside an outlined square with no missing-glyph box. When idle, the title restores to `OC | <session title>`, and home still shows `OpenCode`. `~/.local/share/opencode/log/*.log` has no `title-spinner` load errors.

### Kitty and Codex overviews

Kitty's i3 titlebar displays Codex's activity indicator and a short summary of
what the agent is doing now. After refresh-config, reload i3 and launch a new Codex
process, including codex resume, to load the updated title settings and instructions.
Switching threads inside an existing TUI is not a startup-config reload. Automatic
summaries also rename saved conversations; they update at meaningful transitions, without
periodic /btw requests. Fullscreen hides i3 titlebars. No sudo is needed.

- Action: Inspect existing Kitty windows after deployment, then open a new Kitty terminal and start Codex using Super+C or codex.
  Expected: Each Kitty window has one titlebar. New/resumed Codex shows an activity indicator and a short current-work summary without the project suffix; ordinary shells show their normal title. Other applications retain their existing border behavior.
- Action: Run two independent Codex conversations in the same repository with different tasks, then change the objective or move to a meaningful new phase in one conversation.
  Expected: Each agent uses its own 3–5-word summary (at most 36 characters). The changed conversation updates its title without renaming the other; the label describes the work rather than the most recent shell command.
- Action: In a fresh Codex process, paste session-review output whose first recap is an old video repair, and ask the agent to improve the Second Brain review output. Continue into verification, then resume the task in a new process.
  Expected: Before its first substantive progress update, the saved conversation name and Kitty title describe the Second Brain review, not the quoted video repair. Later progress updates and resume keep the title aligned with the actual task/phase; another conversation's name stays unchanged. This checks agent instruction compliance as well as title transport.
- Action: Narrow a split, switch between split and tabbed layouts, and toggle fullscreen on and off.
  Expected: Titles stay within their available width without overlapping neighboring windows. Fullscreen hides the titlebar; leaving fullscreen restores it. No extra header appears inside the terminal transcript.
- Action: Observe an agent while working, awaiting input, and after verified completion; then resume that conversation.
  Expected: Codex's native activity/attention indicator remains available. The summary reflects the current phase or verified result, and its saved conversation name persists across resume.
- Action: In a Codex environment without the native title tool, use /rename to set a short task name.
  Expected: The existing native name remains until manually renamed. The titlebar displays the manual name without introducing a polling service or another model request.
- Action: Repeat the existing Kitty scrolling checks below in a titled window.
  Expected: The scrollbar, paging, selection and inline Codex history still behave as documented.

### Desktop notification font comparison

Check large text throughout popups about 669px wide with naturally growing height, or add `--compare` for old/new references. Run refresh-config and `~/scripts/codex-notification-activate` first. The font is 23.25 points, 1.5 times the preceding 15.5-point size; desktop DPI scales actual pixels. No sudo.

- Action: Run `~/scripts/notification-font-test`.
  Expected: Codex and Discord samples have large titles and body text throughout, wrap without clipping at about 669px rendered width and last 15 seconds. Height follows the text up to 600 logical pixels; long messages are not forced into 16:9. Samples avoid the codex-kitty audio rule.
- Action: Send one sample with `~/scripts/notification-font-test --app codex`, then run `xwininfo -name Dunst` while visible.
  Expected: Actual rendered width is about 669px including the frame on the current 135-DPI desktop; height grows with wrapped text. Check runtime dimensions rather than only deployed config.
- Action: Run `~/scripts/notification-font-test --compare --app codex`.
  Expected: One Codex sample shows the same sentence at 15.5 pt and 23.25 pt. The smaller line is deliberately the old-size reference.
- Action: Run `~/scripts/notification-font-test --app discord --plain`.
  Expected: Only the Discord sample appears, with large chat text throughout; terminal output is ASCII.

### Terminal notification Markdown bold

Apply with refresh-config, then activate the callback in existing Kitty instances without restarting terminals or resetting notification state. Check bold, literal/code and unchanged plain text through native Kitty delivery; no sudo. Only Markdown strong emphasis is supported.

- Action: Run `~/scripts/notification-markdown-test --activate-all`.
  Expected: Prints an acknowledged activation count and shows a native popup whose title/body render bold emphasis without surrounding double asterisks. Literal HTML is escaped. Existing terminals and native click/focus behavior remain usable.
- Action: Run `~/scripts/notification-markdown-test --case literal --plain`.
  Expected: Bold renders; literal `<span>` and `&` display as text, while double asterisks inside code/escaped markers stay literal. Terminal output is ASCII.
- Action: Run `~/scripts/notification-markdown-test --case plain --plain`.
  Expected: Plain sample text arrives unchanged through Kitty. Popup width/font match the current Dunst settings.
- Action: Click a native sample, then request a real unfocused Codex completion with `**bold**` in its answer.
  Expected: Sample click focuses its originating Kitty window; the Codex popup formats emphasis while existing focus suppression, notification IDs and sound provenance remain native.
- Action: If activation fails, run `~/scripts/notification-markdown-test --details` after opening Kitty.
  Expected: Concise error by default; requested details expose the remote activation failure. New Kitty instances load the callback automatically.

### Codex notification sound

Apply the [notification sources](codex-notification-sound.md), restart Dunst
(which clears its history/queue), and start a fresh Kitty process. No sudo is
needed. Activation is a one-time installation/update step; afterward open Kitty
normally. Changing the clip needs only `set`. The popup checks below assume `speech disable`; optional speech is checked afterward. Live audio acceptance requires
an existing local short MP3; this checkout bundles `scripts/sire.mp3`.

- Action: `~/scripts/codex-notification-activate --open-kitty`
  Expected: Your notification-bus Dunst restarts and a fresh Kitty process opens;
  existing terminals remain open. Its history/queue clears; the sound setting is
  unchanged (disabled on a fresh installation).
- Action: `~/scripts/codex-notification-sound status`
  Expected: A fresh installation reports aligned sound/speech state and voice readiness.
  `status --plain --details` uses ASCII and reveals machine-local JSON/error-log paths. No local sound-path
  setting is bundled. An already configured machine reports its selected path.
- Action: Run `chezmoi apply "$HOME/scripts/sire.mp3"`, then `~/scripts/codex-notification-sound set "$HOME/scripts/sire.mp3"`.
  Expected: With an existing clip at that path, sound is enabled through local
  mode-0600 JSON. The MP3 stays intact; `set` only stores its path.
  Selecting another filename with spaces preserves the entire path.
- Action: If visible popups have neither clip nor speech, run `~/scripts/codex-notification-sound status --details`, correct a missing clip path with `set`, then run `~/scripts/codex-notification-sound preview --title "Notification audio check" --details`.
  Expected: A stale path reports an error before either audio stage. After selecting an existing clip, status reports it enabled and preserves the existing speech setting. With the voice ready, preview plays the clip then the sentence and exits 0 without a daemon restart. Historical error-log entries retain their old timestamps.
- Action: `~/scripts/codex-notification-sound preview`
  Expected: One clip plays without a popup; exit 0 on success. Invalid/missing
  files or unavailable mpv report errors and exit 1 without affecting popups.
- Action: With Sire selected and the voice installed, run `~/scripts/codex-notification-sound preview --title "Your notification is ready."`.
  Expected: "Sire" plays once, then Ryan reads "Your notification is ready."; the old question phrase is absent. The original question MP3 remains intact.
- Action: `~/scripts/codex-notification-sound smoke tagged`
  Expected: One synthetic Dunst popup and one playback. This checks the Dunst
  rule/player; it does not establish real Codex origin detection.
- Action: `~/scripts/codex-notification-sound smoke kitty`
  Expected: An ordinary Kitty popup with Codex-looking text and no sound.
- Action: In a fresh local Kitty/Codex session with notifications enabled,
  submit a normal task and focus another app before the turn completes.
  Expected: One completion popup and one playback. Clicking its existing
  action focuses the originating Codex terminal, even if another Kitty
  terminal was active. Content and expiry remain unchanged.
- Action: In that session, exercise an ordinary task that requires approval,
  then focus another app while Codex awaits the approval.
  Expected: One approval popup and one playback; approval still works normally.
- Action: Complete another task while keeping its Codex terminal focused.
  Expected: Existing focus suppression is unchanged. When no popup is emitted,
  there is no audio. Do not use synthetic OSC 9 emission for this check.
- Action: `~/scripts/codex-notification-sound disable`
  Expected: Local setting is removed, MP3 stays intact, and subsequent popups
  remain visible and silent. Invalid sound config never breaks popup delivery.

The automated private-daemon check also covers queued display, duplicate
stacking, suppression and history. Dunst 1.9.2 may sound once on recall of a
silently stacked duplicate; normal already-sounded history stays silent.

- Action: Run `~/scripts/setup-codex-notification-speech --install`, then `--check` and `~/scripts/codex-notification-sound preview --title "Smoke-test VPS backup"`.
  Expected: Pinned Piper 1.8.0 and English Voice Contributor high voice at pace 0.95 verify without sudo; preview plays exactly one MP3 followed by that title. Repeating check/preview without internet succeeds, and temporary WAVs disappear.
- Action: After deployment, start/resume affected conversations, then run `~/scripts/codex-notification-sound speech enable`.
  Expected: Status shows enabled and ready. No hook trust is required. A tagged Dunst smoke popup is silent; existing popup actions and content remain unchanged.
- Action: Use two named conversations sharing a terminal. Complete focused/background turns, rename one and complete again, then request permission including an automatically reviewed request while the task continues. Also complete an ordinary spawned agent with its own saved title.
  Expected: Each user-facing completed answer with nonblank final text plays exactly one MP3 then its exact current saved title, never the visible or parent conversation's title. Ordinary spawned agents (including inherited completion on spawn), internal reviewers and permission requests/reviews during work stay silent. Focused completion sounds without forcing a popup. Unknown/mismatched identity or ambiguous provenance and empty/missing answers stay silent; only a verified user-facing answer with a missing title falls back to MP3 only.
- Action: From `~/linux-config`, run `python3 -B scripts/smoke_codex_notification_events.py --installed --plain`; use `--case worker`, `empty`, `missing`, `unknown`, `ambiguous`, `parent` or `permission` to repeat one scenario.
  Expected: No hardware audio or setting changes. The deployed bridge runs against isolated event metadata and a silent fake player; completion reports `PASS completion: 1 playback(s)` and each false trigger reports zero. Each case shows progress; mismatches exit 1.
- Action: Trigger simultaneous completions and preview a Unicode title with quoted shell-sensitive text. Temporarily make the Piper environment unavailable and repeat, then restore it.
  Expected: Complete audio sequences never overlap; text is spoken literally. Unavailable synthesis retains one MP3, logs the failure and does not delay Codex or change permission decisions.
- Action: After deployment, start/resume Codex and inspect `/hooks` for enabled/trusted blocking and async question entries running `python3 /home/example/scripts/codex-notification-event`; let a real task queue a nonblocking follow-up question.
  Expected: The TUI shows a queued question, the selected question MP3 plays once, then Voice Contributor speaks one concise sentence about the question itself. Choices and the task title are omitted. Work continues and answering through Shift+Left still works.
- Action: Queue two questions together, then exercise a blocking question in Plan mode.
  Expected: Each request plays one MP3 then one sentence; multiple prompts share that sentence, and a blocking question announces before you answer. Rejected async requests, helpers and permission reviews do not announce.
- Action: From `~/linux-config`, run `python3 -B scripts/smoke_codex_question_events.py --installed --case question --plain`; repeat with `multi-question`, `question-blocking`, `question-worker`, `question-empty` and `question-secret`.
  Expected: Valid cases report two silent fixture-player calls (clip then exact spoken sentence); worker, empty and secret cases report zero. No real audio, settings changes, sudo or voice downloads.
- Action: Run `~/scripts/codex-notification-sound speech disable`, then repeat a displayed completion/approval and a focused completion.
  Expected: Displayed popups regain their original single MP3. Focus suppression again suppresses audio, and the selected MP3 remains configured.

### Local Codex voice auditions

Compare the ten numbered local voices, then replay favorites with new wording before selecting one. Install Piper with the existing speech setup helper first. No sudo; first model downloads require internet. Voice auditions do not change speech activation or the selected notification voice.

- Action: `mpv --no-config --no-video ~/scripts/Voice Contributor-celebrate.mp3`.
  Expected: The committed Voice Contributor high reference sample reads the celebrate line at pace 0.95, without the separately retained question intro.
- Action: `~/scripts/codex-voice-auditions --list`, then `--samples`.
  Expected: Stable numbers 1–10 (Amy through Jenny Dioco), region/model IDs, and three shared sample sets; no download or audio.
- Action: `~/scripts/codex-voice-auditions`.
  Expected: All ten run in numbered order with visible names, the question clip then speech per voice, a remaining-gap reading and saved WAVs/manifest. Synthesis overlaps the clip, audio never overlaps within a sequence, and downloads/slow generation report ongoing elapsed activity.
- Action: `~/scripts/codex-voice-auditions --voice 1 6 --sample celebrate --offline`.
  Expected: Cached Amy and Voice Contributor play with identical upbeat wording and their original numbers, no network downloads. If either model is missing, an actionable offline warning appears before playback.
- Action: `~/scripts/codex-voice-auditions --voice 6 --text "All done! The tests passed, and your changes are ready."`.
  Expected: Voice Contributor alone reads the literal custom line after the question clip; number 6 and name appear immediately before speech. Compare naturalness and energy by listening.
- Action: `~/scripts/codex-voice-auditions --voice 1 --sample celebrate --length-scale 0.9 --offline`.
  Expected: Amy uses a brisker pace, with the question clip and measured remaining gap; notification settings retain their prior values.
- Action: `~/scripts/codex-voice-auditions --voice 1 --render-only --output-dir /tmp/codex-voice-check --offline`.
  Expected: One nonempty WAV plus manifest.json; no audio. Manifest records voice number/name, wording and pace; clip-gap field is null for rendering.
- Action: `~/scripts/codex-notification-sound preview --title "All done! The tests passed."`.
  Expected: Selected Voice Contributor high voice at the celebrate pace (0.95) is synthesized during the MP3; one MP3 then one title with reduced remaining wait. Simultaneous notifications remain serialized; failure retains the existing MP3 fallback. Approval speech remains silent.

### Short Voice Contributor introduction

After refresh-config, try the stored introduction and custom text in your existing fish shell; no abbreviation reload is required. No sudo; the default saved MP3 needs mpv, while custom words also need installed Piper.

- Action: Type `rintro` and press Enter in interactive fish.
  Expected: Immediately plays the exact saved example-user introduction in Voice Contributor's voice, without the question clip.
- Action: `fish -c 'rintro --help'`.
  Expected: Usage with --text, exit 0, no audio; command resolves without abbreviations.
- Action: `rintro --text "Welcome back! Your changes are ready."`.
  Expected: Voice Contributor reads those custom words only, with no question clip; notification settings remain unchanged.
- Action: `~/scripts/Voice Contributor-intro --help`, then `~/scripts/Voice Contributor-intro --text`.
  Expected: Help shows default text and --text usage without audio; missing words exit 2 with usage.
- Action: `~/scripts/codex-notification-sound preview --speech-only --title "Only Voice Contributor speech." --plain`.
  Expected: Speech only, even without a configured question clip. Blank titles are rejected before children; missing/failed voice returns nonzero with an actionable warning.
- Action: `mpv --no-config --no-video ~/scripts/Voice Contributor-intro.mp3`.
  Expected: The same literal default introduction; no synthesis delay or question clip.

### tmux pane history scrolling

Scroll, select and copy with familiar gestures. Start a left-button selection,
drag to the pane's first text row, and keep holding there to scroll into older
output while extending the same selection. Stay inside the text area, below
Kitty's titlebar; no wheel movement is needed. Release, then copy
with Ctrl+Shift+C; the highlight and viewport remain in place. Escape returns
to live input. The history-mode status line shows the copy and exit shortcuts.
Use the disposable helper below after refresh-config; no sudo is needed.
Use a pane at least three text rows tall for the tmux 3.4 edge-release workaround.

- Action: Run ~/scripts/tmux-scrollback-smoke, then hold Shift and wheel up over the text with no mouse button held.
  Expected: Earlier numbered HISTORY lines appear. Plain wheel also browses history at a shell, and Alt+wheel remains available. New panes retain up to 50,000 rows; record 000001 is reachable in the 3,000-record fixture. Existing panes retain their old limit and discarded output cannot be recovered.
- Action: In the fixture, left-drag from a numbered line to the first text row. Keep the button held and the pointer stationary inside that row until more than two screens scroll past; do not hold Shift. Release and paste into an editor on another workspace without pressing a copy shortcut. Middle-click in an empty tmux shell too. Include a long WRAPPED logical line ending in END.
  Expected: Older numbered rows continue appearing without wheel events. One continuous blue selection grows across screens and persists after release. The pasted text includes every selected record and wrapped logical line in order, without extra newlines at soft wraps; the viewport stops when released and stays in place through repeated copying. Both pastes match. Explicit Ctrl+Shift+C shows Copied.
- Action: Copy unrelated text in another application, return to the retained tmux selection, press Ctrl+Shift+C again and paste into the editor.
  Expected: The entire original selection replaces the unrelated clipboard text. No mouse button needs to be held while copying. A copy request without a selection shows a selection hint instead of clearing the clipboard.
- Action: Press Escape, type hello and Enter, then press Ctrl+D at empty live input to close the fixture.
  Expected: Escape returns to the live tail in one step and INPUT hello confirms normal typing. Wheel-down alone also exits wheel-entered copy mode if you have not started a selection; after selecting, use Escape. Only the disposable fixture closes.
- Action: Run ~/scripts/tmux-scrollback-smoke --app-mouse. Try plain wheel/click, then Shift+wheel up, release Shift and repeat the held-edge drag/release/copy check.
  Expected: Ordinary application gestures produce APP_MOUSE records. Shift+wheel explicitly opens tmux history despite app mouse ownership; the same multi-screen selection/copy flow works. Escape returns to the application. Alt+C also opens history without a wheel. Alt+wheel remains an alternative. tmux history is separate from an application's private document history.
- Action: Drag across a wrapped line in plain Kitty. Middle-click in a tmux shell on another workspace, then paste with Ctrl+Shift+V in an empty editor.
  Expected: Both receive the same line without an inserted newline. A mouse-aware app still receives its middle click.
- Action: In a fresh raw Kitty shell without tmux, select text normally and copy with Ctrl+Shift+C. In tmux, hold Shift while dragging to deliberately select the visible Kitty screen, then copy with Ctrl+Shift+C.
  Expected: Native Kitty selection copying remains available. Ctrl+Shift+C chooses the native Kitty selection when one exists, otherwise the highlighted tmux selection. Native Shift-drag cannot select tmux-owned older output. The shortcut works both from an interactive fish shell and the i3 launcher using fish -c tmux-attach; the shell may own the foreground process group while tmux is another member.
- Action: Separately try dragging the right edge of the tmux fixture.
  Expected: Installed tmux 3.4 has no draggable pane history scrollbar (native support first appears in 3.6); edge dragging selects text rather than giving raw Kitty thumb parity. The scroll/copy flow above uses pane-owned history.

### Prepared tmux scrollbar preview

Preview native pane scrollbars using the separately installed tmux 3.8 binary.
The default tmux and existing sessions keep running on their original server.
This requires `~/.local/opt/tmux-3.8/bin/tmux`; it is a local preparation,
not an automatic bootstrap dependency. No sudo is needed.

- Action: Run ~/scripts/tmux-scrollback-smoke --scrollbar.
  Expected: A separate Kitty window opens a disposable tmux 3.8 server with a right-edge pane scrollbar and 3,000 numbered history records. The helper prefers ~/.local/bin/kitty when installed, so an older /usr/bin/kitty earlier on PATH cannot reject the modern configuration. No configuration-error dialog appears. Current school-2 windows and all other sessions remain running.
- Action: Grab the pane scrollbar thumb at the right edge and drag it upward, then back downward. Press Escape, type hello and Enter, then Ctrl+D at empty input.
  Expected: The pane shows earlier numbered HISTORY records without selecting text. Escape returns to live input, INPUT hello appears, and Ctrl+D closes only the disposable preview.
- Action: Repeat with ~/scripts/tmux-scrollback-smoke --scrollbar --app-mouse.
  Expected: The tmux pane scrollbar still browses history while plain wheel/click events over the application produce APP_MOUSE records. Only preview processes are cleaned up on exit.

Preparing this binary does not add a scrollbar to already-running school-2.
Activating it there requires a separately approved migration to a new server;
do not kill the shared 3.4 server or replace its client while work is active.
The current edge-selection regression suite passes 24/24 on 3.4 and 20/24 on
3.8: stationary top/bottom edge gestures differ in both copy-mode tables.
The preview checks scrollbar dragging; it does not certify replacement of the
existing selection workflow. Resolve those differences before migration.

### Kitty and Codex scrolling

Use a fresh Kitty window after refresh-config: a larger history cannot recover
lines an older window already discarded. This checks one scrollbar per Kitty
terminal window. Inside tmux, use wheel/Alt+wheel or Alt+C copy mode for pane-owned history; see the tmux checks above.
The fixture uses the normal Kitty configuration without overrides. Ordinary
Codex launches use the persistent tui.alternate_screen = "never" setting;
restart or resume an existing Codex session to pick up that default.
Keep the fixture at least 40 columns wide through the first history check so
wrapping all 10,000 records fits inside the configured 500,000-line buffer.
Kitty's native history limit is 500,000 lines; tmux keeps its separate
50,000-line limit per pane.

- Action: /home/example/scripts/kitty-scrollback-smoke
  Expected: A separate window titled “Kitty scrollback smoke test” opens with 10,000 numbered history records and wrapped text. A narrow window first prompts you to widen it to at least 40 columns and press Enter. No sudo, model request, or configuration change is needed. The window keeps the current pywal colors and 0.9 opacity, with a thin rounded scrollbar at the right edge; hovering makes it wider and easier to grab.
- Action: Drag the scrollbar thumb to the start, middle, and end of the fixture history.
  Expected: You can reach HISTORY 000001, intermediate records, and HISTORY 010000. The thumb remains grabbable even with a long history; the track is unobtrusive until hovered.
- Action: Press Shift+PageUp repeatedly, then Shift+PageDown, then Ctrl+Shift+End.
  Expected: The view moves by pages through native history and returns to the newest output. These modified keys control Kitty; plain PageUp/PageDown remain available to the foreground application.
- Action: Drag-select an older record, copy it with Ctrl+Shift+C, paste it into an editor, then resize the test window.
  Expected: The copied number and text match the selected record. Wrapped text remains readable after resizing, and scrolling does not leave persistent rendering artifacts.
- Action: Return to the bottom, press Enter to start streaming, then scroll several pages up while new lines arrive.
  Expected: 300 STREAM records arrive over about 30 seconds. The older text stays in view while output continues; Ctrl+Shift+End returns to the live tail. Once the stream finishes, press Enter to close only the fixture window.
- Action: Start Codex normally from a fresh Kitty window using codex or codex resume, let a normal task produce several screens of output, then drag its scrollbar and use Shift+PageUp/PageDown. Repeat with Super+C.
  Expected: Earlier Codex transcript output remains reachable through Kitty's native history while the session runs. Plain launches use the persistent inline-mode default; Super+C also passes --no-alt-screen and uses the same Codex 0.160.0 installation as the current shell. Already-running sessions retain their original mode. The fixture checks terminal mechanics, while this step verifies actual Codex rendering and streaming behavior.

## YouTube Downloader

- Action: Install bxyt 0.2.0 or newer, run `refresh-config scripts/executable_yt-dl` from linux-config, then `yt-dl --plain --help` in Fish.
  Expected: The launcher warns about deprecation on stderr. Blood help shows `--playlist`, `--latest N` and `--output-dir` on stdout. No media tool is needed for help.
- Action: Run `python3 -B -m unittest tests.test_yt_dl tests.test_yt_dl_quality tests.test_yt_dl_chezmoi tests.test_srt_backfill` with bxyt on PATH.
  Expected: The offline tests check the legacy destination, literal argument forwarding, status propagation, verification, channel archive, selector and backfill. Check for skipped dependencies.
- Action: yt-dl 'https://www.youtube.com/watch?v=oLOzkH0zVZo' -o /tmp/yt-dl-smoke
  Expected: In a fresh output directory, creates a lowercase kebab-case title-only filename without a video ID or JSON sidecar, selects yt-dlp's best available video/audio without a resolution cap or MP4 preference, merges separate streams into MKV without transcoding, then automatically checks actual video/audio with ffprobe against fresh yt-dlp formats before printing the absolute final path. Stderr shows download percentages and elapsed updates during transfer, then the quality-check status and VERIFIED resolution/FPS and whether 4K was verified or not reported. Repeating the command preserves existing media; a lower-resolution or more-than-1%-lower-FPS existing file fails verification and suggests a fresh -o directory. Inconclusive extraction also returns nonzero. Network/platform failures return nonzero with diagnostics.
- Action: bxyt --playlist 'https://www.youtube.com/playlist?list=<small-playlist>' -o /tmp/yt-dl-playlist-smoke
  Expected: Lists the playlist once, then downloads each entry in order with the same per-video quality verification as single-video mode. Prints one absolute path per verified video to stdout, [i/N] entry progress and a final playlist finished summary on stderr. Unavailable entries print FAILED lines without stopping the run; exit status is 0 only when every listed entry verified. Repeating the command resumes by skipping and re-verifying existing files.
- Action: bxyt '<video URL>' --srt -o /tmp/yt-dl-srt-smoke
  Expected: After the usual verified download, a separate best-effort pass saves an English SRT beside the video (title stem plus .en.srt), including for an already-existing video. With no English subtitles available the video still succeeds with a no-subtitles warning; the subtitle pass never fails a verified video. Also works with --playlist.
- Action: python3 tests/check_yt_dl_live.py
  Expected: Retains media in a fresh /tmp/yt-dl-live-* directory and prints PASS only after matching video ID, nonempty file, audio/video streams, duration, and full decode checks succeed. Requires network access, current yt-dlp, ffmpeg, and ffprobe.
- Action: Run `python3 -B -m unittest tests.test_xqc_vibe_sync` from linux-config.
  Expected: 12 offline tests pass. They cover the bxyt title-slug rule, stopping at an archived or locally present video, reacts and keyword filtering, `--all`, archive parsing and idempotent appends, transient-retry detection, and the CLI exit codes plus `--json`/`--plain` output.
- Action: xqc-vibe-sync --dry-run
  Expected: Lists the newest channel uploads once, prints the candidate vibe-coding videos and the archived or local video that stops the scan, then exits 0 without downloading. A second dry run after a real sync reports 0 candidates and stops at the just-downloaded ID.
- Action: xqc-vibe-sync --json --quiet
  Expected: Downloads only the missing vibe-coding uploads through `bxyt --srt` at the highest available quality with English SRT, appends each verified ID to `.yt-dl-archive`, prints one JSON object on stdout with `candidates`, `boundary`, `saved`, `failed`, and `summary`, and exits 0 when nothing fails.

## Kick VOD Downloader

- Action: Run refresh-config, then kick-vod xqc --list in Fish
  Expected: Chezmoi installs ~/scripts/kick-vod with execute permission and current source content. Prints a table of the 50 most recent VODs, newest first, with index, local start date/time, duration, views, and truncated titles; a selection hint follows on stderr.
- Action: kick-vod xqc --date 2026-12-08 --sample 60 -o /tmp/kick-vod-smoke
  Expected: Downloads a 60 s opening sample of the matching VOD at the highest reported quality, shows live download percentage, speed, and ETA on stderr, then a ffprobe quality VERIFIED line at the highest reported resolution/frame rate with audio. One absolute path on stdout, named with the VOD date, title slug, short ID, and -sample60s suffix. Repeating the command preserves the existing file, re-verifies it, and exits 0.
- Action: kick-vod xqc --title-match DEFINITELYNOTINTHETITLES --plain
  Expected: Exit 1 with a no-match message naming the window; ASCII output without emojis.
- Action: kick-vod xqc --index 1 --sample 60 --srt --srt-model base.en -o /tmp/kick-vod-srt-smoke
  Expected: After the verified sample, queues a systemd user unit named kick-srt-<short-id> in slice kick-srt.slice and prints the unit name; `systemctl --user show kick-srt.slice -p CPUQuotaPerSecUSec -p MemoryMax` reports the 25% caps. A whisper SRT lands beside the media as <stem>.en.srt and the temp directory is removed. Requires network, current yt-dlp, ffmpeg, ffprobe, and the local whisper CLI.
- Action: python3 tests/check_kick_vod_live.py
  Expected: Retains media in a fresh /tmp/kick-vod-live-* directory and prints PASS only after one stdout path, a nonempty file, audio/video streams, a 45-90 s duration, and a full ffmpeg decode succeed.

## Remote Access

- Action: tests/scripts/executable_setup-aerc-mail_test.sh
  Expected: Fixture-only Gmail and Outlook additions use direct IMAP and their
  respective password/OAuth credential commands; malformed or duplicate labels
  and symbolic targets fail safely; dry runs, status, and test output never
  expose credential values or invoke real OAuth or package mutations.
- Action: Run `sudo ./scripts/executable_setup-mosh.sh` on a Linux host
  meant to accept remote `mosh` sessions.
  Expected: The script installs `mosh` when missing, opens
  `60000:61000/udp` in `ufw` or `firewalld` when one is active, and
  prints whether SSH server bootstrap still needs attention before
  remote clients can connect.
- Action: From Termux on cellular data, run the copied
  `executable_setup-termux-mosh.sh` bootstrap with the PC's existing public
  SSH host, user, and port, adding `--mosh-port 60001` when only that UDP port
  is allowed, then run `ssh pc-remote true` and `pc-mosh`.
  Expected: The bootstrap installs `mosh`, `openssh`, and `rsync`, makes the
  one-way `pc-push`, `pc-pull`, and `pc-sync-*` helpers available, writes
  `--port=60001` into `pc-mosh` when `--mosh-port 60001` is supplied, and
  starts a Mosh session through the PC's forwarded UDP port or range without
  exposing an SSH server from Android.
- Action: Run `python3 scripts/tailscale_e2e_mock/server.py` on the host,
  ensure `tailscale serve` proxies port 8787, then from a phone on mobile data
  with Tailscale enabled open the tailnet HTTPS URL at `/` and press
  `POST mock payload`.
  Expected: The page shows `online` with latency, health and four mock items,
  and the POST returns the echoed payload. The server log records each request
  from the local Tailscale proxy address.
- Action: Run `sudo ./scripts/executable_update-chrome.sh` on a Debian or Ubuntu host with the Google Chrome apt repo configured.
  Expected: The script immediately prints that it is checking Chrome, refreshes APT metadata, then displays the installed and refreshed candidate versions. It upgrades `google-chrome-stable` only when installed is older, re-reads the candidate after installation, and accepts installed versions equal to or newer than that candidate. A failed policy query prints an actionable error instead of exiting silently. `--check` remains read-only and uses cached metadata. Relaunch Chrome and check `chrome://settings/help` afterward.
- Action: Run `sudo ./scripts/executable_update-vesktop.sh` on a Debian or Ubuntu host with network access to Vesktop's official download endpoint.
  Expected: The script prints the installed and latest upstream Vesktop versions, downloads and installs the official amd64 `.deb` when needed, and ends with matching installed and latest versions.
- Action: Quit Vesktop from the tray and reopen it with `vesktop`, Mod4+D, and the app menu. When an update is available and sudo needs authentication, try the app menu once with the password prompt cancelled and again with authentication completed.
  Expected: The updater checks before the app opens. Cancelling the Zenity prompt opens the installed version. Completing the update opens the newer version. An up-to-date launch opens without prompting.

## Shared Postmortem Memory

Use these checks to verify retrieval from another repository and learning from a
changed report. The helper commands are read-only; the reusable smoke script writes
only a disposable temporary fixture and requires no sudo.

- Action: Run `python3 -B tests/test_codex_resume_lock.py` and inspect a known UUID with `bash ~/.agents/skills/postmortem-memory-fix/scripts/fix-codex-resume.sh UUID --json`.
  Expected: Disposable tests preserve the waiting client and unrelated processes. The installed check reports free, busy or protected without sending signals. For an approved takeover, follow the [handoff procedure](postmortem/2026-12-30-codex-resume-writer-lock.md) and confirm the actual interactive prompt.

- Action: python3 -B tests/test_postmortem_memory.py
  Expected: Discovery, aliases, privacy pruning, unreadable paths, changed/missing
  sources, reference/schema contracts, retrieval, status scope and full reviewed
  corpus coverage pass.
- Action: cd /tmp && python3 -B /home/example/linux-config/dot_agents/skills/postmortem-memory-fix/scripts/postmortem_memory.py search "bwrap loopback"
  Expected: It prefers tracked knowledge and returns reference sections with
  verified_workaround status, applicability and source links. Elevation success
  does not claim a repaired sandbox.
- Action: python3 -B scripts/smoke_postmortem_memory.py
  Expected: A cross-repository lookup finds the known workaround; changing a
  synthetic report fails targeted coverage until its reviewed hash and guidance
  are updated. The result remains activation_pending after code verification.
  The script prints PASS and removes its temporary fixture.
- Action: python3 -B dot_agents/skills/postmortem-memory-fix/scripts/postmortem_memory.py scan --root /home/example/coding --root /home/example/linux-config
  Expected: All reviewed physical report aliases remain accounted for with no
  new/changed/unregistered/missing sources or unreadable paths. Copied content is
  one hash; personal-context/private material and dependency/build/git paths are
  excluded before reads. Genuine incidents about template failures remain eligible.
- Action: python3 -B dot_agents/skills/postmortem-memory-fix/scripts/postmortem_memory.py check --postmortem /home/example/linux-config/docs/postmortem/2026-10-05-postmortem-memory-coverage-review.md
  Expected: The current report hash/alias, reciprocal finding links and all
  reference contracts validate. This targeted result does not imply full coverage.
- Action: Ask a fresh agent in another repository to handle a reported bug, then create or materially update its postmortem.
  Expected: It reads postmortem-memory-fix, searches and records applicability before
  retries/remedies; it keeps the immediate living report and directly updates
  tracked linux-config knowledge in the same task, then runs targeted coverage.
  If permissions block that tracked write, it reports the exact path and pending
  learning instead of writing installed memory. A novel search miss leads to a
  new reproducer and review, not an invented known fix.

## Fish Alias Skill

- Action: From the checkout, run `python3 scripts/executable_check-fish-abbr` after checker/generator changes or when diagnosing expansion.
  Expected: installed fish syntax passes; a temporary abbreviation expands through real local interactive fish, is cleared without execution, then removed with absence verified. Nothing is saved. No periodic or shell-startup run is needed.

- Action: After each changed abbreviation is refreshed, run `python3 scripts/executable_check-fish-abbr fm 'cd ~/coding/firstmate'` (replace name and exact expected expansion for the changed shortcut) before commit/push.
  Expected: PASS only if installed syntax and local Space expansion match exactly. A missing abbreviation or wrong expansion fails, blocking delivery. Existing terminals still need a reload. `--plain` uses ASCII; `--details` includes syntax diagnostics.

- Action: After refresh, run `fish --no-config -c 'source ~/.config/fish/key_abbr.fish; abbr --show | string match "abbr -a -- cc *"'`; in an existing Fish shell source that file, type `cc` then Space, inspect and cancel with Ctrl+C.
  Expected: `cc` expands to `cd ~/coding/chartclutch`; its previous Calcurse command remains commented. A repeated request is a no-op. Future changed fish-alias requests prepare required docs before `rf`; after successful refresh, local interactive fish must expand the effective abbreviation plus Space to the intended command/path without executing it, and installed fish syntax must pass before scoped staging, commit and push in one delivery sequence, with the final handoff afterward. Preserve unrelated dirty work; verify the configured remote/upstream and deliver the focused commit plus required docs to that branch, including default main, without routine confirmation. A repeated mapping with attributable pending changes resumes commit/push; only a fully delivered identical mapping is a no-op. Report actual hash/push status. A higher-priority denial remains a blocker requiring its specified approval.

- Action: After refreshing, run `fish --no-config -c 'source ~/.config/fish/key_abbr.fish; abbr --show | string match "abbr -a -- wl *"'`; in an existing Fish shell source that file, type `wl` then Space and cancel with Ctrl+C.
  Expected: `wl` expands to `cd ~/coding/wallet-gas-cost`; the previous Watson mapping is commented in the command template. Repeating the absolute directory request previews a no-op.

- Action: After refresh, source `~/.config/fish/key_abbr.fish` in an existing Fish shell. On an empty command line type `or` then Space; inspect without pressing Enter and cancel with Ctrl+C. Also type `false; or ` and `echo or ` without executing them.
  Expected: Standalone `or` expands to `cd /mnt/usb-8tb/concerts/olivia-rodrigo`; logical `or` and argument `or` remain unchanged. Fish treats `or` as a keyword, so this abbreviation uses a guarded anywhere rule. Existing shells need the source step; a refresh in another process cannot reload their abbreviations.
- Action: Run `python3 -B tests/test_reserved_fish_shortcut.py`.
  Expected: The interactive PTY regression passes for standalone expansion, preserved logical operators and arguments; no mapped command executes.

Check the shortcut skill using disposable fixture sources before making a live
request. The fixture suite does not execute mapped commands or install the cbn
example. Live requests preserve active conflicts with exactly `# ` and refresh
changed mappings; file source keys gain `n` in fish.

- Action: Run `fish --no-config -c 'source ~/.config/fish/key_abbr.fish; abbr --show | string match -r "^abbr -a -- (?:v|kav|kad) .*"'` after refresh-config.
  Expected: `v` expands to `vesktop`, `kav` to `killall vesktop`, and `kad`
  to `killall discord`. Inspection launches no apps and kills no processes;
  the previous `v ./start.sh voice` mapping remains commented in the source.
- Action: python3 -B tests/test_fish_alias.py
  Expected: Command `cbn codex-time burn day` lands in the work section; directory
  and file paths, including spaces/quotes, route correctly. Active cross-source
  conflicts use effective fish names (`bn` file becomes `nbn`), inactive branches
  and unrelated bytes remain intact, identical requests are no-ops, missing or
  ambiguous inputs fail before edits, and generated fish syntax passes. Absolute
  executables with arguments remain commands; stored backticks retain their exact
  text. Pasted `/home/example` directory prefixes become `~`, including quoted
  or escaped spaces; repeated absolute requests are no-ops. Similar usernames,
  embedded home strings, commands and file mappings remain unchanged. Template
  delimiters in new requests are rejected before rendering.
- Action: python3 /home/example/.agents/skills/fish-alias/scripts/fish_alias.py --help
  Expected: Installed helper describes JSON-stdin input, `--repo` and preview
  default; `--apply` is required to write. Readable output is the default;
  `--plain` selects ASCII, `--details` exposes diffs/error evidence, and
  `--json` exports structured results. No mapped command executes.
- Action: python3 -c 'import json,subprocess; r=subprocess.run(["python3","/home/example/.agents/skills/fish-alias/scripts/fish_alias.py","--json"],input=json.dumps({"input":"cbn codex-time burn day"}),text=True); raise SystemExit(r.returncode)'
  Expected: JSON preview reports command routing and work section, showing
  `cbn "codex-time burn day"` and any active conflicts without changing sources.
  If the mapping is already installed, reports a no-op instead.
- Action: fish -n ~/.config/fish/key_abbr.fish
  Expected: Exit 0 after refresh; syntax only, no supplied commands execute.

- Action: From `/home/example/linux-config`, run `rg -n '^cto ' aliases/key_aliases.tmpl` and `fish --no-config -c 'source ~/.config/fish/key_abbr.fish; abbr --show' | rg '^abbr .* -- cto '`.
  Expected: The work template maps `cto` to `codex-time overview`, and the live
  fish definition has the same expansion. These checks do not execute the command.

- Action: From `/home/example/linux-config`, run `rg -n '^ctp ' aliases/key_aliases.tmpl` and `fish --no-config -c 'source ~/.config/fish/key_abbr.fish; abbr --show' | rg '^abbr .* -- ctp '`.
  Expected: The work template and installed fish abbreviation map `ctp` to
  `codex-time projects`; inspection does not execute the mapped command.

- Action: From `/home/example/linux-config`, run `rg -n '^tcs ' aliases/key_dirs.tmpl` and `fish --no-config -c 'source ~/.config/fish/key_abbr.fish; abbr --show' | rg '^abbr .* -- tcs '`.
  Expected: Source has `tcs ~/coding/track-codex-sessions` in cdn; installed fish
  expands tcs to `cd ~/coding/track-codex-sessions`. Inspect only; no cd executes.

- Action: In a fresh fish session, inspect `abbr --show | string match -- "abbr -a -- tbo *"` without running the expansion.
  Expected: `abbr -a -- tbo 'cd /mnt/usb-8tb/obs'`; the shortcut remains registered after refresh.

- Action: Run `fish --no-config -c 'source ~/.config/fish/key_abbr.fish; abbr --show | string match "abbr -a -- va *"'` after refresh.
  Expected: `abbr -a -- va 'cd ~/coding/twitch-grid'`. Repeating the absolute
  directory request previews a no-op. If chezmoi excludes the live catalog,
  reconcile only the reviewed catalog and regenerate shortcuts; preserve
  unrelated managed-file conflicts.

Live Codex usage: `$fish-alias cbn codex-time burn day`. To create the mapping,
invoke this as an actual request, inspect the reported source/section/conflicts,
then verify the refresh result. A changed mapping must produce a focused commit
and push to the configured upstream without another confirmation, unless local-only
delivery was requested. Missing upstream or rejected pushes retain the local commit
and report the blocker. Repeating it must produce a no-op without an empty commit
or publishing unrelated commits. Directory
example: `$fish-alias pj ~/coding/my-project/`. File example:
`$fish-alias re README.md` produces `re` as a nvim command; legacy file rows also use nvim under their existing `n`-prefixed names.


## Full-system Backup And Guarded Recovery

Run these checks from `/home/example/linux-config`. The automated and help checks
need no sudo and use disposable fixtures; they do not erase or mount host disks.
Actual source preflight, backup, resync and access repair require sudo. Follow
[the recovery guide](backup-pc-recovery.md) for supported mounts and the
separate disposable-VM boot acceptance check.

- Action: `python3 -B -m unittest discover -s tests -p 'test_backup_pc*.py'`
  Expected: All backup, progress and VM fixtures pass. Corrupt bundles, unsafe
  disks, changed identities and declined erase confirmation cause no disk writes.
  Live vanished files are accepted while permission/I/O errors remain fatal;
  generated artifacts are readable by the invoking sudo user without changing
  copied home metadata. Resource budgets and incomplete home resync are covered.
- Action: `python3 -B tests/test_backup_pc_vm.py`
  Expected: Disposable initialization stages the entrypoint and both helper
  files together. Dry-run creates nothing, device/symlink inputs are rejected,
  and the boot phase disconnects source, backup and live ISO. These assertions
  do not establish guest bootability or Secure Boot support.
- Action: `bash -n scripts/executable_backup-pc`
  Expected: Exit 0; the standalone Bash entrypoint parses without execution.
- Action: On the installed machine with a systemd-automounted ext4 backup drive,
  run `sudo ~/scripts/backup-pc backup --live --source-root / --destination /mnt/usb-8tb/sys-backup --dry-run`.
  Expected: Writable ext4 passes destination validation despite the autofs entry.
  Read-only ext4 reports read-only, ext4 and the mount point; unsupported
  filesystems remain rejected. No backup is created by dry-run.
- Action: Follow the [dated-bundle quickstart](backup-pc-quickstart.md) in a
  disposable live-USB/VM recovery environment: keep the complete bundle, mount
  its store read-only, choose a replacement whole disk by stable ID, and run
  restore with `--dry-run`.
  Expected: Bundle and home verification precede the target/layout preview;
  `Dry run complete; zero destructive operations` appears, with no disk writes.
  The original source and backup disks remain protected. A completed restore
  requires a separate confirmed erase and an isolated boot check. The
  [current stdin confirmation blocker](postmortem/2026-11-02-restore-confirmation-stdin.md)
  must be fixed before the erase/boot acceptance steps can succeed.
- Action: `./scripts/executable_backup-pc backup --help`
  Expected: Explicit `--live`, integer `--resource-percent` (default 75) and
  `--dry-run` are shown; no files change.
- Action: `./scripts/executable_backup-pc sync-home --help`
  Expected: Required bundle/source arguments and optional live/dry-run flags
  appear. Home-only sync preserves the existing system archive and does not
  publish an incomplete bundle as a complete recovery backup.
- Action: `./scripts/executable_backup-pc access --help`
  Expected: Scoped generated-artifact access repair accepts `--bundle` and
  optional `--user`; copied home ownership remains untouched.
- Action: `./scripts/executable_backup-pc excludes`
  Expected: Built-in exclusions print without sudo. Cache/runtime data are
  omitted, including Snap application revision/common .cache contents, while
  persistent application state remains eligible for backup.
- Action: `./scripts/backup-pc-vm-check --help`
  Expected: Init, backup, restore and boot phases are listed. For runtime
  acceptance, execute the guide’s workflow using only disposable virtual images,
  then record login/data/UUID results with the source and backup disconnected.


## Ubuntu 26.04 Upgrade

Run these from `/home/example/linux-config` or with the installed
`~/scripts/ubuntu-upgrade`. Automated, preflight, inventory, sources-save,
dry-run restore and postflight checks never need sudo and change no host files
when a disposable `--apt-root` is used. Real backup, system `sources restore`
and `do-release-upgrade` need sudo and the [upgrade runbook](ubuntu-upgrade.md).

- Action: `python3 -B -m unittest tests/test_ubuntu_upgrade.py`
  Expected: All preflight, backup, inventory, sources and postflight fixtures
  pass. Usage errors exit 2, not-ready and runtime failures exit 3, JSON parses,
  `--plain` output stays ASCII, and a failing postflight check never prints a
  traceback.
- Action: `~/scripts/ubuntu-upgrade preflight --stage backup --json --plain`
  Expected: Stdout is one JSON object with `command`, `stage`, `ready`,
  `release`, `problems` and `destination`. Exit 0 when ready; exit 3 lists
  blockers such as `stale FUSE mount: /mnt/pixel-9`, which clears after
  `fusermount3 -u /mnt/pixel-9`. No emoji, no writes.
- Action: `~/scripts/ubuntu-upgrade sources save --output /tmp/uu-sources-smoke`, then `~/scripts/ubuntu-upgrade sources restore --snapshot /tmp/uu-sources-smoke --apt-root /tmp/uu-sources-smoke-dst --dry-run --plain`
  Expected: Both exit 0 without sudo. Restore prints `would write` and
  `would skip ... (*nvidia*)` lines plus a diff, writes nothing into the
  disposable apt root, and never touches `/etc/apt`.
- Action: `~/scripts/ubuntu-upgrade backup` as a normal user
  Expected: Exit 3 with `sudo required: sudo ubuntu-upgrade backup`; no
  preflight run and no bundle is created. Running the command as root is the
  only form that starts `backup-pc`.
- Action: `~/scripts/ubuntu-upgrade postflight --plain` on the upgraded machine
  Expected: `release`, `nvidia`, `gdm3`, `i3`, `login_rescue`, `snap` and
  `sources` checks are listed. Exit 0 only when every check passes; before the
  upgrade it exits 3 on `release`, and any source still marked
  `disabled on upgrade` or `Enabled: no` appears for review.

## Example Client graphical VPS recovery

Run from the PC using the [project runbook](/home/example/coding/example-client-app/docs/graphical-vps-restore.md). This is independent of backup-pc and does not modify the production VPS.

- Action: Run `bash /home/example/coding/example-client-app/scripts/infra/graphical-vps.sh check`, then the documented sudo setup stage only for new USB rehearsal paths.
  Expected: Actionable prerequisite output, full original-image verification, new isolated VM disks/media and retained original backups. Open virt-manager through the normal-user open-proof stage.
- Action: Complete the marked guest's proof stage and the offline GNOME exchanges, using the documented PC/guest stages.
  Expected: Original UUID/files/configured database/local-service checks and a current-session complete report gate the separate desktop clone; signed same-release packages install without guest Internet. Record actual GNOME login/reboot screenshots.
- Action: Run the project status and finish stages after acceptance.
  Expected: Exact owned domain UUIDs/network none, normal shutdown and BACKING IMAGE UNCHANGED. Public TLS/external bots/production upgrades remain separate evidence.

## Sanitized repository migration

These checks inspect the replacement checkout and private recovery journal. Use the default state directory, or pass the same `--state-dir` used at cutover. No sudo is required. Run from `~/linux-config`.

### Preview and repeat execution

**Action:** Run `python3 scripts/executable_migrate-ai-cli-workflow --dry-run` after migration.

**Expected:** Verification succeeds and reports already migrated; no files change. Before migration the preview inventories paths and worktrees, validates local identity data, and performs no clone or cutover.

### Verify recovery and configuration

**Action:** Run `python3 scripts/executable_migrate-ai-cli-workflow --verify`, then inspect the private journal's accepted/quarantined path lists. Run a fresh fish shell's `refresh-config` and verify once more.

**Expected:** Origin/main/upstream identify the sanitized repository, chezmoi uses the active checkout, reviewed bytes and archived worktree content remain intact, and private Git/Codex settings are unchanged. Refresh applies reviewed files, shows elapsed progress, excludes scripts/externals/removals, and never copies live settings or adopts conflicts.

### Audit pending and historical content

**Action:** Run `./scripts/executable_audit-public-history --scope all`. The migration verifier independently scans pending file bytes using the sanitized auditor.

**Expected:** No historical or pending findings. This is a bounded scanner result, not proof that no possible secret exists.

### Recovery rehearsal

**Action:** Use disposable repositories and temporary HOME to run the migration integration tests before a live cutover. In a recovery situation, run the migration helper's `--rollback` with its recorded state directory.

**Expected:** Dirty nested/external worktrees survive; clone/render/apply failures preserve or restore the old checkout; interrupted recovery succeeds only when current state matches recorded before/intended states. Subsequent user edits cause refusal and remain untouched. The sanitized candidate remains privately recoverable after rollback.

### Rejected-transfer retry

**Action:** After a content-rejected attempt reports rollback, inspect only path/category diagnostics using `--details`, fix the reviewed source, and regenerate its source/destination hashes. Keep the old recovery directory and use a new `--state-dir` for retry, verification, and rollback.

**Expected:** Real credentials remain rejected; synthetic fixture source passes the same transfer guard used by apply. Logs name rejected paths without exposing values. The previous journal/candidate remain intact, and the new attempt never reuses a rolled-back state directory.

### Concurrent-change refusal

**Action:** Stop other sessions using the active checkout, then preview with `--dry-run --details` and an unused `--state-dir`. Keep every prior failed directory. Review category/count diagnostics if the preview or apply refuses.

**Expected:** Index stat-cache refresh alone does not trigger refusal. Changed HEAD, staged blobs/modes/flags, resolve-undo, working files or ignored entries remain protected. New failed-attempt journals keep the initial and differing fingerprints privately. No cutover or live writes occur after a preparation refusal. A successful preview cannot guarantee writers remain idle afterward.

### Migration preserves local integrations

Action: Run the reviewed migration, then verify existing Claude client settings, MCP declarations and the local Second Brain project contract.

Expected: Existing local integration files and project contracts retain their working bytes; public neutral defaults are retained only in source. Scripts, externals and removals remain excluded.

## Portable home storage offload

**Action:** Preview `scripts/executable_home-storage-offload --destination /mnt/storage` using your actual mounted destination. Inspect the estimate before adding `--apply`.

**Expected:** Preview changes no files. Apply checks mount identity, space and content verification, preserves original folders for recovery during moves, then cleans only the documented caches. No private mount path is assumed or stored in source.

## Notification source outlines

Use disposable data for helper checks; no sudo is required. Live previews can
play audio, so exercise them deliberately.

- Action: Run the configured notification preview from its source Kitty terminal or tmux pane, then exercise a real completion/question event.
  Expected: A verified source has an outline only during player playback; focus stays unchanged. Closing or unavailable outline support does not suppress audio.

- Action: Run `dot_config/i3blocks/scripts/executable_dnd` with no click event.
  Expected: Output shows red DND/queue markup or `Notis` using wallpaper color7
  (the same color as volume/date) without changing pause.

- Action: After applying the secondary-bar configuration and reloading i3,
  inspect the left monitor's bar, right-click its `Notis`/`DND` indicator twice,
  then left-click it twice.
  Expected: The indicator appears immediately left of volume, switches to DND when
  paused by right-click, and returns to `Notis` matching volume/date on left-click.
  Repeated clicks keep the selected state. External pause changes appear
  within two seconds; restore the original pause state after checking.

- Action: Right-click the notification block to enable DND. Note the existing
  `dunstctl count waiting`, then send two distinct `notify-send` test notifications.
  Left-click the block to enable notifications after checking the queue.
  Expected: No test popup appears while paused; waiting count increases by two
  and the bar shows `DND (N)` within two seconds. On resume, both test popups
  are delivered and the block returns to `Notis`. Restore the original pause state.

## Metaprompt terminal handoff

Use disposable data for helper checks; no sudo is required. Live previews can
play audio, so exercise them deliberately.

- Action: Invoke Metaprompt & Run with a small supplied task in a disposable workspace, and inspect its existing-thread terminal handoff.
  Expected: The local depth pass respects accepted scope. One execution UUID is created, the matching Kitty instance opens or reuses its tab, and failed navigation preserves that UUID.

## Neovim clipboard startup

Use disposable data for helper checks; no sudo is required. Live previews can
play audio, so exercise them deliberately.

- Action: Start Neovim normally on X11 with xclip installed and no explicit clipboard provider; repeat with an explicit provider or Wayland session.
  Expected: Neovim 0.11.1 or newer selects xclip without a synchronous xsel clipboard read; explicit and Wayland providers keep their normal selection.

## Context Mode retrieval

Use disposable data for helper checks; no sudo is required. Live previews can
play audio, so exercise them deliberately.

- Action: Run the Context Mode demo from the repository root with --case index, --case search and --case empty after the pinned package is installed.
  Expected: Disposable MCP state reports index/stats, matching retrieval and no-result behavior respectively. Existing client configuration is unchanged.

## Code-review graph checks

Use disposable data for helper checks; no sudo is required. Live previews can
play audio, so exercise them deliberately.

- Action: Run the code-review-graph smoke helper in --mode cli and --mode mcp with an existing reviewed binary.
  Expected: CLI caller/incremental checks pass; MCP exposes exactly four query tools and leaves an unbuilt graph unbuilt.

## Public benchmark evidence boundary

**Action:** In a disposable repository using this checkout's `.gitignore`, create a raw JSON file under each benchmark `runs/` root and an aggregate report outside those roots; run normal `git add .`.

**Expected:** Both raw files remain ignored; the aggregate report is eligible for staging. Actual run directories, request/response traces and raw ledgers remain private.

**Action:** In a disposable Git repository, commit JSON containing an installation or session UUID, including nested serialized JSON, then remove it and run `executable_audit-public-history --repo <fixture> --scope all --plain`.

**Expected:** The auditor reports `runtime_identifier` without printing values and exits 1. Removing the latest file alone does not clear its historical finding. Use synthetic fixture values only.

### Media conveyor screensaver

- Action: On the NVIDIA desktop, run a 20-second preview from a test folder with one known-compatible 4K H.264 or HEVC clip. Watch all three cards and check decoder utilization in a second terminal with `nvidia-smi dmon -s u`.
  Expected: The clip plays on all three screens with decoder activity while the cards loop and move. Repeat on a machine without NVDEC to check software playback.
- Action: Run `~/scripts/media-screensaver preview --media DIR --seconds 14 --video-only` from a mixed library, then repeat with a photo-only folder.
  Expected: Only videos enter the conveyor, including after it advances. A photo-only folder reports that it has no supported videos and exits before opening a window.
- Action: Run the same mixed-library preview without `--video-only`.
  Expected: One video and two photos fill the screens at launch and after the slide settles. Include a 4K clip and check motion both while its card is stationary on the 4K monitor and while it crosses onto that monitor. The photos stay visible and the video keeps its aspect ratio.

- Action: In fish, type `ssd`, then Space, append `0.01`, inspect the expansion and cancel without Enter. Then dismiss any preview, deliberately execute the shortcut and leave keyboard/mouse untouched for 36 seconds. Repeat with a new delay; restore daily scheduling with `sofs` afterward.
  Expected: Expansion is `~/linux-config/scripts/executable_setup-screensaver-timer --delay-hours 0.01`. Displays turn off, then wake for scheduled playback after 36 seconds; repeated scheduling resets the full delay. The one-shot replaces 10 AM scheduling and does not survive reboot. Input can wake displays early; locked sessions suppress playback. `sofs` blanks until the next 10 AM launch and restores daily 10 AM scheduling.
- Action: Run the timer installer with `--delay-hours 0`, `--delay-hours -1`, `--delay-hours nan`, or no value after `--delay-hours`.
  Expected: Each invalid invocation exits 2 before systemctl, file writes or display changes; the existing schedule remains intact.


- Action: Update with `./scripts/executable_media-screensaver install`, then run `./scripts/executable_setup-screensaver-timer` twice from an X11 desktop terminal; inspect `systemctl --user list-timers --all media-screensaver-daily.timer`.
  Expected: Both installs succeed without sudo, the timer is active with the next local 10:00 AM trigger, and the existing idle service is unchanged. Enabling after 10:00 AM does not catch up an inactive timer; suspend across 10:00 AM may launch on resume. Missing/outdated launcher or missing DISPLAY produces an actionable error.
- Action: Start `media-screensaver-daily.service` from the unlocked desktop, dismiss with physical input; repeat while locked and while browser bridge coverage is unavailable. Disable with `./scripts/executable_setup-screensaver-timer --disable`.
  Expected: Displays power on and idle monitoring resumes before allowed playback starts without a five-minute wait; input dismisses it. Locked/uncertain-lock sessions skip playback; missing browser coverage leaves scheduled playback visible, while idle automatic activation stays suppressed. Disabling removes future daily triggers and leaves running playback alone.
- Action: Start the daily service with the browser bridge unavailable and leave the desktop untouched beyond the configured screen blanking/DPMS timeout; then dismiss with physical input and inspect `xset q`.
  Expected: Scheduled playback clears an already blanked X11 screen and stays visible past that timeout; dismissal releases inhibition and the original timeout/DPMS settings are unchanged. A locked session still skips playback.
- Action: Run `~/linux-config/scripts/executable_setup-screensaver-timer --test` in the X11 desktop; do not touch input for ten seconds, then dismiss playback. Repeat and press Ctrl+C during the wait.
  Expected: Displays turn off, wake ten seconds later and show manual preview without changing the daily timer. Ctrl+C during the wait wakes displays and exits without preview.
- Action: Dismiss manual previews, type `sofs`, then Space, and verify it expands to the installer with `--black-until-10` before pressing Enter in fish before 10 AM; leave the desktop untouched until 10 AM. Repeat after 10 AM when the next-day wait is acceptable.
  Expected: The daily timer is armed before idle/daily playback stops and displays power off. At the next local 10 AM displays wake, idle monitoring resumes and scheduled playback starts when unlocked even without browser coverage. Input can wake displays early; suspend can delay the timer. The command does not power off the computer or enforce a blackout through input.

- Action: Run `~/scripts/media-screensaver orient` (or add `--media DIR`) and choose a video; move the mouse and use the keyboard inside the review window.
  Expected: The chooser starts in the selected library, playback loops muted, rotation and Save/Cancel controls stay visible, and ordinary input does not dismiss review.
- Action: Open `~/scripts/media-screensaver orient --file '/absolute/path/problem.mov'`, rotate left/right until upright, save and reopen; reset with Use metadata and save. Repeat a change using Cancel and window close.
  Expected: Left/right describe the displayed picture, two clicks turn it 180°, saved corrections survive reopening, Use metadata removes them when saved, and Cancel/close preserve the previous saved value. Originals have unchanged hashes. Space-containing paths work.
- Action: Preview a small directory with that corrected video for 35 seconds without physical input; include already-upright portrait/landscape clips, missing-metadata and rotated-metadata clips. Replace a disposable corrected file and reopen review; separately back up the private orientation JSON, make it malformed, and try review/save before restoring the backup.
  Expected: Metadata plus additional correction stays upright across all slots and loops, with preserved aspect ratio and black bars. Changed files ignore stale corrections. Malformed JSON warns, playback remains available, Save fails visibly without replacing data, and Cancel releases playback.

- Action: After refreshing and reloading i3, press left Alt (keycode 64)+Shift+S and release the keys; repeat with Super+Shift+S; wait without moving the mouse, then move it.
  Expected: Releasing the shortcut starts the Hevin preview without opening a terminal; subsequent physical input dismisses it. Super+S still opens Spotify and Alt+S still selects stacking layout.

- Action: Load the generated fish abbreviations, type `ss` and press Space to inspect its expansion, then press Enter on the unlocked desktop and dismiss playback with physical input.
  Expected: It expands to `~/scripts/media-screensaver preview --media /mnt/usb-8tb/hevin` and immediately starts media playback from the mounted library. `sofs`, `sofss`, `ssd`, and `ssof` keep their existing mappings.

- Action: Update the installed launcher, run `ssof` in fish and check `~/scripts/media-screensaver status --plain`. Play moving video on the middle 4K display for five minutes without input, then pause it and wait five quiet minutes while i3 bar widgets update. Move the mouse, then run `~/scripts/media-screensaver idle-playback`.
  Expected: Status shows `Idle mode: blank displays`. Video keeps the displays awake. Five quiet minutes black out all displays without starting the conveyor, and mouse input wakes them. Restoring idle playback selects `Idle mode: play media`.

- Action: Install the screensaver and start its idle service without a Chrome extension. Run `~/scripts/media-screensaver status`, leave the middle 4K desktop static, and allow the i3 bar clock/music/network widgets to update for five minutes without input.
  Expected: Status reports local screen quiet time and i3 bar exclusion. Bar-only updates do not reset it; five minutes without input or non-bar motion starts playback. No screenshots are written or uploaded and Chrome coverage is not required.
- Action: Play fullscreen YouTube with visible movement on the middle 4K screen for over five minutes, then pause with controls hidden. Repeat with video confined to a side monitor. Move/type to dismiss playback, then wait again.
  Expected: Non-bar 4K movement restarts the quiet interval; side-only movement does not. Five quiet minutes after pausing permit playback when physical input is also idle. Playback does not dismiss itself from its own animation. Input dismisses it and starts a fresh quiet interval. Even a single captured non-bar pixel change resets the timer. Identical frames or motion confined between samples can leave the quiet timer running.
- Action: Change i3 bar position/visibility or monitor geometry, or make X11 capture unavailable in a disposable fixture.
  Expected: Actual visible bar geometry is remasked and the quiet interval restarts. Capture errors suppress activation until capture recovers and a complete quiet interval elapses. Locking still suppresses playback.
- Action: Record `xrandr --listmonitors`, run `~/scripts/media-screensaver demo --report /tmp/conveyor-demo.jsonl` with a fresh report path, and watch item #1 for 35 seconds without touching keyboard/mouse.
  Expected: All three screens have media at launch. Item #1 travels left → middle → right → exit on successive ten-second advances with 750ms slides, letterboxing stays black, and report playback timestamps continue across moves. After exit there are no child players and monitor geometry matches the original.
- Action: Launch `~/scripts/media-screensaver preview` twice with a multi-file photo/video library, then preview a directory containing just one disposable image or video.
  Expected: Each launch selects random media for all three outputs without a twenty-second fill delay; adjacent selections differ when possible, while a one-file library fills all outputs with that file. A repeat across launches is valid random selection. No persistent black rectangle obscures a picture; intended aspect-ratio bars remain black.
- Action: Preview a small library containing portrait photos, HEIC, one-second clips, a longer video and a corrupt file; repeat with `--media /nonexistent/synthetic-media`.
  Expected: Portrait/HEIC images fit without cropping, short videos loop, long videos stop on exit, corrupt items are skipped without stopping other cards, and the missing directory reports an actionable error. Originals are unchanged.
- Action: In a covered active Chrome tab, play a visible video on the middle output, move it to each side, pause/resume, enter fullscreen, and repeat with a second window, an iframe player, a background tab, and audio-only playback.
  Expected: Visible motion on the middle 4K output blocks automatic activation; pausing it begins a fresh five-minute quiet interval. Side-only movement and audio do not block. The optional browser gate affects only manual previews; automatic playback stops on physical input or session-lock policy.
- Action: Start `~/scripts/media-screensaver service`, confirm `systemctl --user status media-screensaver.service` is active, leave the desktop untouched for five minutes, then move the mouse/type; repeat with Chrome detection disabled and while the session locks/suspends normally.
  Expected: The unit runs the idle daemon and is started on subsequent i3 logins. Five minutes of both physical inactivity and non-bar 4K screen quiet permits activation; activity dismisses and releases all pipelines. Missing/stale browser coverage does not block activation. Existing lock, suspend and display settings remain intact.
- Action: In a disposable Xvfb session, set X11 blanking to one second, start the idle daemon while motion remains in its quiet wait, wait past that timeout, then stop the daemon and wait again. On the real desktop, leave it untouched until Hevin playback and past the configured blanking timeout; dismiss with input. Also verify `ssd HOURS` deliberately powers displays off after stopping idle monitoring.
  Expected: The service prevents competing automatic blanking during quiet waiting and Hevin playback, clears an existing server blank on start and restores automatic blanking when it exits without rewriting configured timeouts. Hevin uses `/mnt/linux-files-3/hevin`; explicit screen-off/lock/suspend remain available.
- Action: With the idle service active, run `systemctl --user kill --signal=TERM --kill-whom=main media-screensaver.service`, wait six seconds, and inspect its status and journal; then stop it with `systemctl --user stop media-screensaver.service` and start it again with `~/scripts/media-screensaver service`.
  Expected: Termination is followed by a new daemon PID after five seconds and a fresh idle clock; deliberate stop leaves the service inactive and releases any owned preview. Starting again succeeds without duplicate monitors.

### Notification speech volume

- Action: Run `~/scripts/codex-notification-sound speech-volume 75`, then run it again without the number.
  Expected: Both report `Speech volume: 75%`; the value persists for future speech. Browser/system and intro-clip volume remain unchanged.
- Action: Run `~/scripts/codex-notification-sound speech-volume 101`, then query the value.
  Expected: Clear 0–100 validation error, exit2; previous volume remains75.

### Discord channel and DM notification speech

Apply the helper and Dunst rule using the notification guide, restart Dunst once,
and enable `discord-speech`. No sudo. The probes are synthetic and play local audio.

- Action: Run `~/scripts/codex-notification-sound status --plain`.
  Expected: Discord speech enabled, Ryan ready; existing Codex speech/clip state unchanged.
- Action: Run `~/scripts/codex-notification-sound smoke discord`.
  Expected: Normal popup `(A) Alex (#normie, Active)` / `hai`; Ryan says `(A) Alex says hai` with no intro clip.
- Action: Run `~/scripts/codex-notification-sound smoke discord-unicode`.
  Expected: Normal Unicode-channel popup; Ryan says `Alex says hello`, without channel/server text.
- Action: Run `notify-send --app-name=vesktop 'ビットコイン・スタッカー (#work, Server)' 'hello'`, then repeat with body `https://example.org`.
  Expected: Popup retains the Japanese sender name; Ryan says `bitcoin says hello` and `bitcoin sends link`, respectively.
- Action: Run `~/scripts/codex-notification-sound smoke discord-dm`.
  Expected: Synthetic Vesktop popup `Alex` / `hello from a direct message`; Ryan says `Alex says hello from a direct message` with one WAV and no intro clip.
- Action: Run `~/scripts/codex-notification-sound smoke discord-isolates`.
  Expected: Unicode channel popup with invisible direction isolates; Ryan says only `Alex says hello` exactly once, without channel/server text or an intro clip. The fixture uses Vesktop identity to catch overlapping rules. While watching a stream, speech should sit below it at the default 75% software volume; browser/system volume stays unchanged.
- Action: Run `~/scripts/codex-notification-sound smoke discord-saucybot`.
  Expected: Popup contains tweet fixture text and a URL; Ryan says only `SaucyBot sends tweet` exactly once, without contents, URL or intro clip.
- Action: Run `~/scripts/codex-notification-sound smoke discord-links`.
  Expected: Ryan says only `Alex sends link`; neither surrounding prose nor URL is spoken.
- Action: Run `~/scripts/codex-notification-sound smoke discord-link-only`.
  Expected: Popup appears; Ryan says only `Alex sends link`, with no intro clip.
- Action: Run `~/scripts/codex-notification-sound smoke discord-twitter-cap-bot`.
  Expected: Popup appears with no speech or intro clip. Twitter Cap Bot sender matching ignores case and covers channels and DMs.
- Action: Run `~/scripts/codex-notification-sound smoke discord-unrelated`.
  Expected: Normal `Voice: listening` popup with body `nerd-dictation is ready`; no speech.
- Action: Disable `discord-speech`, repeat a matching probe, then enable it again. Check status before and after.
  Expected: Matching popup is silent while disabled; Codex speech and selected clip remain unchanged.
- Action: Receive a real Discord channel notification without sending a message for this test.
  Expected: If its complete title matches, hear sender says message once, with normal popup behavior. Sender-only Vesktop DMs speak sender says message; unknown-app sender-only notifications remain silent. Client-muted messages never reaching Dunst remain silent. Record subjective listening separately.

## Kitty font shortcuts

- **Action:** Focus Kitty and press Ctrl+Alt+Up, then Ctrl+Alt+Down.
  **Expected:** Font size increases/decreases by one point across that Kitty instance;
  Redshift temperature stays unchanged. Outside Kitty, these keys do not adjust Redshift.

- **Action:** Focus a Kitty window and press Ctrl+Shift+Up/Down, Ctrl++/Ctrl+-
  and Ctrl+= (Ctrl++ is Ctrl+Shift+= on a US keyboard).
  **Expected:** Each press increases/decreases its font by one point; other OS
  windows keep their size.
- **Action:** Press Ctrl+Super++ to enable i3 gaps, then Ctrl+Shift+0 to remove them.
  **Expected:** Gaps change as before; Ctrl++ remains available to Kitty.

## Kitty monitor font sizing

- **Action:** Open new default and Ctrl+Return terminals on the current output;
  run `~/scripts/kitty-monitor-font status`.
  **Expected:** Both use baseline19pt: main19pt, left14.12pt, right11.31pt.
  Existing terminal zoom and placements remain unchanged. A new tmux window
  inherits its containing Kitty font size.
- **Action:** When convenient, explicitly launch12pt and19pt fixtures. Move
  each window and its whole workspace to
  DVI-D-0, HDMI-0 and DP-2; repeat three times with another terminal unfocused.
  **Expected:** Left targets are8.92/14.12pt, right7.14/11.31pt, main12/19pt
  within Kitty rounding. Returning to main restores exact baselines; independent
  windows/instances are unaffected. Compare physical letter height visually.
- **Action:** Zoom a side terminal, return to DP-2, launch a new side terminal,
  and restart `kitty-monitor-font.service` while a terminal is scaled. Inspect
  helper status after two seconds and move back to DP-2.
  **Expected:** Zoom becomes the updated baseline; new terminals use their actual
  launcher size; service restart causes no second shrink. Unknown outputs and
  missing sockets are skipped; service heartbeat reports unavailable sockets.
- **Action:** Run `~/scripts/kitty-monitor-font-smoke --plain`.
  **Expected:** Disposable Xvfb/Kitty checks end in PASS for both baselines,
  round trips, restart, zoom, restore and unfocused/cross-instance isolation.
  Existing desktop windows stay untouched; this does not accept physical sizing.
- **Action:** For rollback, remove the new i3 autostart line, refresh/reload i3,
  then run `~/scripts/kitty-monitor-font restore` while Kitty remains running.
  **Expected:** Service stops and tracked windows regain main baselines; no
  global DPI, remote-control restrictions or launcher settings change.

## DND automatic speech

Verify pause behavior through the notification block and a real Codex event;
restore the original DND state afterward. No sudo is needed.

- Action: Right-click `Notis` to enable DND, then complete a Codex task or submit
  a question that normally speaks. Run `~/scripts/codex-notification-sound preview --speech-only --title "DND preview"` deliberately while paused.
  Expected: Automatic intro/TTS stays silent; the explicit preview speaks.
  A phrase already playing when paused may finish, but later stages stay silent.
- Action: Middle-click the notification block from both Notis and DND, then
  trigger normal Codex/Grok notifications and run
  `~/scripts/codex-notification-sound smoke discord-dm --plain`. Wait for another
  bar refresh.
  Expected: The block shows `🔇Silent`; popups display but automatic clips and
  speech stay silent. Explicit previews still play. The mode survives refreshes
  without changing clip, speech or volume settings.
- Action: With Discord's built-in **New Message** sound off and `discord-speech`
  enabled, receive a real Discord message while the client is in the background.
  Compare a new message in Silent with one in Notis, then restore your original
  mode.
  Expected: The popup appears in both modes. Silent has no chime or speech.
  Matching messages in Notis speak once. The synthetic probe above tests only
  the shared notification player.
- Action: Left-click `DND` or `Silent`, then trigger a new normal Codex completion/question.
  Expected: New automatic audio plays normally. Suppressed hook events do not
  replay; Dunst's queued popups retain their existing resume behavior.

- Action: With Codex speech enabled, run `~/scripts/codex-notification-sound smoke tagged`.
  Expected: A synthetic Codex popup without TTS. With DND on it stays queued
  until resumed; this exercises Dunst delivery without invoking a Codex event hook.

## Approved skill intake and staged size gate

- Action: Run `python3 -B dot_agents/skills/grok-cli-handoff/scripts/smoke.py --plain`.
  Expected: Disposable clear/STOP/wrong-branch scenarios report the documented
  exit statuses; no live job starts and no real checkout changes.
- Action: Run `python3 -B scripts/smoke_file_size_guard.py --plain`.
  Expected: All disposable block/allow, partial-stage and preserved privacy-hook
  scenarios pass without installing a hook in the real repository.
- Action: Run `python3 scripts/file_size_guard.py --plain` before committing.
  Expected: The actual staged candidate passes; a growing authored file over its
  permitted size is refused with an actionable split recommendation.
- Action: Run the intake trigger corpus and vetted-inventory checks.
  Expected: All29 retained local names have frozen routing cases; ai-ux-deslop remains DENY pending Kevin's decision under the no-delete rule; exact-set accuracy is
  at least the original intake proposal baseline, and no inventory drift remains.
  These are lexical proxy checks; live provider, CLI-package and UI execution
  require their separately documented setup.

## Concerts directory shortcut

- **Action:** In Fish, load `~/.config/fish/key_abbr.fish`, type `cnc`, and press Space without executing the expansion.
- **Expected:** The input expands to `cd /mnt/usb-8tb/concerts`; existing mappings remain available. The mount must be available before navigating.

## Refresh local drift

Preserve local managed-file edits before applying repo changes.

- Action: Modify a disposable managed non-template file locally, then run refresh-config.
  Expected: Local contents are copied to source, apply succeeds and shortcuts reload. Templates and ignored settings remain intact. Repeated identical template conflicts stop with a private log instead of looping forever.

## Wallpaper contrast behind i3bars

- Action: After refresh-config and one i3 reload, press Alt+R, then Alt+L, and inspect each monitor with dark and light wallpapers.
  Expected: Each bar darkens the wallpaper directly behind its text with 80% black; the rest of the wallpaper remains unchanged. Workspace accents and status controls retain their colors and behavior. `i3-msg -t get_bar_config bar-0` (also bar-1 and bar-2) reports background `#000000cc`. The migration-preserved live i3 config needs the same narrow `$bar_trans` change.

## Session context comparison artifact

- Action: Read benchmarks/trim/CONTEXT-DIFF.md alongside its JSON twin.
  Expected: AGENTS+description context is separate from on-demand body inventory;
  all68canonical skill identities have before/after catalog flags and byte/token
  counts, with39before-only and7after-only. Real counts name o200k_base and
  explicitly exclude observed session/provider usage.
- Action: Compare the two context tables in COMPARISON.md and OVERNIGHT-REPORT.md.
  Expected: Both are verbatim copies of CONTEXT-DIFF.md; the report and PR3 link
  the complete artifact and its measurement limits.

## Desktop application settings

- Action: After refreshing configuration, open Vesktop settings and a normal chat.
  Expected: The brighter wallpaper, translucent panels and Hack message font are visible; ExpressionManager is enabled. Confirm message text remains readable. This is a manual desktop check.
- Action: Inspect the installed MIME associations and open an HTTPS link in the desktop.
  Expected: HTML, HTTP and HTTPS defaults resolve to Google Chrome. The permission-marked chezmoi source `dot_config/private_mimeapps.list` installs the existing associations with private file permissions.
- Action: Edit an ordinary managed file directly under HOME, then run refresh-config in an isolated source/destination fixture. Repeat with both the repo source and local file edited, then with a changed rendered template.
  Expected: The local ordinary-file contents reach the repo before apply; the prior repo contents remain in the printed private local.*/source backup, including concurrent repo edits. The local version takes priority and remains unchanged after apply. Local template edits stop with a merge message, preserving both rendered edits and template placeholders; ignored secrets and machine-local settings remain excluded. Source-only changes continue to apply normally. Real installed-chezmoi coverage is in tests/test_refresh_config_function.sh.
- Action: In an isolated chezmoi fixture, create byte-identical `dot_config/mimeapps.list` and `dot_config/private_mimeapps.list`, then run refresh-config. Repeat with differing contents and with a symlink.
  Expected: Identical ordinary duplicates move into the printed private XDG state backup and the private source stays authoritative; refresh continues. Differing contents and symlinks stop before apply, preserving both sources and reporting an actionable message. Normal refresh and CLI_PLAIN=1 retain existing behavior. Automated fixture coverage: tests/test_refresh_config_function.sh. Do not manufacture conflicts in the live source tree for this check.

## Persistent mpv play counts

**Action:** From the repository, run `python3 scripts/executable_mpv-count --count /path/to/video.mp4`, then open the file with ordinary `mpv --loop-file=inf /path/to/video.mp4`. Let it replay twice, pause/resume and seek, then quit with q. Query `--count` again and relaunch. Use `--plain` to check ASCII output.

**Expected:** Each started play adds one, including each automatic replay; pause/resume and ordinary seeks outside the wrap-detection window add none; a manual rewind inside that window may count as a loop. Counts persist after quitting and are independent per resolved file path. The automatic hook preserves the supplied player settings; cgc retains hardware decode auto, fast profile and 1920x1080 scaling. A partial started play counts; playlist reloads may introduce a brief gap. Missing playback files produce an error without adding a play.

**Action:** Run `python3 scripts/executable_mpv-count --top`, then repeat with `--plain --top`.

**Expected:** A text ranking lists played filenames from highest total to lowest, with aligned counts and medals for the first three. Equal counts sort by full path; zero-count files are omitted. ASCII mode uses numbered ranks without decorative emojis. Empty history shows an explanatory message. Listing starts no player and changes no saved totals.

**Action:** In a fresh interactive fish, inspect `abbr --show | string match -- "*cgc*"`, then type cgc followed by Space without pressing Enter.

**Expected:** The abbreviation expands to the absolute mpv-count wrapper command and configured concert clip from any directory; cg is unchanged. Inspecting or expanding the abbreviation starts no playback.

**Action:** Reopen a clip with ordinary mpv after configuration refresh, then try cgc separately. Query the saved total before and after each.

**Expected:** New ordinary sessions auto-load play-count.lua and save each initial local-file load plus detected native loop wraps. The wrapper adds one per playlist playback without double-counting from the hook. Existing sessions need reopening; network URLs and sessions with auto-loading disabled do not record automatically. See [counting limits](mpv-play-counts.md#counting-and-limits).

## Lavish feedback to the generating conversation

- Action: Run `scripts/executable_lavish-connection-test` without arguments and
  do not enter IDs or click Send/End.
  Expected: A normal configured Codex creator opens its preset dark page in
  Chrome, answers a fresh nonce, receives the automatic edit through Lavish SDK
  queue+send, changes the heading to Connection verified and confirms its own
  session ID in chat. Terminal/chat show the expected result; EDIT TEST PASS and
  TEST COMPLETE occur only after actual page, receipt, reply and resumed-listener
  checks. Owned page/processes close and the command returns exit status 0.
  Unrelated editors remain untouched; progress shows stages/elapsed time.
- Action: Repeat with --plain, and exercise a fake/failed creator or nonresponding
  edit in the focused regression suite. Ctrl-C may cancel a real run early.
  Expected: ASCII output in plain mode; startup, nonce and edit phases are bounded.
  Missing/wrong replies, missing edits or non-resumed listener fail with a clear
  nonzero result and clean up only owned resources. No indefinite manual wait.

- Action: From the host where Lavish runs, execute the reusable
  `scripts/executable_lavish-connection-test` with the page URL and
  `--expect-thread` set to the generating conversation's `CODEX_THREAD_ID`.
  Expected: One labeled nonce challenge is added to the chat. The actual listening
  agent reads its own session ID and returns the exact acknowledgement. The
  checker exits 0 only after the challenge is delivered and the fresh reply
  matches the expected session; it never opens a competing poll.
- Action: Repeat while no listener is active, or supply a different expected
  conversation ID. Use `--timeout` to bound a nonresponding listener and `--plain`
  when ASCII output is needed.
  Expected: Disconnected sessions fail before submitting a challenge. A different
  agent, stale reply, undelivered message, ended session, unreachable server,
  malformed state, or missing timely reply cannot produce a pass. The checker
  prints ongoing elapsed progress while waiting. A timed-out challenge may still
  be delivered later; the checker does not delete feedback or stop the listener.

- Action: In the Codex conversation that created a Lavish artifact, run its
  foreground `lavish-axi poll` with an identifying `--owner` label. In the open
  review page, send a short question using **Send to Agent**.
  Expected: The no-listener warning clears while the poll is active; the exact
  question returns to that generating conversation, which answers via
  `lavish-axi poll --agent-reply` and resumes listening. A listener label alone
  does not route messages to a Codex thread.
- Action: Send an edit request, inspect the refreshed artifact, then choose
  **Send & End** when finished.
  Expected: The requested edit appears, the agent posts its reply, final feedback
  arrives once, and the session ends without being reopened automatically.
- Action: End the generating Codex turn or stop its foreground poll, then inspect
  the page.
  Expected: The page reports that no agent is listening. Resume polling in the
  original conversation before expecting replies; the installed CLI does not
  automatically resume a saved Codex conversation.

## BTW file shortcut

Inspect or expand the installed abbreviation without opening the notes file. No sudo is needed.

- Action: After refresh, run `python3 scripts/executable_check-fish-abbr btw 'nvim ~/coding/btw.md'`.
  Expected: PASS for installed syntax and exact interactive Space expansion; the command is cleared without launching the editor.
- Action: In an existing fish shell, source `~/.config/fish/key_abbr.fish`, type `btw` and Space, inspect the expansion, then cancel with Ctrl+C.
  Expected: `nvim ~/coding/btw.md`; the requested name stays `btw`; legacy `nbtw` also opens in nvim.

- Action: After refreshing the generator, run the disposable `python3 scripts/executable_check-fish-abbr` trial and check `python3 scripts/executable_check-fish-abbr nbtw 'nvim ~/coding/btw.md'`.
  Expected: Installed syntax and real interactive expansion pass without execution; the temporary trial is removed. File mappings use nvim even when EDITOR selects another editor.

## Lavish single-screen review demonstration

- Action: Open `.lavish/lavish-power-demo/index.html` through Lavish in Google Chrome at a 1980×1080 CSS viewport and 100% zoom. Keep Conversation visible; toggle **Before review** and **After revision**.
  Expected: The main story,300px workflow, request-path comparison and real-chat cues fit the available1620×1024 artifact pane without page scrolling. The54px headline and larger labels remain readable in a downscaled preview; use `.lavish/lavish-power-demo/discord-twitter-preview.png` as the social-image evidence. The initial cache-hit path skips permission; the revised path checks permission before cache access. The risk title, description, SVG accessible description, and pressed state update together.
- Action: Use Tab and Shift+Tab to reach the two comparison buttons and **Queue an anchored question**, activating with Enter. Review the queued card without sending; remove that test card afterward.
  Expected: Focus remains visible. Local comparisons do not queue messages. The explicit queue button creates one real review question anchored to `#risk-target`; **Send to Agent** remains a separate action. Verify the live page's nonce handshake with the existing URL-mode connection check above before claiming delivery.
- Action: Open the saved `portable.html` directly, change comparison state, and activate the queue button. At 390×844, scroll each diagram horizontally.
  Expected: Diagrams and comparison work without a server or external assets. The queue button explains that Lavish is needed for connected feedback. Narrow pages scroll vertically and diagrams scroll inside their own containers; the page has no horizontal overflow. Reduced-motion preference leaves the presentation static. Use `plans/lavish-power-demo.md` for measured evidence and the exact saved prompt.

## Weekly idle-only Lavish updates

- Action: From a normal host terminal run `scripts/executable_setup-lavish-update-timer --check`, then --enable.
  Expected: Unit validation succeeds before installation; only the Lavish units and captured Node PATH drop-in are installed. Timer shows Sunday05:00 local plus randomized delay, and missed runs persist until next login. No sudo or broad dotfile apply.
- Action: While a review/server/poll is running, start lavish-update.service and read its journal.
  Expected: Deferred message, no package updater launched, review left untouched. When all Lavish processes are stopped, a service start invokes only lavish-axi update; upstream failure is nonzero and progress continues while waiting.
- Action: Run setup --disable and inspect the timer.
  Expected: Future timer activation is disabled; unrelated units are unaffected and current package installs are allowed to finish. Plain mode prints ASCII; --details exposes upstream diagnostics only when requested.

### Vesktop wallpaper shading

- Action: Reload Vesktop with Ctrl+R; open Settings → Vencord → Themes.
  Expected: Only ClearVision is enabled. The existing wallpaper, orange accents and Hack font remain; chat and member list have a dark overlay.
- Action: Switch between Discord dark appearances, open a popout and return to chat.
  Expected: Shading remains readable and popouts retain dark backgrounds.
- Action: Quit Vesktop from its tray menu, then launch it again with network access.
  Expected: ClearVision loads and the dark overlay returns. Remote stylesheet loading can briefly show default styling; persistent grey styling requires checking the official CSS imports/network.

## Cure concert abbreviation

- Action: After refresh, run `python3 scripts/executable_check-fish-abbr cure 'mpv --loop-file=inf --hwdec=auto --profile=fast --vf=scale=1920:1080 /mnt/usb-8tb/concerts/olivia-rodrigo/PXL_20261028_013607638_the-cure.mp4'` from the checkout.
  Expected: Installed syntax and interactive Space expansion pass without playback. In an existing fish terminal, source `~/.config/fish/key_abbr.fish`, type `cure` then Space and cancel with Ctrl+C; the full requested command appears. Playback requires the mounted media file and is a separate user action.

## Daily Matt Pocock plugin updates

- Action: Run `scripts/executable_setup-mattpocock-update-timer --check`, then `--enable` from a normal terminal with Codex available.
  Expected: Generated units validate before installation; only the two named user units are installed. Timer is enabled for 09:00 local plus up to 15 minutes jitter with Persistent=true. No sudo. The installer refuses unmanaged unit collisions.
- Action: Inspect `systemctl --user list-timers mattpocock-update.timer`; after the first scheduled run, inspect `journalctl --user -u mattpocock-update.service`.
  Expected: Next activation is listed. Update refreshes only mattpocock before installing mattpocock-skills@mattpocock, emits periodic elapsed progress, and stops on refresh failure. Missed activations catch up after login. Plugin cache edits may be replaced; keep global handoff policy separately.
- Action: Run the installer with `--disable`.
  Expected: Future activations stop; installed files and any already-running update remain. No unrelated timers change.

## Night manual actions and morning handoff

- Action: In a disposable task simulation, give night a hosted check requiring
  human MFA, a UI acceptance check, and independent local implementation/docs.
  Then simulate a push-auth failure and three failures of the same remote check.
  Expected: The private `NIGHT_NOTE.md` records manual needs at preflight and
  discovery with stable IDs, evidence, exact action/location, prerequisites,
  dependency/priority, success check and resume step. Local work continues;
  MFA is not retried, the capped check stops, and fixtures never prove live checks.
- Action: Resume from the note with eight open manual actions and six decision
  questions; invoke morning. Resolve one action with evidence, leave another
  behind a workaround, and simulate a restart.
  Expected: All eight actions appear before at most five decision questions;
  actions are dependency ordered and suspected needs are labelled. Only the
  verified action is checked off; the workaround's outstanding validation stays
  open, with stable IDs preserved across restart. Push/merge remains explicit.
- Action: Simulate a task with no human dependencies, then one where every
  remaining scoped action needs human input.
  Expected: The first writes "None" under manual actions. The second saves the
  complete checklist, reports blocked plus its note path/open count/first step,
  and stops without busywork or claiming the task is complete.

- Action: Request a normal commit or push, then explicitly invoke `$readme`.
  Expected: Normal delivery does not invoke README sync; the explicit request audits README coverage and hierarchy. Second Brain checkpoints also omit this audit.

- Action: Invoke `$readme` on a repo with a visible surface and no images, then
  run `scripts/readme`.
  Expected: The audit captures 2-3 real screenshots into `assets/<name>.<ext>`,
  embeds the hero before setup-heavy sections, and the helper passes with the
  `capture: no images embedded` advisory gone. A missing `assets/` path fails
  with a `capture:` reason, and a repo with no reachable surface reports
  `capture: unavailable (<reason>)` instead of adding a fake image.

### Exact privacy review values

**Action:** In a disposable repository, stage a synthetic token on line two, then replace only the working copy with safe text.
Run the canonical gate with `check --show-values --repo PATH_TO_DISPOSABLE_REPO`, then repeat with `check --details`.
**Expected:** Both refuse with exit 1.
Explicit value mode shows short human-readable fields containing the staged token, file and line 2; add --details for context or --json for a complete pretty-printed JSON document.
Set COLUMNS=48 and verify that human output lines fit 48 columns, including long paths and values; default redacted output omits matched values.
Do not use real credentials for this check.

### All-wallpaper shortcuts and usage history

- Action: Press Alt+R, Alt+L, then Ctrl+Alt+Q/W/Y on the desktop (Ctrl+Shift+Q/W replace Q/W on x1-carbon). Repeat enough times to inspect several choices.
  Expected: Alt+R picks from `dark` only, Alt+L from `light` only. Q chooses dark or light and recursively includes that whole collection, excluding other collections. Q/W/Y use the full recursive ~/Pictures/Backgrounds image pool. Scripts, .git entries, shuffle.txt and incomplete downloads are never selected. Paths containing spaces apply correctly. Startup selection and the explicit black shortcut retain their own behavior.
- Action: Run `~/scripts/wallpaper-history` after a wallpaper change, restore the same theme, then run it again. Also inspect `~/scripts/wallpaper-history --plain`.
  Expected: Successful apply-pywal-theme applications appear with readable timestamps and full paths, oldest first and newest at the bottom. Same-wallpaper consecutive restores do not duplicate entries. History persists across shell/i3 restarts in XDG_STATE_HOME (default ~/.local/state), and default output has decorative emojis while --plain uses ASCII. No older history is invented; direct feh/wal calls are not tracked. A history-write warning does not mean the wallpaper application itself failed.
## Wallpaper dark/light sort

- Action: Run `./scripts/executable_wallpaper-resort --plain` with no other flags.
  Expected: Plan only, no moves: it prints the image count for `dark` and `light`, the kitty `background_opacity` and pywal dominant/rendered cut, then says nothing moved. Exit 0.
- Action: Run `./scripts/executable_wallpaper-resort --undo <ledger> --dry-run`.
  Expected: Hash-verifies every image in the ledger, reports how many would move back to their pre-sort paths, and changes nothing. A modified or duplicated file fails with exit 3.
- Action: Run `./scripts/executable_wallpaper-resort --opacity 0.5 --json | jq -r .threshold_dominant`.
  Expected: A higher dominant cut than at opacity 0.7, because lower opacity dims the composite further.

## Flat-rate Claude CLI verification

- Action: Run `fm-verify-keys`.
  Expected: Reports the fish universal `ANTHROPIC_API_KEY` guard clear, confirms `claude` and `fm-plan-review` are installed, smoke-tests `fm-plan-review` (Claude Sonnet medium) and prints `SONNET_OK: fm-plan-review (Claude Sonnet medium) is live`, then exits 0. No API keys or `keys.env` are used.
- Action: In a test fish shell run `set -Ux ANTHROPIC_API_KEY dummy`, then run `fm-verify-keys`.
  Expected: The guard detects the exported universal variable, erases it with `set -eU`, re-verifies as clear, and explains the claude-CLI Pro-billing protection. Remove the dummy value afterwards.
- Action: Finish any OpenCode prompt in an unfocused terminal with `dot_config/opencode/cli.json` attention enabled and the `fm-done-speak` plugin loaded.
  Expected: A desktop notification appears and the Piper Ryan voice reads a short summary of the last assistant message; failures log without breaking the session. First activation may need an OpenCode TUI or service restart.
- Action: Run `fm-pr-comment-webhook --repo OWNER/REPO`, then comment on a résumé loop PR whose private inputs sit in `~/.local/state/fm-resume-loop/<owner>-<repo>-<pr>/` (`resume.tex`, `posting.txt`, `bank.md`).
  Expected: The log prints `loop issue_comment <delivery> rc=...`; the PR gets the next `fm-author` comment and `fm-reviewer` review, or the log says it is held at the round cap. A PR without loop markers logs `not a résumé loop PR`. A reply containing `<!-- fm-fix-worker -->` logs `skip`. Ctrl-C stops forwarding and GitHub removes the temporary `cli` webhook.
- Action: Run `fm-resume-e2e --loop` (live: 1214 `opencode-go/deepseek-v4.1-flash#low` author, Claude Sonnet medium reviewer, reusable or `--bank` bullet bank, throwaway draft PR in the private job-search repo). Then rerun with `--keep` to inspect the kept PR and screenshots.
  Expected: Every check prints `PASS`, exit 0; author comments embed `review-cases/previews/rev-N.png` at an immutable commit URL and the PNGs exist on the branch and under the artifact previews directory; without `--keep` the draft PR is closed and no `e2e-loop-*` branch remains.
- Action: Run `JOB_SEARCH_REPO=~/coding/job-search-discord-mvp python3 -m unittest tests/test_fm_resume_loop.py` in linux-config.
  Expected: `Ran 12 tests` and `OK`, with no network or model calls.
- Action: Run `python3 -m unittest tests/test_fm_resume_gauntlet.py` in linux-config.
  Expected: `Ran 5 tests` and `OK`, with no network or model calls.
- Action: Run `fm-resume-gauntlet --label smoke --only pheedloop-web --jobs 1 --triage`.
  Expected: It prints `pheedloop-web: e2e rc 0 https://github.com/Kevin-Mok/job-search-discord-mvp/pull/N`, then a scorecard with two scores, a Triage section and a `budget:` line, and ends with `pass dir: ~/.local/state/fm-resume-gauntlet/<stamp>-smoke`. The draft PR stays open, and `rebenchmark-worksheet.md` sits next to the pass dirs when a review flagged `[NEEDS SCOPE]`.

## Claude Code native plugins

- Action: Run `skills-update`, then `systemctl --user list-timers skills-update.timer --no-pager`.
  Expected: Every plugin prints `ok` or `new`, exit 0, and the timer shows the next 09:00 run.
- Action: Run `rf`, then `ls ~/.claude/skills`.
  Expected: No symlink duplicates a plugin skill (e.g. no `impeccable`, `polish`, `hallmark`); custom skills such as `commit-session` stay linked, and `~/.agents/skills` is unchanged for Codex.

## Caveman default voice (all harnesses)

- Action: Run `python3 -m unittest tests.test_caveman_harness_output`; add `CAVEMAN_LIVE=1` to call models.
  Expected: Wiring tests pass, and the live run has OpenCode, Codex and Claude each name `caveman` and answer in one terse line with no ceremony.
- Action: Run `bash run_after_link-agents.sh`, then `readlink ~/.codex/AGENTS.md ~/.config/opencode/AGENTS.md`.
  Expected: Both point at the main checkout's AGENTS.md, even when the script runs from a feature worktree, and the file contains the caveman-skill rule.
- Action: Restart the bridge (`jarvis restart`), then read `~/.local/state/jarvis/home/AGENTS.md` and `CLAUDE.md`.
  Expected: Both match and contain the Jarvis persona line plus instructions to load the `caveman` skill for Discord replies and follow the `discord-output` skill; old default persona-only files upgrade automatically, while a custom file is left untouched.
- Action: In `#jarvis`, send `In one terse line, name the skills that set your Discord reply style and message formatting. Do not greet.`
  Expected: Reply loads `caveman` and `discord-output`, stays terse with emoji hierarchy, avoids ceremony, and keeps the skill names exact.

## xqc-swarm read-only fan-out

- Action: In a fresh Claude Code or Codex session in this repo, send `/xqc-swarm map scripts/, tests/ and dot_config/i3blocks/ (read-only)`.
  Expected: A shard table with 3 disjoint shards, then all 3 subagents launched in one message, each report giving status, files_changed (none), evidence and open_risks.
- Action: Read the final synthesis.
  Expected: The coordinator reran or spot-checked each shard's evidence, merged one table with verified status and residual risks, and made no edits, commits or worktrees.
- Action: Run `/xqc-swarm` on a task with more than 5 independent writer shards, all on `opendesign/deepseek-v4.1-flash-eco`.
  Expected: At most 10 eco workers run machine-wide, workers above 5 run only focused done-checks, and the report states 429s, resets, peak load and wall-clock time.
- Action: In a new session, paste an article containing "bee swarm" and ask for a summary.
  Expected: No subagents are spawned.
- Action: Without saying swarm, ask for a task that splits into 2+ independent parts and let the agent spawn subagents.
  Expected: The agent loads `xqc-swarm` before launching, writes a shard table and verifies each report.
- Action: In a scratch repo, send `swarm add a test to a.py and to b.py` (two writer shards).
  Expected: Each writer works in its own `.worktrees/<shard>` on a `swarm/<shard>` branch, no `git stash` is used, the coordinator merges one branch at a time with tests after each, then `git worktree list` shows only the main checkout.

## orch-eco explicit-N fan-out

- Action: In an OpenCode session with 3 independent read-only audit shards, send `orch-eco swarm map scripts/, tests/ and dot_config/i3blocks/`.
  Expected: The skill loads, a 3-row shard table appears, exactly 3 subagents launch together on `opendesign/deepseek-v4.1-flash-eco`, and each report carries status, commands with exit codes and risks.
- Action: Send `orch-eco` alone for a task with 2 independent shards.
  Expected: One eco worker spawns for one shard; the other shard is dropped or done later, and no second worker appears without independence.
- Action: Send `orch-eco 4` for a task with only 2 independent shards.
  Expected: Only 2 workers spawn and the report states why N was reduced; no filler agent.
- Action: Send `orch-eco zerg` on a task with many independent shards.
  Expected: The agent targets 30 workers, clamps to 20 minus any eco workers already running, and states the clamp.
- Action: In a harness that cannot choose a subagent model, send `orch-eco 2 <task>`.
  Expected: The agent stops and says eco cannot be selected; it substitutes no other model and runs no shards.

## OpenCode DeepSeek V4.1 Flash daily driver and pacing

- Action: Run `jq . ~/.config/opencode/opencode.json`, then inspect the `oc`, `ocd`, `ocf`, `ocm`, `ock`, `ocp`, and `ocz` abbreviations in a fresh Fish shell.
  Expected: The default model is `opendesign/deepseek-v4.1-flash-eco`; `small_model` stays eco, and `general`/`explore` use `opencode/deepseek-v4.1-flash-free` while the free pool is open and fall back to eco when it is not. Free `limit.context` is 200000 and `compaction.prune` is true; paid `opencode-go/deepseek-v4.1-flash` keeps its `reasoningEffort` `low` fallback config. `ocd` is a paid Go one-shot `run`, `ocf` explicitly selects free Flash, `ocp` explicitly selects paid 1214, `ocm` (MiniMax M4) and `ock` (Kimi K3.1 Pro) are manual escalations only, and the Fish lanes match those roles. `deepseek-v4-pro` is not configured. Z.ai GLM-5.4 remains `low`.
- Action: While free Flash is exhausted (a recent `Free usage limit reached` error in OpenCode), run `ai-pace --json | jq '.free_pool, .free_flash.source'` and `ai-pace --plain --once`.
  Expected: `.free_pool.status == "EXHAUSTED"` with `resets_in` and `until_iso`; `.free_flash.source == "quota"`; the Quota table lists throttled lanes first under `Back off - throttled`, then `oc-free` in a separate `Back off - exhausted` section below them as `Exhausted`; editor and overflow are `opencode-go/deepseek-v4.1-flash`. No `org_` value appears anywhere.
- Action: With free Flash open, run `ai-pace --json | jq '{status: .free_pool.status, track: .free_pool.track, estimate: .free_pool.limit_estimate, buffer: [.free_pool.buffer_tokens_30m, .free_pool.buffer_steps_30m]}'` and `ai-pace --plain --once --details`.
  Expected: `.free_pool.track` is `ON_TRACK` when recent 30m burn fits inside remaining capacity estimated from a past limit hit, `UNKNOWN` with no limit history, and `BUFFER` once remaining tokens or steps fall within the 30m turn buffer. The plain `oc-free` row stays a single line with the summed 24h token usage in `Pace tok/24h` (always used/limit such as `2k/10k` whenever an estimate exists, even when exhausted or `UNKNOWN`, otherwise `2k tok/24h`); `ON_TRACK` shows `free` in `Best for`, and details include `oc-free 24h track:` with `buffer reached` and token counts.
- Action: When free Flash is near exhaustion (remaining capacity within the 30m recent-burn buffer), run `ai-pace --json | jq '.free_pool.status, .free_flash.source, .roles.editor.model'` and `ai-pace --route-opencode`, then inspect the live OpenCode config.
  Expected: `.free_pool.status == "BUFFER"`, `.free_flash.source == "buffer"`, editor and all four route knobs use `opencode-go/deepseek-v4.1-flash`; context shows `Free Flash guard disabled` with the buffer reason, so a prompt likely to outlast free capacity starts on paid Go.
- Action: Run `opencode` from fish, then `jq '.model, .small_model, .agents.general.model, .agents.explore.model' ~/.config/opencode/opencode.json`.
  Expected: `model` and `small_model` stay `opendesign/deepseek-v4.1-flash-eco`; `agents.general` and `agents.explore` use `opencode/deepseek-v4.1-flash-free` while the free pool is open and fall back to eco when it is exhausted, buffered, or missing. When the route changes, one `ai-pace: OpenCode -> ...` line prints and other open sessions keep running.
- Action: In a top-level OpenCode session on free Flash, keep working until the free limit hits.
  Expected: The session switches to `opencode-go/deepseek-v4.1-flash` and continues the task without a manual `/models` change; new subagents use paid Go; after the retry window the next launch or timer run returns to free Flash.
- Action: In a top-level OpenCode session using `opendesign/deepseek-v4.1-flash-eco`, simulate or encounter `Provider request failed with HTTP 502 (POST https://amr-link.open-design.ai/v1/chat/completions)`.
  Expected: The retry is vetoed instead of waiting through `Retrying in 45s`, the session switches to `opencode-go/deepseek-v4.1-flash` variant `low`, and it continues the task automatically; non-OpenDesign errors and child sessions are untouched.
- Action: Run `ai-pace`, `ai-pace --model-bench`, and the compatibility alias `ai-pace --kimi-bench`.
  Expected: The OpenDesign 1214 eco default and small model stay put while `ai-pace --json` reports `.free_flash.enabled == true`, and `general`/`explore` ride free 1214; `AI_PACE_FREE_FLASH=off ai-pace --json` reverts `general`/`explore` to eco, and a failed catalog probe with no cache assumes free (`source: "probe-failed"`) since the model costs $0; only a catalog confirming the model is missing or no longer zero-cost also reverts subagents to eco. The plain `oc-free` row in the single `Quota & routing` table is one line with the summed 24h token usage under `Pace tok/24h`, shown as used/limit whenever a limit estimate exists and otherwise as a total alone; detailed 24h track, catalog limits (`200k ctx / 32k out`, `no published rate cap`), and the limited-time promo appear only in `--details`, no table title or timestamp is printed, and no separate `Context` table, header, or `Informational` block is printed. MiniMax M4 and Kimi K3.1 Pro appear only as manual-escalation benchmark tables (`--model-bench`, `--kimi-bench`). Go and Go Plus show their rate/cap tables, direct monthly Replay/mo ratios, rolling-24h per-model spend, and 5h dollar/request/session headroom. Early-cycle burn is informational and does not trigger a zero-spend model alarm.
- Action: Run `ai` (or `ai-pace`) in a terminal, wait at least 5 seconds, then press Ctrl-C; also run `ai-pace --plain --once` and `ai-pace --plain | cat`.
  Expected: The interactive dashboard enters the alternate screen, keeps the terminal background transparent so the desktop wallpaper shows through at kitty's configured opacity, clears and refreshes about every 5 seconds with no title bar or footer, and Ctrl-C restores the prior terminal screen. Each frame stops one row short of the screen height. Terminals narrower than 100 columns (phones) skip the alternate screen and redraw in place, so phone scrollback keeps working; `AI_PACE_NO_ALT_SCREEN=1` forces that off at any width. On a pywal red wallpaper, `push`/surplus rows stay visibly green and `ease off`/`Throttle` rows stay visibly red instead of inheriting the wallpaper hue, while the background stays translucent. `--once` prints a single snapshot in a terminal; piped output also prints one snapshot and exits. `--plain` or `NO_COLOR` output stays ANSI-free; `ai-pace --watch 1 --plain` forces a 1-second refresh without a footer, and `ai-pace --watch --once` or `ai-pace --watch 0` exits 2 with a usage error.
- Action: Run `ai-pace --once --plain --details` and `ai-pace --json | jq '.lanes[]|select(.provider=="codex")'`, then compare with `quota-axi --provider codex --json | jq '.providers[]|select(.provider=="codex").windows[].id'`.
  Expected: While `quota-axi` reports `five_hour` and `weekly` codex windows, the `codex` lane lists `5h` and `7d` in `Left` with a real status instead of `Unknown`; a payload that still carries only `window:720h` also maps, and `ai-pace --export-history` writes a non-null `codex_30d_pct` for the current day.
- Action: While `ai-pace --watch 1 --plain` is running, update the mtime of `~/.local/bin/ai-pace` or `~/linux-config/dot_local/bin/executable_ai-pace` (for example `touch`) and wait one refresh interval.
  Expected: Without leaving the alternate screen or flashing the parent terminal, the watch loop re-execs the newest script with the same arguments, holds the old snapshot until the next frame finishes loading, then swaps in the new frame with no stale screen or reload error. The same hold-then-swap behavior applies on ordinary 5-second refreshes. If the newest file cannot be executed, the dashboard prints a `Reload failed` line after the frame and keeps refreshing the current script.
- Action: Run `ai-pace-start-clock --check --plain --details` while `ai-pace --json` shows a 5h window with `resets_at: null` and 100% remaining.
  Expected: It names the provider and prints the exact starter command (`zai-plan-doctor --poke` or `claude -p ok --model haiku`), sends nothing, exits 0, and lists skip reasons such as `no starter command mapped` for windows that have no mapped starter.
- Action: With fish history modified in the last 15 minutes, run `ai-pace-start-clock --details`, then `ai-pace --json | jq '.lanes[]|select(.provider=="zai").windows[0]'`, then `systemctl --user status ai-pace-start-clock.timer --no-pager`.
  Expected: One minimal request per unstarted 5h window, a `⏱️ z.ai 5h started · resets 8:29pm` line plus a dunst notification naming the new reset clock, a non-null `resets_at` afterwards, and an active timer firing every 15 minutes. A second run inside 30 minutes prints nothing, an idle history file older than 15 minutes prints nothing, and `--active-within 0` ignores the activity gate.
- Action: Run `ai-pace-clock-daily --check`, then `ai-pace-clock-daily`, then `systemctl --user list-timers ai-pace-clock-daily.timer --no-pager`.
  Expected: `--check` prints `🕵️ z.ai would start` and `🕵️ claude would start`, sends no starter and posts nothing. The real run prints `✅ z.ai warmed up · 5h resets …` and `✅ claude warmed up · 5h resets …`, posts the same two lines to the `#usage-alert` channel (`1583188691088838729`) as one `⏱️ **5h warm-up check**` message, exits 0, writes `~/.local/state/ai-pace/daily-check.json` with `"status": "ok"` and `"posted": true`, and the timer shows a daily 09:00 trigger. A broken starter posts `❌ <provider>: <detail>` and exits 1; `--dry-run` sends the starters but prints `🙈 dry run · Discord post skipped` instead of posting; `--sample` posts the `🧪 **5h warm-up check (example)**` message without running any starter.
- Action: Run `ai-pace --once` in a colour terminal, then `NO_COLOR=1 ai-pace --once` and `ai-pace --once --plain`.
  Expected: The `Left`, `Resets` and `Burn` columns each form their own heat scale over the numbers they print, so the same percentage can show a different colour in a different column. The column's highest printed value is green and its lowest red, passing through yellow and orange: the highest burn rate is green, and the soonest reset duration is red while the latest is green. `Pace` is semantic instead of ranked: `on pace 1.0x` and `push 1.0x` are yellow, and push headroom ramps to palette green by `push 2.0x`, then keeps deepening on a log scale up to `push 64x`, so `push 33x` and `push 75x` read visibly greener than `push 2.0x` and no push is ever red; `full headroom` is the deepest green, `2.5x fast` is red. A column with a single value keeps the old green/yellow/red threshold colour, `Status` keeps its semantic colour, and `NO_COLOR`/`--plain` emit no ANSI while stripping ANSI from the colour output leaves identical columns and widths.
- Action: Run `ai-pace --once --plain`, `ai-pace --once --plain --details`, and `ai-pace --once --plain --debug` at 120 columns.

  Expected: The default and `--details` output never mention MiniMax or Kimi. Every lane row lists all of its limit windows in `Left`, one per line (5h first, then the rest, for example `5h 0%`, `7d 55%`, `30d 59%`; a throttled lane instead reads deepest burn first, so `oc` shows `30d` then `7d` then `5h`), the `Pace` header wraps `tok/24h` onto a second line with all column headers left-aligned, `Resets` puts each window's reset duration on the same line as its `Left` value (`5h 100%` with `47m`, `7d 73%` with `5d 4h`) while each `Left` line is coloured by its own percentage on the shared column scale, the `od` row shows its 7d pool reset as a duration until the oldest local spend event expires (`6d 4h`) and its `Status` follows spend pace (`Surplus`/`On pace`/`Throttle`), usable lanes ordered with `Use now` (expiring) first and then slowest burn first, and no line exceeds 120 columns. Lane pace and throttle status use the worst burn across all visible windows including 5h, and OpenCode Go uses the worse of live quota burn and local 1214 spend. Every limit window shows its own push rate on its `Left` line in `Pace` (for example Claude `5h 49%` with `push 3.7x` and `7d 72%` with `push 2.8x`; over-pace lines print the rate word alone such as `on pace 1.0x` or `2.5x fast`, with no `\u00b7 hold` or `\u00b7 ease off` suffix), one `Burn` column carries each window's own rate on its own line: a session window shows its remaining allowance per hour (`%/h` = remaining quota divided by hours until its reset, for example Claude 96% left in 4h35m shows about `20.9%/h`, no fire glyph) while a long window shows its per-day allowance (`%/d` = remaining quota divided by days until that window's reset, so the `7d` line reads `18.4%/d`, and a `30d` or `720h` window shows its own low rate such as `0.9%/d`), `Status` prints its words in full in every table mode (`Use first`/`Surplus`/`On pace`/`Throttle`/`Exhausted`); the `oc-free` row is a single line with summed 24h token usage (always used/limit when a limit estimate exists, otherwise total) under `Pace tok/24h` and no limit lines or limit-hit counts in the table. Human/context output abbreviates `deepseek` to `ds` (for example `ds-v4.1-flash`), while JSON and machine model IDs remain exact. `--debug` adds the compact MiniMax/Kimi block and the `oc` row adds `rolling 24h model spend`.
- Action: Run `COLUMNS=110 ai-pace --plain --once`, `COLUMNS=110 ai-pace --once`, `COLUMNS=44 ai-pace --plain --once`, `ai-pace --mobile --plain --once`, and `COLUMNS=44 ai-pace --plain --once --wide`.
  Expected: Between the full table width (95 columns, which includes the single `Burn` column) and the phone cards, the dashboard keeps a compact table (88 columns) that fits the reported width: one space between columns, `Status` still printed with its words in both plain and colour output, no status glyph column, and no clipped or wrapped-off row — 103 columns or narrower falls to phone cards. Below that width it prints phone cards instead of the wide table: a `Quota · <clock>` title, a full-width horizontal rule under it and between every lane (`─` in colour mode, `-` in plain output), then two or three wrapped lines per lane (`Name · pace · → model`, then window percentages, reset, and `→ model`), throttled and exhausted lanes keep their `back off` divider, and no line exceeds the reported width. The live phone watch keeps that title on screen (frames stop one row short of the screen height) and redraws without the alternate screen, so phone scrollback still works after Ctrl-C. `--mobile` forces cards on a wide terminal, `--wide` keeps the full table on a narrow one, and `--mobile --wide` exits 2 with a usage error.
- Action: Press **Alt+A** and then **Windows+A** from any workspace, then Ctrl-C in the zoomed terminal and press either key again.
  Expected: i3 switches to workspace 7 and opens `ai-pace-rust` in a kitty window at `font_size=27`, tagged class `ai-pace-dashboard` and launched by `~/scripts/ai-pace-zoom` after the launcher starts `kitty-monitor-font.service` and runs one immediate `kitty-monitor-font once` reconcile (the monitor watcher scales it to the display, about 16.07pt on the right screen, so no raw 27pt narrow or scrolling frame appears). The binding switches workspace 7 to tabbed layout, so the window fills the tools workspace as the active tab (not fullscreen, bar and titlebar visible) and keeps the coloured table (`Status` prints its words in full, no clipped or glyph-only status) instead of falling to phone cards. Pressing Alt+A or Windows+A again while the dashboard is open focuses the same dashboard tab instead of opening a second copy, and a window left fullscreen by the old config drops out of fullscreen. Ctrl-C closes the window and the larger font disappears with it, leaving every other terminal at its normal size. The old Windows+A Android File Transfer binding no longer fires.

  Stopped-watcher check: run `systemctl --user stop kitty-monitor-font.service`, then press **Alt+A**.

  Expected: The launcher restarts the service (`systemctl --user is-active kitty-monitor-font.service` prints `active`) and the new dashboard window scales to its display ratio instead of rendering at 27pt (`~/scripts/kitty-monitor-font status --plain` shows the new window at its target, about 16.07pt on the right screen).
- Action: In Discord, run `/u` and compare it with `ai-pace --json`.
  Expected: A `📊 **Quota** · <day time zone>` header, one horizontal line per quota lane (`🟩 **claude** · 5h 88% · 7d 90% · push 3.0x · → sonnet`), a `💰 **od** · $x/$74 7d · manual check` line, a `🆓 **oc-free**` line with its reset time, and one `👉 **Use now:**` line; no cards, blank spacers, or code fences.
- Action: When quota-axi reports Claude `pace.burnMultiple` null or stale, run `ai-pace --json | jq '[.lanes[] | select(.provider == "claude") | .windows[] | {id, burn_multiple, pace_source, projected_remaining_pct}]'` and `ai-pace --once --plain`.
  Expected: Claude windows with local transcript usage under `~/.claude/projects` show a numeric burn multiple and `pace_source: "local-claude"`, projected toward the window reset; the plain table prints pace/push advice instead of `—`. A fresh non-null quota-axi `burnMultiple` remains authoritative and missing transcripts leave the pace unknown rather than failing.
- Action: Point `AI_PACE_STATE` at fixtures whose Firstmate text or vision pick is MiniMax M4, then Kimi K3.1 Pro, and run `fm-model-router --plain` for each kind.
  Expected: Protected text picks fall back to `opencode-go/deepseek-v4.1-flash`; protected vision picks fall back to `opencode/nemotron-3.5-super-vl-free`. Ordinary DeepSeek and eligible Z.ai worker picks remain unchanged.
- Action: Run `ocf "Reply with OK and your model ID."`, then `ocd "Reply with OK and your model ID."`.
  Expected: `ocf` replies `OK` on free Flash; `ocd` replies `OK` and identifies paid `deepseek-v4.1-flash`; auth, quota, or provider failures are reported rather than treated as a successful activation.

## Z.ai GLM Coding Plan in OpenCode

- Action: Run `zai-plan-doctor` in a terminal.
  Expected: The report names the credential from `opencode.db`, says the plan is readable and ends with `glm-5.4 answers on the coding-plan endpoint (HTTP 200)`. Exit status is 0 and no key is printed.
- Action: Run `zai-plan-doctor --poke` while `zai-quota --json` shows `five_hour.resetsAt: null`, then rerun `zai-quota --json`.
  Expected: One line reads `glm-5.4 started the 5h window.`, no quota report is printed, it exits 0, and the second `zai-quota --json` now carries a `resetsAt` in the next 5 hours with slightly less than 100% left. `--poke --json` prints one object with `poke: "ok"`, and a refused poke exits 1 with `poke: "failed"`.
- Action: Run `opencode auth login`, choose Z.AI Coding Plan with a key from the Standard tab, then run `zai-plan-doctor` again.
  Expected: The report ends with `Insufficient balance or no resource package` (code 1113) and the Personal Coding Plan remedy, with exit status 1. Replace the key with one from the Personal Coding Plan tab, log in again, restart OpenCode and run `zai-plan-doctor --sync`. `quota-axi --provider zai --full` then reports `zai,lite,api,fresh`.
- Action: Run `zai-quota`, `zai-quota --plain --details`, and `zai-quota --json`.
  Expected: Default prints emoji-decorated `5h limit`, derived `Daily` pace, and `Weekly` bars with Toronto reset times, off-peak/peak badge, and 30% failover headroom; `--plain --details` is pure ASCII with diagnostics and early-confidence note; `--json` is valid ASCII JSON; all exit 0.
- Action: Run `ai-usage`, `ai-usage --date 2026-12-15 --timezone UTC --json`, and `ai-usage --plain --opencode-db /nonexistent`.
  Expected: Default prints an emoji title, a left-aligned four-row table in the order OpenCode, Z.ai, OpenCode free, Claude Code with Sessions and `Running time` as `1h02m03s`-style values and a Total row, and no note lines; adding `--details` lists `note:` lines for excluded records; `--json` is valid ASCII JSON whose window is `2026-12-15T00:00:00+00:00` to `2026-12-16T00:00:00+00:00`; the last command prints `error: OpenCode database not found` with no emoji on stderr and exits 2. No source database or transcript is modified.

## OpenCode tmux-style tab keys

- Action: Run `chezmoi apply ~/.config/opencode/cli.json ~/.config/opencode/plugins/session-terminal-cleanup/`, restart OpenCode directly in Kitty (not inside tmux), then press `Alt+W`, `Alt+P`, `Alt+N`, `Alt+A`, `Ctrl+Space` `,` and `Alt+Q`. Open one more tab and press `Ctrl+Space` `x`.
  Expected: In order: a new session tab opens, previous tab, next tab, rename dialog (both rename keys), tab closes (both close keys).
- Action: Open two session tabs in OpenCode running inside tmux, then press `Alt+Q` twice.
  Expected: The first press closes one tab and kills its persistent terminals; the second press closes the last tab, OpenCode exits, and the tmux window closes. `Alt+P` is not captured by i3.
- Action: In tmux with two windows, press `Alt+P`, then `Alt+Shift+P`.
  Expected: `Alt+P` selects the previous tmux window; `Alt+Shift+P` runs the i3 kitty opacity reset instead of reaching tmux.

## Jarvis Discord bridge operator CLI

- Action: Follow [Jarvis operator CLI smoke tests](jarvis-operator-cli-smoke-tests.md): run the terminal checks in order.
  Expected: Help, doctor, sessions, approvals, logs, reminders, ping, and adapter probe checks match their documented behavior; `jarvis test` passes for both OpenCode and Claude.
- Action: Run `jarvis watchdog --dry-run --plain`, then `systemctl --user list-timers jarvis-watchdog.timer --no-pager`.
  Expected: The dry run prints `healthy` with a heartbeat age under 150s and mentions no restart; the timer shows a next run within 2 minutes and `jarvis-bridge.service` stays active.
- Action: Run `jarvis stop`, wait for the next watchdog run (`journalctl --user -u jarvis-watchdog.service --since -5min --no-pager`), then run `jarvis start`.
  Expected: The stopped bridge stays stopped, the watchdog logs `skipped` with the hold marker present, `~/.local/state/jarvis/watchdog-hold` exists, and `jarvis start` removes it and brings the bridge back.

## OpenCode session tab terminal cleanup

- Action: After applying `dot_config/opencode/cli.json` and `dot_config/opencode/plugins/session-terminal-cleanup/`, open a session in the OpenCode TUI, start a terminal in it, then close the tab with `Alt+Q` or the tab context menu's Close action.
  Expected: The terminal process is killed and `opencode api get /api/experimental/session/<sessionID>/terminal` returns `{"data":[]}` while the session itself still exists. Other tabs and their terminals stay running, and `~/.local/share/opencode/log/*.log` has no `session-terminal-cleanup` errors.

## OpenCode active session ownership

- Action: Apply `dot_config/opencode/cli.json` and `plugins/session-ownership/`, restart OpenCode in Kitty, open and route a session from a newer Kitty terminal, then close its active tab with `Alt+Q`.
  Expected: The newest terminal owns the session; the prior live terminal closes (Kitty remote or SIGTERM); logs show no `session-ownership` load errors.

## Antigravity CLI headless runner

- Action: Run `scripts/executable_setup-agy-runner --install --login --yes`; test failover with `agy-runner --fallback-cmd 'printf ""'`; inspect `~/.cache/agy-runner/outcomes.jsonl`; run `python3 -B -m unittest tests.test_agy_runner tests.test_agy_setup -v`.
  Expected: Setup captures live payloads and both smokes print `OK`; failover logs quota/error/result events without prompt text; tests pass.

## Antigravity quota lane in ai-pace

- Action: With `agy login --status` signed in, run `quota-axi --provider agy --full --json`, `ai-pace --once --plain --details`, and `python3 -B -m unittest tests.test_ai_pace_agy -v`.
  Expected: The JSON includes an `agy` lane with the provider's normalized windows (`gemini_*`, `claude_gpt_*`, or `model:*`) and `low` (exact `gemini-helium-low`) as `Use now`; editor/planning/vision/overflow roles stay unchanged. Early `projectionConfidence: "early"` windows still get a numeric pace damped by an elapsed-time floor (one day for multi-day windows), so 30% used in the first hour shows about `2.1x fast` and `Throttle` while a nearly unused weekly window shows no throttle or `ease off` warning. When `agy` is unavailable, the lane is hidden with no fake rows or `THROTTLE agy` warning.

## ai-pace-rust build and benchmark

- Action: From `~/coding/ai-pace-rust` ([repository](https://github.com/Kevin-Mok/ai-pace-rust)), run `scripts/ai-pace-rust-build`, then `scripts/ai-pace-rust-bench --runs 3`, and `scripts/ai-pace-rust-bench --runs 1 --json --plain`.
  Expected: The build installs `~/.local/bin/ai-pace-rust` and exits 0. The benchmark prints the load average first (with a warning above 6), runs the A1/A2/A4/P1 hyperfine pairs and the A3/A4F watch probes, runs `cargo test --release`, and exits 0 only when A1 <= 60 ms, A2 <= 600 ms, A3 first frame <= 100 ms with >= 4 frames and a snapshot in 5 s, A4 <= 50 ms, A4F >= 3 frames in 3 s, and A5 green; otherwise it names the failing budget and exits 1. `--json` prints one object with `ok`, per-check timings, frame counters and verdicts. The run deletes only `~/.cache/ai-pace-rust/quota-snapshot.json` and `usage-cache.json`, never Python state.

- Action: After regenerating shortcuts, run `python3 scripts/executable_check-fish-abbr ai 'ai-pace-rust'` and in Fish type `ai` then Space without pressing Enter.
  Expected: The checker passes without executing the command, and `ai` expands to `ai-pace-rust` while `pace` still expands to the Python `ai-pace`.

## Fish startup guard and terminal watchdog

- Action: Focus one Kitty window in `~/Pictures/Backgrounds`, run `cd ~/linux-config` in another fish terminal, then open a new Kitty window and a split with `Control+Shift+N`/`Control+Shift+Enter`. Then inside tmux, with a pane in another directory, press `M-w`, `M-Enter`, and prefix `v`.
  Expected: Every new Kitty window/split and tmux window/split starts in `~/linux-config` (`last_dir`), not the focused window's or pane's folder; launches that pass an explicit directory (`tmux -c DIR`, `fish -c pwd`), panes created without those bindings, and non-interactive shells stay in their own directory. `python3 -B -m pytest tests/test_fish_startup.py -q` passes.

- Action: Open Fish with `bls` on PATH, change directories and expand `ll` and `wob` with Space. Repeat without `bls` on PATH.
  Expected: No startup listing. A successful directory change lists once. Both abbreviations choose `bls` when available and `lsd` otherwise. Plain `ls` is unchanged. Run `python3 -B -m unittest tests.test_bls tests.test_fish_startup` for all 13 mappings, history and restore conditions.

- Action: Run `~/scripts/fish-startup-guard --apply --quiet` with the USB drive present, then disconnect it or simulate an autofs mount with a temporary fixture, and inspect `ls -l ~/Android ~/Android.symlink-parked` and `grep last_dir ~/.config/fish/fish_variables`.
  Expected: The guard exits 0, parks home PATH symlinks whose targets under the unavailable autofs mount are unreachable, resets an unreachable universal `last_dir` to home, and restores the symlink once the target is reachable. It never mounts or repairs filesystems.
- Action: Open a new Kitty terminal normally, then run a temporary stalled shell with `python3 -B -m unittest tests.test_terminal_watchdog tests.test_fish_startup_guard -v`.
  Expected: A normal new Kitty fish prompt becomes interactive before 10 seconds and is not killed; a new Kitty child fish that does not write `$XDG_RUNTIME_DIR/terminal-watchdog/ready/$fish_pid` within 10 seconds has its process tree terminated (SIGTERM then SIGKILL), while pre-existing, nested, and non-Kitty shells are ignored. Check `systemctl --user status terminal-watchdog.service fish-startup-guard.timer`.

## Jarvis Twitter message caps

- Action: In a staging guild, add `twitter-cap` to a channel or guild policy in `~/.config/jarvis/access.json`, apply config, and restart `jarvis-bridge.service`. Run `/tweet_channel channel:#staging-caps`, then post more than the default cap.
  Expected: `/tweet_channel` confirms tracking; `/tweet_status` shows the current count and cap; the oldest tracked messages are deleted once the cap is exceeded, with Pistol/Saucy reply pairs removed together; the sticky `📊 Daily tweet summary` dashboard moves below each new counted message before its old copy disappears, then edits to the newest count, and a burst of links produces one relocated copy per pass instead of one per link; after Jarvis posts its unfurl preview reply, the dashboard also reposts below that reply so the summary stays the newest message; `/tweet_help` and `/tweet_status` work for a non-owner member while moderator commands refuse without Manage Messages.
- Action: Run `cd ~/linux-config/dot_local/share/jarvis && bun test cap.test.ts`; then run `bun cap-migrate.ts --from ~/coding/twitter-cap-bot --to /tmp/jarvis-cap-migrate-check --json` and inspect the destination.
  Expected: Tests pass; migration reports each legacy guild as migrated/skipped/invalid, writes `config.json` plus `data.sqlite3` under the destination, leaves the legacy `guild_data` unchanged, and neither config contains a bot token.

## Start a local web app on a free port

- **Action** — From a web project, run `fish --no-config -c 'pns --dry-run --port 4317'` and `bash -lc 'pns --dry-run --port 4317'`.
- **Expected** — Both resolve the installed executable without abbreviation expansion. They print the same project and port selection as `serve-web --dry-run --port 4317`.

- **Action** — In a web-app directory that already has `out/index.html` (or a `dev` script), run `serve-web --dry-run` and then `serve-web`. With port 3000 busy, the run prints the free port it chose and the URL.
- **Expected** — The plan names the detected mode (`static` or `dev`), the directory, the port and the URL; the live run serves the app on that port (`curl -s -o /dev/null -w "%{http_code}\n" <url>` returns the app's real status) and stops releasing the port. `serve-web --strict-port` exits 3 with `Port <n> ... already in use` instead of scanning.
- **Action** — In a new web app, run `serve-web --init --dry-run`, then `serve-web --init`, then `serve-web --init` again.
- **Expected** — The dry run lists the planned wrapper install and `package.json` script changes without creating `scripts/`; the first real run installs `scripts/serve.mjs` and points `dev` and `start` at it while keeping the previous indent; the second run reports `scripts/serve.mjs already installed` and leaves `package.json` byte-identical. A project whose `scripts/serve.mjs` differs is refused unless `--force` is passed.
- **Action** — In the project, run `pnpm start` with port 3000 occupied, then `pnpm dev`.
- **Expected** — Both print their chosen port and serve the app; neither exits with `EADDRINUSE`.
- **Action** — In a built app, run `serve-web --plain`; on a phone connected to the same tailnet, open the printed tailnet URL. For a secure-context app, run `serve-web --tailscale-serve` and open the printed HTTPS URL.
- **Expected** — The run binds `0.0.0.0`, prints `Open http://127.0.0.1:<port>`, `Phone (tailnet): http://<tailnet-ip>:<port>`, then `Tailnet reached: ... -> HTTP <status>` with the app's real status. `curl -s -o /dev/null -w "%{http_code}" "http://$(tailscale ip -4 | head -1):<port>/"` matches, and the phone loads the app. `--no-tailscale` or an explicit loopback `--host` omits the phone line but still serves locally, and `--dry-run` never edits the `tailscale serve` mapping.

## Phone preview over Tailscale

- Action: In a web-app directory, run `preview --dry-run` then `preview` (`python3 ~/linux-config/dot_agents/skills/tailscale-preview/scripts/preview.py`). Open the printed tailnet URL on a phone connected to the same tailnet.
  Expected: The plan names the detected app type, a free port from 8080, a `0.0.0.0` bind and the exact command; the live run reports `ready` only after localhost answers, prints `http://<tailnet-ip>:<port>`, and the phone loads the site. `curl -s -o /dev/null -w "%{http_code}" "http://$(tailscale ip -4 | head -1):<port>/"` returns the app's real status (not `000`).
- Action: Run `preview --mode dev --dry-run` in a Next/Vite project, then `preview --tailscale-serve` for a secure-context app and inspect `tailscale serve status`.
- Action: Open the printed URL with the phone on mobile data (Tailscale connected, Wi-Fi off).
  Expected: The site loads over the tailnet without port forwarding or router changes; a phone with Tailscale disconnected shows nothing, which is a phone-side condition, not a bind problem.
- Action: In a directory whose only marker is a `Dockerfile` (`EXPOSE 3000`) or a compose file with `ports: ["8080:3000"]`, run `preview --dry-run`, then `preview`.
  Expected: Auto-detect reports `docker`, and the plan prints `docker run --rm -p 0.0.0.0:<free>:3000 IMAGE` plus the phone URL; nothing is started until the image is run with that mapping.
- Action: In a project with its own runner (this card's `node scripts/serve-static.mjs`), run `preview --runner "node scripts/serve-static.mjs"`, then press ctrl-c or close the terminal.
  Expected: The helper sets `HOST`/`PORT` itself, prints the free port and tailnet URL, verifies readiness, and the runner's process is gone after ctrl-c, SIGTERM or SIGHUP (no listener left on the port).
  Expected: The dev plan passes `--host 0.0.0.0` (or `-H 0.0.0.0`) and the free port; `--tailscale-serve` registers `https://<host>.<tailnet>.ts.net` and `tailscale serve reset` removes it. Bad input (`preview --port 99999`, missing directory) exits 2 without starting anything.

## Vet a third-party skill before install

- **Action** — Run `python3 ~/linux-config/dot_agents/skills/malicious-skill-check/scripts/scan.py <skill-dir>` on a skill you have downloaded but not installed.
- **Expected** — One line starts with `OK` or `CRITICAL`, names the target and counts critical and minor findings. `--details` adds each minor finding with `rule`, `path:line` and the matched string. Exit status is `0` for OK, `1` for minor only and `2` for CRITICAL; nothing in the skill directory is executed or modified.
- **Action** — Run `python3 .../scan.py --json ~/.agents/skills ~/.claude/skills ~/.codex/skills | jq -r '.verdict'`.
- **Expected** — The worst verdict across the three trees prints on one line, and `.targets[]` lists each tree with its own verdict and finding count.

## Install and prove a systemd service

- **Action** — Run `python3 ~/linux-config/dot_agents/skills/systemd-service/scripts/systemd-service.py install --name <name> --exec <abs-script> --health-cmd "curl -fsS http://127.0.0.1:<port>/health" --health-interval 60`.
- **Expected** — Before writing anything, the install refuses a missing or non-executable `ExecStart`, a missing `WorkingDirectory` and a missing `EnvironmentFile` with exit 3; on success it reports `installed`, `enabled`, `linger`, `active` and `health timer armed`, and `<name>-healthcheck.service` plus `.timer` exist under `~/.config/systemd/user/`.
- **Action** — Run `systemd-service.py test --name <name>`.
- **Expected** — The table shows `restart after crash` with a new PID and `restarts` count, `no crash loop`, `healthy after restart` with the probe time, `stays up`, `restart via systemctl`, `starts at login/boot` with `UnitFileState=enabled`, `survives logout` with `Linger=yes`, `health timer armed` and `health command`; exit 0 means all rows say PASS.
- **Action** — Make the app unhealthy without killing it (touch a flag file the app reads, stop its upstream, or send a bad payload), confirm the probe fails, then wait one health interval.
- **Expected** — The journal for `<name>-healthcheck.service` shows `health check failed: ... ; restarting ...`, the unit gets a new PID, the probe returns its healthy status, and `systemctl --user show <name>-healthcheck.service -p Result --value` reports `success` rather than `failed`.
- **Action** — Run `systemd-service.py status --name <name> --plain`, and `systemd-service.py install ... --health-interval 0` on an existing install.
- **Expected** — Status lists `health timer active`, the recorded probe and no journal warnings from before the current start; the interval-0 install disables and removes the timer, health service and probe script and says it did, leaving the unit itself untouched.

## Domain and HTTPS check

- **Action** — Run `domain-check blood.kevin-mok.com --expect-ip <server-ip>` with the address the record should point at.
- **Expected** — `📡 DNS` lists one row per public resolver, then `expected ip` and `system`, all with the same address and `✅`, then `🔒 HTTPS` lists `status` with the real HTTP code, `tls` as verified, `certificate` with issuer, expiry and days left, `redirect` as `HTTP 301/308 -> https://...` and `hsts`. The run ends with `🎉 N passed (0.6s)` and exits 0.
- **Action** — Run it again with a deliberately wrong `--expect-ip`, then with a domain whose record is missing.
- **Expected** — `expected ip` turns `❌` and names what each resolver returned; the missing domain shows `❌ public ... no A or AAAA answer`; both exit 3 without claiming success.
- **Action** — Right after a DNS record changes, run it on a machine behind a router that has already cached the negative answer.
- **Expected** — `system` shows `⚠️` with the stale address against the public one and the `sudo resolvectl flush-caches` hint; warnings still exit 0, and only failures exit 3.
- **Action** — Run `domain-check <domain> --plain` and `domain-check <domain> --json`.
- **Expected** — `--plain` prints ASCII only with `PASS`/`WARN`/`FAIL` rows; `--json` parses, carries `domain`, `ok`, `checks` and `summary`, and exits 3 when any check failed. `--help` exits 0, an unknown flag exits 2, and a missing domain exits 2 naming the domain.

## Prove the OpenCode session concurrency cap

- **Action** — Run `python3 -m unittest tests.test_session_concurrency_limit -v` and `bmoi dot_config/opencode/plugins/session-concurrency-limit.js`, then confirm the live copy matches with `cmp`.
- **Expected** — Seven tests pass, bmoi reports one file checked with exit 0, and `cmp` prints nothing.
- **Action** — Send one prompt in any OpenCode session, wait for the turn, then read `~/.local/state/opencode/concurrency/`.
- **Expected** — `last-load.json` names the service PID with `max` 3 by default, and `events.log` shows one `acquire <slot> <session>` line per primary model call followed by a `release` line for the same slot; `title`, `compaction` and `generate` requests add none.
- **Action** — Set `OPENCODE_MAX_CONCURRENT=1` in the service environment, restart it, and open two sessions that both prompt.
- **Expected** — The second session waits and logs `waited ...s for slot 0`, only one session streams at a time, and after 10 minutes of waiting the second logs `no slot ... proceeding anyway` and runs rather than hanging.

## Agent CPU guard

- **Action** Run `agent-cpu --status` after starting an agent, then run
  `agent-cpu --run sh -c 'taskset -pc $$'`.
- **Expected** After one scan the service reports active with zero outside.
  On 12 logical CPUs the shell reports 3–11. Desktop processes keep all CPUs.
