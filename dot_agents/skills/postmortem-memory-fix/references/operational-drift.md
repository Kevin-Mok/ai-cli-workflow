# Operational drift and resource limits

Use these reviewed findings to compare a failure with prior evidence. Check applicability and diagnostics before choosing a remedy; keep its verification scope and limits explicit.

## local-gpg-agent-pinentry-stuck

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: `pass show`/`pass edit` prints a `gpg:` line then hangs forever with no pinentry prompt; `gpg -d` reports `public key decryption failed: Timeout`.
- Applicability: GnuPG 2.4 gpg-agent serving one pinentry at a time, with a `pinentry-curses`/`pinentry-tty` child left behind after its parent pass/gpg process was killed or its terminal closed.
- Diagnostic checks: Run `pgrep -a pinentry` and `ps -eo pid,ppid,etime,tty,args | grep -E 'gpg -d|pinentry'`. An orphan has tty `?`, a long elapsed time, gpg-agent as parent, and usually sits beside a hung `gpg -d`.
- Remedy: Kill the orphan pinentry and its hung gpg/pass tree, then `gpgconf --kill gpg-agent`; the agent restarts on demand. Stored repair: `executable_fix-gpg-agent-pinentry-stuck.sh`.
- Verification evidence: `pgrep -a pinentry` clean, `gpg-connect-agent 'KEYINFO --list'` answered, and the user confirmed the next `pass edit` prompted and opened.
- Limitations: Verified on GnuPG 2.4.4 with pinentry-curses in a GNOME session. Does not cover GUI pinentry hangs, other agent lock owners, or pinentries spawned before a systemd agent restart. `pinentry-curses` still hangs indefinitely when invoked without a tty.

## local-gpg-default-key-expired

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: Every gpg or pass command prints `gpg: Warning: not using '<KEYID>' as default key: Key expired` followed by `gpg: all values passed to '--default-key' ignored`.
- Applicability: `~/.gnupg/gpg.conf` sets `default-key` to a secret key past its expiry date while a valid pass key exists.
- Diagnostic checks: Compare `gpg -K --keyid-format LONG` expiry state with the `default-key` line and with the `.gpg-id` recipients.
- Remedy: Back up `~/.gnupg/gpg.conf`, then repoint `default-key` at the current valid pass key or delete the line.
- Verification evidence: `gpg --list-packets <entry>.gpg` printed `using "<current key>" as default secret key for signing` with no ignored-default warning; the user then decrypted normally.
- Limitations: This machine-local config is not chezmoi-managed, so a reinstall or restore can reintroduce an expired key. The warning is cosmetic for decryption; it never caused the separate pinentry hang.

## local-q11-base-layer-modifiers

- Status: **verified_fix**. Confidence: **confirmed** for the stored assignments. Verification scope: **runtime** VIA readback.
- Symptoms: Q11 physical Alt triggers desktop shortcuts bound to Super even though X11's modifier groups and i3 bindings agree.
- Applicability: Wired Q11 ANSI `3434:01e0`, VIA protocol 11, with Windows desired at position 2 and Alt at position 4 from left Ctrl.
- Diagnostics: Use the physical checker to identify emitted key order and compare the corresponding VIA cells on layers 0 and 2. Do not infer the switch position from the host key order alone.
- Remedy: When Win is correct and Mac still has Option and Command in these two cells, back up the original Mac values and write standard Windows and Alt keycodes to just those cells.
- Verification: Independent hardware VIA readback confirmed both base layers match and the neighboring Ctrl and third key stayed as before. The user confirmed the issue was fixed. A cold reconnect and separate physical checks in both switch positions remain open.
- Source: [Q11 Alt and Super incident](../../../../docs/postmortem/2026-11-25-keychron-alt-super.md).

## local-q11-base-layer-function-row

- Status: **verified_workaround**. Confidence: **confirmed**. Verification scope: **workaround**.
- Symptoms: Plain F4 stops exiting Vim on a Q11, while Fn+F4 works.
- Applicability: Q11 ANSI with media/system actions on the Mac base layer and F1–F12 on the Win base layer.
- Diagnostics: Compare the editor’s effective F4 mapping with the stored VIA function-row bindings. Try plain F4 in Win mode.
- Remedy: Leave the physical Mac/Win switch in Win to make F1–F12 the default.
- Verification: VIA confirmed all twelve assignments and matching Windows, Alt and F24 bindings on both base layers. The user confirmed plain F4 in Win mode. Cold reconnect and physical operation of the other function keys remain unverified.
- Source: [Q11 Vim function-row incident](../../../../docs/postmortem/2026-11-25-q11-vim-function-row.md).

## local-screensaver-launcher-mode-drift

- Status: **verified_workaround**; root-cause confidence: **confirmed**; verification scope: **workaround**.
- Symptoms: refresh stops at a changed media-screensaver target with prompt EOF even when launcher contents match.
- Applicability: Explicit installer mode0755 differs from chezmoi's executable mode0775 under configured umask002.
- Diagnostic checks: Compare source/live/rendered bytes and exact target diff, including permissions. Inspect actual managed/ignored targets before assuming a raw template will deploy.
- Remedy: When bytes agree and the permission delta is reviewed, reconcile only that exact target through chezmoi; keep the broad apply unforced and retry normal configured Fish refresh.
- Verification evidence: Target verify failed before repair and passed afterward with unchanged content. Real refresh completed all phases, exit0, with an empty private log. Installed status, original Fish startup and both focused regression checks passed.
- Limitations: Explicit reinstall can restore0755 and recreate drift; installer permission policy was not changed. Hook exclusion does not exclude ordinary executable files under the scripts directory. Do not force unknown content or permissions.
- Sources:
  - [Refresh launcher mode conflict](../../../../docs/postmortem/2026-10-20-refresh-screensaver-mode-conflict.md); reviewed hash and aliases in [sources.json](../sources.json).

## ext-buildx-install-activation

- Status: **activation_pending**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: Docker Buildx unavailable; check error omits install recovery; non-interactive sudo preflight rejects uncached credentials
- Applicability: Control-machine prerequisite installation on Ubuntu/Docker environments.
- Diagnostic checks: Check installed prerequisites to avoid duplicate installation.; Choose an available package candidate instead of assuming one package name.; Use an interactive sudo validation step when installation is authorized.
- Remedy: Use the corrected helper's explicit --install mode, then rerun --check in an authenticated terminal.
- Verification evidence: Helper regressions passed for alternative Buildx package names and uncached sudo; no system package was actually installed during implementation.
- Limitations: Code-level helper verification does not prove the control machine now has Buildx or that remote preparation/deployment ran.
- Sources:
  - [2026-10-02-buildx-prerequisite-install.md](/home/example/coding/example-client-app/docs/postmortem/2026-10-02-buildx-prerequisite-install.md) (SHA-256 `cf43ab9afa7c`; 1 alias(es), all retained in [sources.json](../sources.json)).
  - [2026-09-23-infrastructure-patch-failure.md](/home/example/coding/example-client-app/docs/postmortem/2026-09-23-infrastructure-patch-failure.md) (SHA-256 `bc27ed7ce2b0`; 1 alias(es), all retained in [sources.json](../sources.json)).

## ext-cached-integration-prerequisites

- Status: **verified_workaround**; root-cause confidence: **confirmed**; verification scope: **workaround**.
- Symptoms: optional integration cannot find postgres:16-bookworm; no-pull guard stops before container creation; cached PostgreSQL 16 alternative available
- Applicability: Isolated Docker integration intentionally prohibited from implicit image pulls.
- Diagnostic checks: Inspect local cached image tags and required major-version compatibility.; Check whether a documented image override exists.; Separate optional prerequisite failure from completed focused checks.
- Remedy: Use the explicit POSTGRES_TEST_IMAGE override with the compatible cached image; preserve the no-pull guard.
- Verification evidence: Complete infrastructure suites passed using cached postgres:16-alpine, including isolated role/restore checks; no image was pulled.
- Limitations: A different tag must satisfy the test's actual requirements; never silently pull or swap major versions to make tests pass.
- Sources:
  - [2026-10-04-vps-recovery-implementation.md](/home/example/coding/example-client-app/docs/postmortem/2026-10-04-vps-recovery-implementation.md) (SHA-256 `db3fcc8d0ae1`; 1 alias(es), all retained in [sources.json](../sources.json)).
  - [2026-10-04-vps-workflow-inspection.md](/home/example/coding/example-client-app/docs/postmortem/2026-10-04-vps-workflow-inspection.md) (SHA-256 `409c6dd1137b`; 1 alias(es), all retained in [sources.json](../sources.json)).

## ext-compose-app-parity

- Status: **unresolved**; root-cause confidence: **confirmed**; verification scope: **none**.
- Symptoms: student route returns landing page; Docker API-only mode differs from local app-serving startup; bind mount hides image-built static exports; stale static exports survive source fixes; Linux reload watcher uses BSD stat flags
- Applicability: Local Docker and host startup paths intended to expose the same combined app/API surface.
- Diagnostic checks: Compare entry points, API-only flags and served routes.; Inspect bind mounts against image-built asset paths.; Compare source freshness to static exports and reload defaults.
- Remedy: Route both paths through the canonical app-serving startup; mount only shared data, build missing/stale exports and disable unnecessary reload in that app-serving workflow.
- Verification evidence: The report documents the root causes and implemented changes, but supplies no completed before/after command results.
- Limitations: These are grounded implementation remedies awaiting independent evidence in this record. Static-only worksheet IDs remain distinct from backend-owned IDs; do not infer deployment activation.
- Sources:
  - [2026-05-28-docker-start-app-local-parity.md](/home/example/coding/example-project-2/docs/postmortems/2026-05-28-docker-start-app-local-parity.md) (SHA-256 `3369dd68289c`; 5 alias(es), all retained in [sources.json](../sources.json)).

## ext-gitea-restart-mitigation

- Status: **verified_workaround**; root-cause confidence: **supported**; verification scope: **workaround**.
- Symptoms: Gitea stalls improve after service restart
- Applicability: Temporary recovery after preserving enough evidence to distinguish upstream application stalls from proxy failure.
- Diagnostic checks: Record response latency before/after restart.; Check whether abusive or expensive requests immediately resume.
- Remedy: A scoped service restart can restore availability temporarily while root-cause work continues.
- Verification evidence: The incident report records improved responsiveness after daemon reload and restart; subsequent incident shows restart alone did not hold under renewed traffic.
- Limitations: Restart is a state reset, not a permanent repair; preserve fault evidence first.
- Sources:
  - [2026-03-13-gitea-502-bad-gateway.md](/home/example/coding/fixes/docs/incidents/2026-03-13-gitea-502-bad-gateway.md) (SHA-256 `dd01b4879d0b`; 1 alias(es), all retained in [sources.json](../sources.json)).
  - [2026-03-18-gitea-spam-induced-latency.md](/home/example/coding/fixes/docs/incidents/2026-03-18-gitea-spam-induced-latency.md) (SHA-256 `0739ee9baaa9`; 1 alias(es), all retained in [sources.json](../sources.json)).

## ext-gitea-upstream-stall

- Status: **unresolved**; root-cause confidence: **supported**; verification scope: **none**.
- Symptoms: intermittent Gitea 502; root route quick but profile hangs; healthz intermittently 20–50 seconds; single thread near full CPU
- Applicability: Self-hosted Gitea with route-specific latency where proxy and upstream are both reachable.
- Diagnostic checks: Compare root/profile/health routes locally at the upstream and through the proxy.; Capture application logs, thread/CPU state and database configuration before restarting.; Use non-destructive incident capture; invasive dumps need their own scope.
- Remedy: Investigate the application/database bottleneck; proposed upgrades, PostgreSQL migration and proxy timeout tuning require validation and are not established fixes.
- Verification evidence: Nginx was stable and direct upstream profile requests stalled; incident report calls the cause a working theory and not permanently fixed.
- Limitations: Database locking/expensive query explanations remain hypotheses; a proposed timeout change may hide symptoms without removing the bottleneck.
- Sources:
  - [2026-03-13-gitea-502-bad-gateway.md](/home/example/coding/fixes/docs/incidents/2026-03-13-gitea-502-bad-gateway.md) (SHA-256 `dd01b4879d0b`; 1 alias(es), all retained in [sources.json](../sources.json)).

## ext-missing-readme-gate-fallback

- Status: **verified_workaround**; root-cause confidence: **confirmed**; verification scope: **workaround**.
- Symptoms: executable_readme-recruiter-sync missing; README gate not executable; git log --follow requires exactly one pathspec
- Applicability: Delivery workflows in repositories that lack the documented README wrapper.
- Diagnostic checks: Inspect installed skill requirements and actual README surfaces.; Use one path per git log --follow invocation or omit --follow for multiple paths.; Report automation availability independently of content validation.
- Remedy: Apply the installed README skill's concrete manual contract checks when allowed; preserve the missing-wrapper finding and use valid history commands.
- Verification evidence: Two reports record passed manual README reviews; shell/help/link checks and diff check passed in the earlier delivery incident.
- Limitations: This does not restore automation or waive unrelated required tests. One later report still had a truncated test suite blocking verification.
- Sources:
  - [2026-09-04-commit-validation-helper-missing.md](/home/example/coding/example-client-app/docs/postmortem/2026-09-04-commit-validation-helper-missing.md) (SHA-256 `488a3f8ccacd`; 1 alias(es), all retained in [sources.json](../sources.json)).
  - [2026-09-22-readme-gate-missing.md](/home/example/coding/example-client-app/docs/postmortem/2026-09-22-readme-gate-missing.md) (SHA-256 `f48da0e0a70d`; 1 alias(es), all retained in [sources.json](../sources.json)).

## ext-reader-retry-progress

- Status: **activation_pending**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: Could not refresh unreacted tweet jump after midnight; ten-second scan restarts from midnight; reaction checks pause over four seconds; TimeoutError hidden as OSError
- Applicability: Paced Discord history/reaction scans with bounded retries and generation/selection invalidation.
- Diagnostic checks: Log exception class/status/progress instead of swallowing the cause.; Use a read-only live scan to observe timeouts and increasing checked-message progress.; Test invalidation on day/selection/reaction changes and isolation between generations.
- Remedy: Retain confirmed reacted-message IDs across failed attempts, reset progress on successful completion or relevant invalidation, and emit diagnostic context. Restart the updated bot within the operator's authorized scope before claiming activation.
- Verification evidence: Two defining RED failures preceded correction; 147 tests and Pyright passed; a read-only live scan progressed across two timeouts and found the target on attempt three.
- Limitations: The existing bot process was explicitly not restarted. A single request exceeding the ten-second budget remains a limitation; today-only selection intentionally excludes yesterday.
- Sources:
  - [2026-10-04-overnight-reader-jump.md](/home/example/coding/twitter-cap-bot/docs/postmortem/2026-10-04-overnight-reader-jump.md) (SHA-256 `e44b69235005`; 1 alias(es), all retained in [sources.json](../sources.json)).

## local-jarvis-human-reply-not-tweet

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: The reader jump targets a human chat reply as the oldest unreacted tweet even though neither the reply nor its parent has a tweet link.
- Applicability: Jarvis twitter-cap ReaderJump preview mapping in a channel where humans reply to the configured tweet source's plain chat messages.
- Diagnostic checks: Compare the live target author and `reference.messageId` with the source post content; inspect `reader_cache` for non-tweet ids in state false; confirm the reply author has `author.bot === false`.
- Remedy: Remember and scan only bot-authored preview replies so human chat replies neither make text messages eligible nor advance their reactions.
- Verification evidence: The RED test showed `posts.has` true for a plain `wtf` message plus a human reply; after the bot gate `cap.test.ts` passed 39 and the full suite passed 295 with 1 skip. A live restart dropped `1585052905935872203` from the reader cache.
- Limitations: Legacy bot preview replies must keep `author.bot` true; a bot posting without the flag is ignored. Persisted false entries disappear only on the next reconciliation scan.
- Source: [2026-12-22-jarvis-human-reply-counted-as-tweet.md](/home/kevin/linux-config/docs/postmortem/2026-12-22-jarvis-human-reply-counted-as-tweet.md) (SHA-256 `b2a0e5c868ea2e3856f14c4d4c37730bab9a16dde94e0f9e9155e2c6e213e6b1`).

## ext-recoverable-channel-activation

- Status: **activation_pending**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: inaccessible channel closes Gateway before repair; counting unavailable until channel validated
- Applicability: Bots designed to allow authorized channel replacement while online.
- Diagnostic checks: Test Gateway remains open with counting paused.; Verify replacement permissions before save/activation.; Test administrator authorization, competing repair operations and reader cancellation.
- Remedy: Keep the Gateway online in a recoverable setup state, serialize repair/dashboard operations, validate an authorized replacement and persist it only after success.
- Verification evidence: Seventy-seven offline tests, Pyright, compilation and shell syntax passed; implementation's live repair remained a manual smoke step.
- Limitations: The original remote permissions/ID fault is not diagnosed or fixed automatically. Live behavior requires activating updated code and checking authorized channel selection.
- Sources:
  - [2026-10-02-channel-recovery.md](/home/example/coding/twitter-cap-bot/docs/postmortem/2026-10-02-channel-recovery.md) (SHA-256 `e2e684e02121`; 1 alias(es), all retained in [sources.json](../sources.json)).

## local-audio-sink-mute

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: applications playing but AUX speakers silent; PipeWire services healthy and analog sink MUTED; Chrome silent while Spotify on spotify_cable is audible
- Applicability: PipeWire/PulseAudio-compatible desktop output with healthy services and active application streams.
- Diagnostic checks: Inspect service health, default sink, explicit mute state and active stream routing with wpctl/pactl.; Confirm the intended output before restarting services or changing drivers. Apps routed through a dedicated cable sink (such as Spotify on spotify_cable) bypass the default sink mute; inspect the muted app's routed sink explicitly. When the sink is muted and `$XDG_RUNTIME_DIR/audio-mute/intentional-default-sink-mute` exists, compare its mtime with `journalctl --user` lines from `audio-mute` (`🔊 Muted`) before calling it accidental: a recent match means the desktop mute key was pressed and the autofix is correctly honoring intent.
- Remedy: Clear mute on the selected default sink and route active sink inputs to it; keep diagnostic mode read-only and service restart opt-in. When the mute carries a fresh intent marker from the desktop mute key, remove that marker while unmuting, or the watcher will keep the mute in place.
- Verification evidence: Focused fake-pactl regression and shell syntax passed; live wpctl after repair showed the analog sink at the original volume without MUTED and both application streams still routed there. In the 2026-12-16 Chrome case, unmuting and raising alc897_dual_output restored audible playback, confirmed by live monitor signal capture and the user. Follow-up autofix (`fix-audio --watch` via `audio-autofix.service`, plus an intentional-mute marker from `audio-mute`) cleared an unmarked live default-sink mute while preserving an intentional toggle. Repeat on 2026-12-30: the same sink was muted by a real 17:34 `audio-mute` keypress, the healthy watcher left it alone because of the intent marker, and unmuting plus marker removal restored audio with user confirmation.
- Limitations: Healthy services and active streams alone do not prove audible physical output. This remedy requires evidence of mute/routing state; it does not diagnose every audio outage. Audible playback through a separate cable sink does not prove the default sink is unmuted. A deliberate desktop mute looks identical to the incident except for the intent marker and its journal timestamp.
- Sources:
  - [33f83e3-aux-speaker-audio.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/33f83e3-aux-speaker-audio.md) (SHA-256 `68876a67a7c5`; 2 alias(es), all retained in [sources.json](../sources.json)).
  - [Chrome silent while Spotify played through separate sink](../../../../docs/postmortem/2026-12-16-chrome-silent-muted-default-sink.md) (SHA-256 `cfd97ba4c762`; reviewed hash and aliases in [sources.json](../sources.json)).

## local-discord-krisp-music-dropouts

- Status: **unresolved**. Root-cause confidence: **hypothesis**. Verification scope: **runtime** for the local observations.
- Symptoms: Music cuts in and out in Discord while the virtual microphone receives continuous audio.
- Applicability: The sending desktop account uses the virtual mic for music with voice processing enabled.
- Diagnostic checks: Compare the cable monitor and virtual mic. Inspect the full Input Profile because Standard suppression can remain active after disabling Krisp.
- Remedy under test: Use Studio on the sending account and compare quiet and loud passages on the receiving account.
- Verification evidence: Music initially improved with Krisp off, then cut out again. Two local probes carried continuous signal. Discord remained attached to the virtual mic after switching to Studio.
- Limitations: Listener continuity with Studio, reconnect behavior, and network delivery are unverified.
- Source: [Discord audio dropouts](../../../../docs/postmortem/2026-11-30-spotify-discord-audio-dropouts.md).

## local-spotify-cable-missing-playback

- Status: **verified_fix**. Root-cause confidence: **confirmed**. Verification scope: **runtime**.
- Symptoms: Discord reports no input with Spotify Virtual Mic selected while music plays.
- Applicability: Discord is linked and unmuted while Spotify plays to a different sink.
- Diagnostic checks: Compare the player's output with Spotify Cable, then measure the cable monitor and named microphone.
- Remedy: Play Spotify through the player routed to Spotify Cable. Keep Discord on the named microphone.
- Verification evidence: The named mic was silent with the desktop player on analog. Both monitor and mic carried signal with Firefox as the sole cable input, and the user confirmed audio was working.
- Limitations: The native player move, reconnect behavior, and network encoder bitrate were not verified.
- Source: [Spotify virtual mic incident](../../../../docs/postmortem/2026-11-30-spotify-virtual-mic-no-input.md).

## local-pipewire-muted-capture-stream

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: A linked virtual audio path captures only silence with unmuted sink and source nodes.
- Applicability: PipeWire capture probes through PulseAudio compatibility with confirmed graph links and a known signal.
- Diagnostic checks: Identify the recorder source-output by PID and inspect its mute flag. Capture into a file or continuously drain the recorder while playback runs.
- Remedy: Use a dedicated recording client and unmute only its source-output. Restore the initial stream mute during cleanup.
- Verification evidence: A file-backed probe and Discord Mic Test both received the cable tone. Idle and unrelated analog playback stayed silent.
- Limitations: Verifies local capture. The origin of the saved mute state and delivery to remote listeners were not established.
- Sources:
  - [2026-11-25-desktop-audio-access.md](/home/kevin/coding/virtual-mic/docs/postmortem/2026-11-25-desktop-audio-access.md) (SHA-256 57ddc7e2c322; one alias in [sources.json](../sources.json)).

## local-pipewire-remap-silent-monitor-fallback

- Status: **verified_workaround**; root-cause confidence: **supported**; verification scope: **workaround**.
- Symptoms: A named PipeWire remap source goes silent after reconnect while its underlying sink monitor still carries signal.
- Applicability: A Pulse-compatible app capture stream consuming a virtual sink monitor through a remap source.
- Diagnostic checks: Compare signal at the sink monitor and named capture source with unmuted probe streams. Identify the app recording stream by comparing before and after the app opens its capture.
- Remedy: Move only the identified app capture stream directly to the sink monitor. Repeat if the app recreates its capture on the silent source.
- Verification evidence: The monitor carried signal in all 60 one-second samples with Chrome attached, and an iPad listener confirmed the currently playing song.
- Limitations: The remap failure was not repaired. A reconnect can require identifying and moving a new capture stream.
- Sources:
  - [2026-11-25-spotify-mic-silent-with-chrome-playback.md](/home/kevin/coding/virtual-mic/docs/postmortem/2026-11-25-spotify-mic-silent-with-chrome-playback.md) (SHA-256 bdb2d0602c7c; one alias in [sources.json](../sources.json)).

## local-usb-mic-card-profile-off

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: USB microphone LED lit and listed by `lsusb`/`arecord -l`; no capture device in OBS; no microphone source in `pactl list short sources` or `wpctl status`
- Applicability: PipeWire/WirePlumber host with a healthy USB microphone card whose active profile is `off`, so the graph exposes no source.
- Diagnostic checks: Confirm the kernel and ALSA layers with `lsusb` and `arecord -l`, then check `pactl list short sources` and the card's `Active Profile` in `pactl list cards`. A card present in `pactl list cards short` with `Active Profile: off` and no matching `alsa_input` source is the signature.
- Remedy: Set the card profile that provides capture, for example `pactl set-card-profile <card> pro-audio`, then confirm the `alsa_input` source exists. Recording apps only need a device-list refresh or a source property reopen.
- Verification evidence: The Snowball card reported `Active Profile: off` while ALSA exposed `card 1: Snowball` capture. After setting `pro-audio`, `alsa_input.usb-Blue_Microphones_Blue_Snowball_2044BAA00NJ8-00.pro-input-0` appeared, a 3-second `arecord -D pipewire` probe had peak amplitude 746, and WirePlumber persisted the profile in `~/.local/state/wireplumber/default-profile`.
- Limitations: Verified on one host with one USB microphone. The probe proves non-zero capture, not audio quality or gain. Cards without a `pro-audio` profile need the profile that exposes sources. State reset or a WirePlumber policy change can restore `off`.
- Source: [Blue Snowball capture device missing](../../../../docs/postmortem/2026-12-23-snowball-card-profile-off.md) (SHA-256 `e47fbc35ece3`; one alias in [sources.json](../sources.json)).

## local-mime-drift-reconcile

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: refresh-config cannot open /dev/tty for MIME overwrite choice; FNLB association references removed desktop entry
- Applicability: Tracked versus installed MIME association drift causing a noninteractive ChezMoi prompt.
- Diagnostic checks: Read the actual tracked and live association and installed desktop identifier.; Run a target-scoped dry-run after reconciling the owned choice.
- Remedy: Align the tracked association with the intended installed desktop identifier; retain unforced conflict protection on the broad apply.
- Verification evidence: Focused association regression, target dry-run and full refresh all passed; refresh emitted REFRESH COMPLETE.
- Limitations: Earlier exact-target deployment only proved task-local deployment while full refresh remained incomplete. Future unrelated MIME choices still require reviewed ownership.
- Sources:
  - [2026-08-19-refresh-config-noninteractive-mime-prompt.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-08-19-refresh-config-noninteractive-mime-prompt.md) (SHA-256 `1ed007e686d3`; 2 alias(es), all retained in [sources.json](../sources.json)).

## local-mime-private-attribute-drift

- Status: **verified_workaround**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: `refresh-config` imports `.config/mimeapps.list` and changes `private_mimeapps.list` to `mimeapps.list` in source.
- Diagnostics: Compare imported content, original source backup, and live permissions. Matching bytes with live mode `0664` indicate permission drift in the observed case.
- Remedy: Preserve the imported bytes under the private source name, apply the MIME target to restore `0600`, then run the full refresh.
- Verification: The target retained the tracked bytes and the private name, and the second `refresh-config` reported `REFRESH COMPLETE` without reimporting it.
- Limitations: This corrects the current host state. Future live permission drift can trigger the helper's import path again.
- Source: [MIME source attribute incident](../../../../docs/postmortem/2026-11-22-refresh-mime-source-attribute.md).

## local-time-bound-constant-drift

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: time-bound progress helper declares an event ended early; stale season label and date constants
- Applicability: Helpers depending on an externally changing fixed schedule.
- Diagnostic checks: Freeze the clock at an incident date.; Compare label, start and end values together against the intended schedule.
- Remedy: Update the related schedule literals together and exercise boundary dates through the real language entrypoint.
- Verification evidence: The deterministic Fish test confirms the corrected active label and schedule through the intended final active day.
- Limitations: The incident proves the stated historical schedule correction, not the current external schedule. Future values require current authoritative evidence.
- Sources:
  - [2026-08-04-fn-progress-stale-season-date.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-08-04-fn-progress-stale-season-date.md) (SHA-256 `6151f4584b44`; 2 alias(es), all retained in [sources.json](../sources.json)).

## ext-reader-event-cache-latency

- Status: **activation_pending**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: Daily count publication waits for reaction/history scans; Successful scans erase cached positive reactions; Reader removal during history is overwritten by stale membership; Slow successful reconciliation immediately rescans
- Applicability: Discord reader features sharing accounting/routing coordination with bounded REST scans and sticky status publication.
- Diagnostic checks: Measure history, fetch and membership requests on cold/warm/live-event paths.; Hold history/fetch while applying reader additions/removals/deletions and selection changes.; Advance the clock during a successful scan beyond the reconciliation interval.; Verify live accounting and another server progress during network waits.
- Remedy: Keep scoped ID-only membership across successful warm updates, apply targeted events and treat persisted state as provisional after offline gaps. Run scans/publication outside routing and accounting locks; fence history snapshots and results with mutation versions. Start reconciliation cooldown at successful completion; merge complete quota history with live-send protection, deletion tombstones and reset guards. Separate fast edits from post-driven sticky relocation.
- Verification evidence: Defining RED-to-GREEN cache, live recovery and independent-review race regressions; 187 offline tests and cached Pyright passed. Synthetic warm and reader-add paths dropped from 51/52 reads to zero; cold work unchanged.
- Limitations: No live API or runtime restart performed. One-second publication is a healthy-path target, not a Discord latency guarantee. Periodic reconciliation still needs REST work and a request exceeding its two-minute budget can prevent progress.
- Sources:
  - [2026-10-06-count-update-latency.md](/home/example/coding/twitter-cap-bot/docs/postmortem/2026-10-06-count-update-latency.md) (SHA-256 `e20c6026f866`; 1 alias(es), all retained in [sources.json](../sources.json)).

## local-native-title-current-intent

- Status: **verified_workaround**; root-cause confidence: **confirmed**; verification scope: **workaround**.
- Symptoms: Kitty title describes a historical task quoted in session-review output while Codex works on the review itself.
- Applicability: Native Codex thread-name terminal titles after pasted historical output or a changed task.
- Diagnostic checks: Compare native name, Kitty title and actual current work; inspect the live request and title-call records before changing terminal settings.
- Remedy: Correct the identified native task name. Require current-intent title checkpoints at turn/resume/compaction entry and before substantive progress updates; discover deferred native title tools.
- Verification evidence: Native rename returned `Verify Second Brain sessions`; Kitty ls showed the same name with its activity glyph, exit 0. Strengthened instructions were deployed by refresh-config (exit 0), matched installed bytes, and passed independent reasoning review.
- Limitations: Title transport is verified; future instruction compliance remains a manual smoke check. Existing processes may retain old instructions. No polling or independent enforcement was added.
- Source: [Stale Codex title from a pasted session report](../../../../docs/postmortem/2026-10-08-stale-codex-task-title.md).

## local-notification-approval-event-queue

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: spoken task titles repeat during work without completion events; detached workers queue behind the playback lock.
- Applicability: Codex notification event-policy changes involving completion notify and already-loaded permission hooks.
- Diagnostic checks: Correlate task-complete counts with escalation requests; inspect same-user exact helper event-play workers only.
- Remedy: Gate on agent-turn-complete before resolving identity, remove the permission handler, stop enqueueing before cancelling revalidated owned detached audio groups, then restore prior activation. Loaded old hooks need the runtime gate.
- Verification evidence: 37 focused and 138 broader tests pass; private Dunst and type checks pass. Refreshed bridge handled ten permission calls silently with zero workers left queued.
- Limitations: Subjective future completion playback remains manual. A serialization lock prevents overlap but does not suppress obsolete event queues.
- Sources:
  - [2026-10-08-notification-permission-audio-flood.md](/home/example/linux-config/docs/postmortem/2026-10-08-notification-permission-audio-flood.md) (SHA-256 `a75ba67aec3c`; one alias retained in sources.json).

## local-notification-missing-clip

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: visible notification popups with neither clip nor speech; selected MP3 points to an absent checkout asset.
- Applicability: local clip-then-speech sequences that validate the selected MP3 before synthesis.
- Diagnostic checks: run installed `status --details`, inspect selected file existence and timestamped errors, and compare installed versus checkout copies. Check desktop mute separately rather than inferring speaker health from service status.
- Remedy: use the existing `set` command with an existing local clip outside the checkout, then `preview --title` to exercise both stages. A path correction needs neither a voice reinstall nor daemon restart.
- Verification evidence: installed status RED exit 1 then GREEN exit 0; offline Piper check and real preview exited 0. User confirmed both stages audible. Installed silent probes passed 14/14 notification and 6/6 question cases; independent accepted-question probe passed.
- Limitations: asset removal operation unknown; fixture playback proves routing rather than hardware output. User confirmed the real preview; a later natural event remains separate acceptance.
- Source: [Notification speech blocked by a missing clip](../../../../docs/postmortem/2026-10-16-notification-missing-clip.md).

## local-ubs-unattended-wallpaper-mount

- Status: **activation_pending**; root-cause confidence: **supported**; verification scope: **code**.
- Symptoms: wallpaper missing at i3 login, restored by manual `ubs`.
- Applicability: desktop assets live on a disk mounted through interactive sudo during graphical startup.
- Diagnostics: resolve the wallpaper symlink, inspect fstab and the mounted UUID, then check i3 PATH and noninteractive sudo authentication. A configured hook and compositor process do not prove wallpaper success.
- Remedy: use `scripts/enable-ubs-boot-mount.py` to preview and persist a UUID-based nofail systemd automount, with conflict refusal and fstab backup. Authenticate once in a terminal; preserve the current mount and sudo policy.
- Verification: two defining tests RED then GREEN; existing startup/pywal regression scripts passed. Actual host preview confirms the missing entry and sudo requires a password.
- Limitations: no privileged apply or fresh boot performed; wallpaper acceptance remains pending.
- Source: [UBS wallpaper startup](../../../../docs/postmortem/2026-10-20-ubs-wallpaper-startup.md).


## local-weather-epoch-hour-and-refresh

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: UTC hour flooring skips half-hour-zone current forecasts; mount-only dashboards keep stale data.
- Applicability: Hourly source selection with epoch timestamps and freshness-limited feeds in open browser tabs.
- Diagnostic checks: Reproduce Kolkata16:40 and execute the real page effect under a controlled clock/network/document lifecycle.
- Remedy: Select the latest supplied forecast instant at or before now. Refresh periodically and on visible-tab resume, prevent overlap, bound requests, clear expired data and clean up abort controllers/listeners/timers.
- Verification evidence: Reproductions RED,36 route+4 effect cases GREEN; typecheck/build passed. Deployment metadata and live API/desktop/mobile checked.
- Limitations: Controlled effect tests do not establish a ninety-minute unattended browser soak.
- Source: [Weather selection and refresh](/home/kevin/coding/scrape-weather/.worktrees/weather-app/docs/postmortem/2026-10-20-hour-selection-and-refresh.md) (SHA-256 `a70c4c1ebde8`; reviewed alias in [sources.json](../sources.json)).

## local-package-candidate-refresh

- Status: **verified_fix**; confidence: **confirmed**; verification scope: **code**.
- Symptoms: a successful Chrome upgrade is rejected against a candidate saved before apt update.
- Applicability: APT updaters comparing installed and repository versions.
- Diagnostics: simulate candidate advancement on metadata refresh, cached equality, newer installed versions and incomplete upgrades.
- Remedy: refresh before candidate selection/display and decision; re-read after installation; compare using dpkg Debian ordering and accept installed >= candidate. Label read-only cached checks explicitly.
- Verification: eleven updater cases and Bash syntax checks pass after RED. Live installed/candidate both156.0.8078.47-1; binary reports156.0.8078.47.
- Limits: no second privileged update or browser relaunch by the agent; configured repository availability and pinning determine the candidate.
- Source: [Chrome updater follow-up](../../../../docs/postmortem/2026-10-20-chrome-updater-silent-exit.md).

## local-ubs-repeat-without-shell-exports

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: UBS skips fast keyboard repeat without Fish exports.
- Applicability: i3 starts ubuntu-start directly before shell exports exist.
- Diagnostics: execute startup with missing, empty, partial and full repeat exports; inspect xset arguments and live X11 settings.
- Remedy: default absent/empty XSET_DELAY and XSET_RATE independently to 200/90; preserve overrides and the optional-command guard.
- Verification: defining regression RED then GREEN, four shell regressions and syntax passed; scoped refresh installed the correction; live checks confirmed defaults and partial/full overrides, restoring 200/90.
- Limitations: fresh i3 login and physical typing remain untested; requested rate 60 reports 62 on this server, so compare command arguments separately from effective rates.
- Source: [UBS keyboard repeat](../../../../docs/postmortem/2026-10-21-ubs-key-repeat.md).

## local-i3blocks-neighbor-theme-color

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms/applicability: i3blocks label differs from neighboring text despite inheriting the global default.
- Diagnostics: compare global bar color with neighboring helpers and wal color7.
- Remedy: use the same wallpaper theme color; preserve readable fallback if the palette is unavailable.
- Verification: defining RED, successful refresh and installed output #d0bce2 matching wal color7.
- Limitations: rendered screenshot comparison remains manual.
- Source: [Notis theme color](../../../../docs/postmortem/2026-10-21-notis-theme-color.md), SHA-256 `ce3b8711656b014f31a740873edebcd486fb92613b9082b676ebca0415130792`.

## local-vesktop-dm-notification-identity

- **status**: verified_fix
- **symptoms**: Discord sender-only direct messages display without speech.
- **applicability**: Dunst callbacks for the observed Vesktop desktop client.
- **diagnostics**: Inspect appname and nonblank title/body without printing message content; compare both Dunst route and parser.
- **confidence**: confirmed
- **remedy**: Route exact vesktop appname to the shared callback and allow nonblank visible sender/body when no channel suffix is present.
- **verification**: Unit RED/GREEN, isolated Dunst DM speech-only regression and installed synthetic WAV playback.
- **verification_scope**: runtime
- **limitations**: Appname is routing metadata, not authentication. Other clients need observed metadata. Non-message Vesktop notifications can also speak. Subjective listening and a new real incoming DM remain manual.
- **Report**: [2026-10-21-discord-dm-speech.md](../../../../docs/postmortem/2026-10-21-discord-dm-speech.md)

## local-scheduled-screensaver-visibility

- Status: verified_fix; confidence: confirmed; verification scope: runtime (isolated X11).
- Symptoms: the daily timer wakes displays successfully but playback ends within two seconds when browser coverage is absent; standard inactivity later blanks displays.
- Applicability: explicit scheduled X11 media playback beside conservative browser-gated idle activation.
- Diagnostics: inspect timer last-run, service-step status, preview lifetime, bridge availability and blanking/DPMS timeouts. Distinguish physical-input dismissal from successful duration acceptance.
- Remedy: use manual-preview policy for the explicit schedule, retain locked-session checks and idle safety, and hold connection-scoped XScreenSaverSuspend only during playback. Clear an already active server blank with XForceScreenSaver(ScreenSaverReset) after acquiring inhibition. Close/release in finally; never persistently disable global DPMS to hide the failure.
- Verification: eight timer and 58 broader tests passed. Isolated Xvfb verifies inhibition beyond the configured timeout, automatic blanking after exception cleanup and unchanged settings. Deployed sources matched; real playback entered three items but physical input ended duration probes.
- Limitations: real uninterrupted duration and next-morning hardware acceptance remain unobserved. Forced blanking and lockers retain control. Newly detected browser video or user input may dismiss playback.
- Source: [Morning blackout](../../../../docs/postmortem/2026-10-22-screensaver-morning-blackout.md); exact hash/alias in sources.json.

## local-discord-direction-isolates

- **status**: verified_fix
- **symptoms**: Discord channel/server metadata is spoken as part of the sender; browser channel notifications miss speech.
- **applicability**: Discord desktop notification titles containing Unicode direction isolates, including observed Vesktop metadata.
- **diagnostics**: Inspect title codepoints and app routing; U+2068 before # prevents the literal channel delimiter and triggers the Vesktop DM fallback.
- **confidence**: confirmed
- **remedy**: Remove U+2066–U+2069 before visible-text parsing; keep full suffix validation before speaking sender says message.
- **verification**: Unit83 and private Dunst1 pass after expected RED; type check0. Installed isolated Vesktop channel WAV1/MP3 0, both excluded bot probes silent. Source/live bytes match after refresh and activation.
- **verification_scope**: runtime
- **limitations**: Subjective listening and a new real incoming notification remain unobserved. Same-format apps can match; broader suite has unrelated socket and path-fixture failures.
- **Report**: [Discord direction isolates](../../../../docs/postmortem/2026-10-22-discord-direction-isolates.md)

## local-dunst-overlapping-audio-rules

- **status**: verified_fix
- **symptoms**: The same Vesktop channel notification is spoken twice.
- **applicability**: Dunst1.9.2 configurations with multiple matching script rules.
- **diagnostics**: Compare exact-client channel notifications against generic format fixtures; each matching rule invokes its script.
- **confidence**: confirmed
- **remedy**: Use one shared audio callback and classify in Python; avoid text deduplication that suppresses legitimate separate deliveries.
- **verification**: Private daemon RED observed22 instead of21 playbacks. GREEN unit83/private daemon1/type0; installed Vesktop channel WAV1, excluded bots WAV0, no MP3.
- **verification_scope**: runtime
- **limitations**: Synthetic installed acceptance; subjective listening and next real incoming message remain manual. Global callback starts for unrelated displayed notifications but returns without playing.
- **Report**: [Discord speech and duplicate callbacks](../../../../docs/postmortem/2026-10-22-discord-direction-isolates.md)

## local-mpv-nonlinear-speech-volume

- **status**: verified_fix
- **symptoms**: Notification TTS dominates streaming audio; a linear percentage assumption makes attenuation too strong.
- **applicability**: Local Ryan notification speech played through mpv software volume.
- **diagnostics**: Compare live sink-monitor loudness and actual mpv-rendered PCM; silent per-stream captures do not establish silence.
- **confidence**: confirmed
- **remedy**: Use native mpv software gain only for speech WAVs, persist a validated0..100 setting atomically, and keep the user-selected75 default. Do not alter browser, system or intro-clip volume.
- **verification**: Actual rendering at100=-16.08LUFS and50=-34.13LUFS; installed set/query and one WAV at50 verified. User selected75 and confirmed replay.85 tests/type0; installed saved/fresh queries75 and source/live match after refresh.
- **verification_scope**: runtime
- **limitations**: Fixed gain cannot track future stream loudness. Exact Vole Twitch slider unavailable. Earlier broad suite retains unrelated socket/path-fixture failures.
- **Report**: [Discord speech volume calibration](../../../../docs/postmortem/2026-10-22-discord-direction-isolates.md)

## local-chezmoi-preserved-target-activation

- **status**: verified_workaround
- **symptoms**: refresh-config succeeds but tracked tmux bindings remain absent from live config
- **applicability**: Chezmoi migration-preserved targets excluded by .chezmoiignore.
- **diagnostics**: Check exact deployed behavior and whether the target appears in chezmoi ignored or migrationPreservedTargets.
- **confidence**: confirmed
- **remedy**: For an authorized small change, merge only its binding block into the preserved live target and reload; preserve unrelated local content and ownership.
- **verification**: refresh-config exit 0; filtered ignore membership confirmed; targeted merge and live tmux bindings verified in root and both copy-mode tables.
- **verification_scope**: runtime
- **limitations**: This does not make preserved targets managed; future changes still require explicit reconciliation.
- **Report**: [Terminal selection activation](../../../../docs/postmortem/2026-10-22-terminal-helper-path-probe.md)

## local-dunst-fixture-display-capacity

- **status**: verified_fix
- **symptoms**: New positive notification fixture does not start audio although its parser passes.
- **applicability**: Private Dunst regression suites with bounded notification_limit and retained muted popups.
- **diagnostics**: Check notification_limit and prior displayed fixture count before treating absent callback playback as a parser failure.
- **confidence**: confirmed
- **remedy**: Close prior fixture popups before a new independent positive block; preserve queue/suppression assertions and production limits.
- **verification**: Private regression expected22/observed21 before fixture drain; after close-all, one test passed with tweet/link and link-only assertions intact.
- **verification_scope**: runtime
- **limitations**: Private daemon fixture repair only; never close user desktop notifications to make a test pass. Full refresh remains blocked on unrelated permission drift.
- **Report**: [Discord embed verification](../../../../docs/postmortem/2026-10-22-discord-embed-history-access.md)
## local-i3bar-layout-startup-recovery

- Status: **verified_fix**; root-cause confidence: **supported**; verification scope: **runtime**.
- Symptoms: standalone adaptive status output is correct, but the running i3bar retains unadapted text after reload.
- Applicability: i3bar status filters initialize font/X resources and query live i3 IPC during configuration reload.
- Diagnostic checks: Compare actual bar screenshot with standalone output under the running helper's environment; test transient initialization failure and recovery.
- Remedy: Preserve raw status output during failure and retry initialization on later updates. Restart an unchanged status command when its script changes; confirm the running bar rather than only a separate process.
- Verification evidence: Executable transient-startup RED/GREEN, ten layout tests, unchanged media regressions, installed-source identity and final screenshot with centered volume and ellipsized title.
- Limitations: The exact live initialization exception was not captured; the permanent-fallback defect was reproduced. Workspace buttons can exceed physical display capacity.
- Sources: [4K bar inspection](../../../../docs/postmortem/2026-10-22-4k-bar-inspection.md).

## local-i3blocks-busy-wheel-queue

- Status: **verified_fix**; confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: i3blocks1.4 drops rapid wheel input while the block subprocess runs.
- Applicability: interactive blocks behind that scheduler; controller locks alone cannot recover missing events.
- Diagnostics: compare actual X11 wheel count against the persisted target; test scheduler delivery separately from concurrent controller calls.
- Remedy: serially queue the DP-2 Redshift wheel events in the existing status wrapper before scheduler dispatch; retain result/error output and signal refresh; forward other input unchanged.
- Verification: executable rapid-click RED/GREEN, then eight25-ms real bar events applied eight steps; preset, reset and ignored clicks passed. Original target, pointer and focus restored.
- Limitations: physical input and crowded live workspaces remain manual; scope is the wrapped DP-2 bar.
- Source: [Redshift live activation](../../../../docs/postmortem/2026-10-29-redshift-live-activation.md).

## local-vesktop-transparent-shading

When ClearVision wallpaper lacks dimming, inspect final Quick CSS important overrides and enabledThemes before changing upstream CSS. A transparent background-shading defeats the overlay; keep one full theme enabled. Configuration RED/GREEN and applied bytes prove settings only; reload and cold-launch visual checks remain required. Evidence: 2026-11-07-vesktop-theme-dimming.md; activation_pending.

## local-screensaver-fullscreen-motion

- Status: verified_fix; confidence: confirmed for the false-quiet mechanism; verification scope: runtime.
- Symptoms: the idle screensaver interrupts visible fullscreen playback.
- Applicability: X11 screensaver policies that require any sampled non-bar pixel change to reset inactivity.
- Diagnostics: inspect the journal for automatic readiness and distinguish measured physical idle from measured screen quiet. Reproduce a single small color change on a 4K frame at the quiet deadline.
- Remedy: mask the actual i3bar geometry, then compare native-resolution color frames. Keep physical input independent.
- Verification: the 4K pixel regression failed before the comparator change and passed afterward. All 70 Python screensaver tests passed on 4K Xvfb; installed detector matched source and the user service reported active quiet suppression.
- Limitations: the original pixel sequence and uninterrupted live YouTube playback were not observed. Movement between sampled frames is invisible.
- Source: [Fullscreen YouTube interrupted by screensaver](../../../../docs/postmortem/2026-11-17-screensaver-fullscreen-motion.md).

## firstmate-opencode-v2-plugin-port


- Status: **verified_fix**; confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: OpenCode v2.5.1 shows all five firstmate `fm-primary-*.js` plugins as failed, local; the server log records `SchemaError(Missing key at ["default"])` per load.
- Applicability: Firstmate OpenCode adapter plugins under any OpenCode v2 host; V1 named-export plugin shapes never run under V2.
- Diagnostics: grep `~/.local/share/opencode/log/opencode.log` for `failed to load plugin` with the Missing-key-default cause; prove candidate ports in a scratch `.opencode/plugins` location via `GET /api/plugin` before touching the real checkout.
- Remedy: port each plugin to the V2 default-export shape (`{ id, setup(ctx) }`) with hooks on the context (`tool.execute.before`, `event.subscribe`, `session.prompt`); install with the one-command script that backs up the V1 files first.
- Verification: all five ports loaded `active` in a scratch location on the live v2.5.1 server - five loading log lines, zero failures, `/api/plugin` status active.
- Limitations: uncommitted local edit to the firstmate repo until landed upstream; V1 originals backed up under `data/fixes/opencode-v2-plugins/backup-*/`; a future bash tool rename makes the seatbelts fail open.
- Source: [OpenCode v2 plugin port](../../../../docs/postmortem/2026-12-12-opencode-v2-plugin-port.md).


## local-zai-coding-plan-key-type


- Status: **verified_fix**; confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: every OpenCode request on `zai-coding-plan/*` fails with `Insufficient balance or no resource package` (code 1113, HTTP 429) while the subscription reads `status: VALID` and the quota endpoint reports a full allowance; `quota-axi --provider zai` may also report `provider_auth_rejected` right after a successful login.
- Applicability: Z.ai GLM Coding Plan keys used by OpenCode 2 or any client; keys created from the API Keys **Standard** tab after the 2026-10-16 key-type split.
- Diagnostics: probe `/api/monitor/usage/quota/limit`, `/api/biz/subscription/list` and `/api/coding/paas/v4/chat/completions` with the same key using plain `curl`; a 200 on the first two with 1113 on chat is a Standard key, 401 with code 1000 is a revoked key; run `zai-plan-doctor`, which classifies the answer and compares the `opencode.db` credential with the legacy `auth.json`.
- Remedy: create the key under API Keys → **Personal Coding Plan**, store it with `opencode auth login`, restart open sessions, and run `zai-plan-doctor --sync` so the legacy `auth.json` read by `quota-axi` 0.1.63 holds the active key. A Personal Coding Plan key that still answers 1113 is an account-entitlement fault for Z.ai support.
- Verification: the Personal Coding Plan key answered HTTP 200 for `glm-5.4` and `glm-5.3` where Standard keys answered 1113 on seven models; `opencode run -m zai-coding-plan/glm-5.4` completed tool calls; `quota-axi --provider zai --full` reported `zai,lite,api,fresh` after the sync.
- Limitations: Z.ai exposes no API for a key's tab of origin, so key type is inferred from the chat answer; each later `opencode auth login` writes only to `opencode.db`, so `auth.json` goes stale again until the next `--sync` or a `quota-axi` release that reads the database.
- Source: [Z.ai Coding Plan 1113](../../../../docs/postmortem/2026-12-13-zai-coding-plan-1113.md).


## local-opencode-tui-plugin-setup-spread


- Status: **verified_fix**; confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: OpenCode 2.5.1 shows `Plugin failed: ./plugins/statusline` at every launch and the statusline segments never render; the server log records `plugin operation failed` for `plugin=statusline.cli` with either `Spread syntax requires ...iterable` at setup or `src/tui.tsx: Unexpected token (79:43)` at read.
- Applicability: Any OpenCode TUI plugin (`role=cli`, `./tui` export) written against the v2 plugin context; defects stack, so each one surfaces only after the previous is fixed.
- Diagnostics: grep `~/.local/share/opencode/log/opencode.log` for `plugin operation failed` and count per run after a fresh launch; run `tsc --noEmit --jsx preserve` on the `.tsx` and ignore only module-resolution errors.
- Remedy: Never spread `sync()` (it returns a Promise) - use `context.data.session.message.list(sessionID)`; write `createMemo<Seg[], Seg[]>` in `.tsx` (a single generic parses as JSX); read the variant from `context.ui.model.current()?.variant`; select assistant messages by `type === "assistant"` with a `tokens` guard; then apply with a targeted `chezmoi apply` of the OpenCode paths.
- Verification: fresh launch after the last fix shows the last `statusline.cli` failure at log line 8624 (run `cb496a4a`) and zero after; session footer renders model, dir, branch, in/out tokens, ctx used, left percent and window size beside the built-in footer.
- Limitations: five-hour and weekly usage limits live in an internal TUI store with no plugin accessor and are omitted; `tsc` cannot resolve packages shipped inside the OpenCode binary, so it is a syntax check only.
- Source: [OpenCode statusline plugin setup spread](../../../../docs/postmortem/2026-12-14-opencode-statusline-plugin-setup-spread.md).


## local-opencode-free-flash-failover-routing


- Status: **verified_fix**; confidence: **confirmed**; verification scope: **code**.
- Symptoms: free DeepSeek Flash quota exhaustion does not switch a running top-level OpenCode session to paid Go; 5-min routing sync leaves config on free after fresh render; Quota table hides free 24h pacing limit.
- Applicability: OpenCode 2.x service plugin routing between free Flash and paid Go, `ai-pace` sync, and its Quota table.
- Diagnostics: Inspect emitted OpenCode events around quota failure (`session.execution.failed`/`session.step.failed`, usually no `session.idle`); check plugin subscription/log lines and API calls; inspect `sync_if_due` fresh-state early return before routing.
- Remedy: Subscribe failover plugin to both `session.execution.failed` and `session.idle`, log API/setup/lookup failures and stderr, release dedupe on failed model switch; route from cached `free_flash` during fresh-state sync while still skipping refresh; show used/limit pacing tokens in the free row.
- Verification evidence: The node plugin harness with fake `HOME` binaries covered setup, `session.execution.failed` handling, switch/prompt/route calls, and lookup-failure logging; fresh-state sync and table pacing regressions passed; 61 focused tests passed; deployed plugin loaded active and live table showed `26.8M/26.8M` without exceeding 120 columns.
- Limitations: The post-deployment failover event path was verified in the harness, not by forcing another live quota-failing session; error matching is heuristic; `--standalone` sessions are uncovered; OpenCode default routing later moved to pin OpenDesign 1214 eco, so free/Go switching applies only to explicit `ocf` sessions.
- Source: [Free Flash failover and routing lag](../../../../docs/postmortem/2026-12-15-free-flash-failover-and-routing-lag.md).

## local-ai-pace-free-table-token-regression


- Status: **verified_fix**; confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: `ai-pace` Quota table shows `no tokens` under `Pace tok/24h` for the `OpenCode Free` row while `--json`/`--details` report non-zero 24h free-Flash tokens summed across multiple OpenCode sessions.
- Applicability: `ai-pace` rendering of the `OpenCode Free` pool row from `free_pool` state.
- Diagnostics: Compare the table cell with `ai-pace --json` `.free_pool.tokens_24h` and `--details` `OpenCode Free pool`; check whether `render()` hardcodes the pace cell instead of calling `free_table_pace`.
- Remedy: Render summed 24h usage in the one-line free row: always `used/limit` when a 24h limit estimate exists regardless of track or exhaustion status, `N tok/24h` with usage alone, or `—` when unchecked. Keep aggregation across all OpenCode sessions in the session DB.
- Verification evidence: Multi-session DB regression failed on hardcoded `no tokens` then passed after restoring `free_table_pace`; `python3 -m unittest tests.test_ai_pace_lanes` -> 80 OK with only the unrelated pre-existing `opencode.json` deletion error; live deployed `ai-pace --plain` showed `16.2M/16.2M` under `Pace tok/24h` even while exhausted.
- Limitations: Counts only successful free-Flash `session_message` rows for model id `deepseek-v4.1-flash-free`; other models and failed rows are excluded.
- Source: [ai-pace free tokens hidden](../../../../docs/postmortem/2026-12-17-ai-pace-free-tokens-hidden.md).

## local-ai-pace-daily-allowance-semantics


- Status: **verified_fix**; confidence: **confirmed**; verification scope: **code**.
- Symptoms: `ai-pace` shows a `%/d` value that conflicts with remaining quota and reset time (for example Claude 63% left in `1d 5h` showed `6.4%/d` instead of about `51.3%/d`).
- Applicability: `ai-pace` quota table per-lane `%/d` line for Claude, Z.ai, Codex, and OpenCode Go lane rows.
- Diagnostics: Compare rendered `%/d` with `remaining_pct / days_left` from `ai-pace --json` `sustain_pct_day`; check whether the lane helper divides consumed quota by elapsed cycle days instead of remaining quota by days until reset.
- Remedy: Use `window_metric` `sustain_pct_day` (remaining percentage divided by days left) from the lane's longest configured window; keep historical cycle burn only for OpenCode Go debug/guardrail fields and do not relabel it as remaining allowance.
- Verification: Regression tests cover throttled fixture rates (`23.3`, `8.3`, `3.0`, `2.5 %/d`), the Claude 63%/29h case rendering `52.1%/d` instead of `6.4%/d`, and the zero-remaining `0.0%/d` case; 63 of 64 ai-pace lane tests passed, with the remaining error caused by unrelated pre-existing deletion of `dot_config/opencode/private_opencode.json`.
- Limitations: The displayed `%/d` is a forward remaining-pool allowance over the longest window, not quota-axi `burnMultiple` push advice or real-time spend rate.
- Source: [ai-pace daily burn semantics](../../../../docs/postmortem/2026-12-16-ai-pace-daily-burn-semantics.md).

## local-ai-pace-worst-window-burn

- Status: **verified_fix**; confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: `ai-pace` showed OpenCode Go monthly 35% left as `on pace 1.1x` while `quota-axi` reported monthly `2.47` ahead, and 5h session windows did not drive lane pace or throttle status.
- Applicability: `ai-pace` lanes with multiple windows (5h/7d/30d), especially OpenCode Go where local 1214 spend and live quota burn coexist.
- Diagnostics: Compare `ai-pace --json` window `burn_multiple`/`pace_source` with `quota-axi --json` `pace.burnMultiple`; check whether Go burn is overwritten by 1214-only spend and whether session windows are excluded from lane pace/status.
- Remedy: Keep the worse of live quota burn and local 1214 burn per Go window, use quota exhaustion, and compute lane pace and throttle status from the worst burn across all visible windows including 5h while preserving expiring `USE NOW` ordering.
- Verification evidence: New regressions failed on monthly burn `0.0001` instead of `2.47` and rolling burn `0.0` instead of `3.0`; `python3 -m unittest tests.test_ai_pace_lanes tests.test_ai_pace_agy` passed 91 tests with only the pre-existing missing `opencode.json` error; live `ai-pace --once --details --plain` shows OpenCode Go `Throttle`, `2.5x fast · ease off`, `30d 35%`.
- Limitations: Local 1214 spend cannot account for other Go models; live quota burn must remain authoritative when higher. Unrelated missing `dot_config/opencode/opencode.json` still errors one config test.
- Source: [ai-pace Go worst burn](../../../../docs/postmortem/2026-12-20-ai-pace-go-worst-burn.md); reviewed hash and aliases in [sources.json](../sources.json).

## local-ai-pace-early-projection-floor

- Status: **verified_fix**; confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: `ai-pace` showed Antigravity `Gemini 7d 70%` with a blank pace `—` and `On pace` after 30% of a freshly started weekly quota was burned in about 43 minutes, while `quota-axi` reported `burnMultiple: 70.9` with `projectionConfidence: "early"`.
- Applicability: `ai-pace` windows whose quota pace carries `projectionConfidence: "early"` or an early `projected_exhaustion` runway, especially multi-day weekly/monthly windows early in a cycle.
- Diagnostics: Compare `ai-pace --json` window `burn_multiple` against `quota-axi --json` `pace.burnMultiple` and `projectionConfidence`; check whether early projections are blanked entirely instead of damped with an elapsed-time floor.
- Remedy: Compute early burn against elapsed window time floored at one day for multi-day windows (or 25% of shorter windows), preserving no false throttle for nearly unused windows while showing real early burn such as 30% used in the first hour as `2.1x fast` / `Throttle`.
- Verification evidence: New regressions failed on `burn_multiple None` instead of `2.1` and expected non-throttle status; `python3 -m unittest tests.test_ai_pace_agy tests.test_ai_pace_lanes` passed 95 tests; source render showed `Antigravity ... Gemini 7d 70% 2.1x fast · ease off Throttle`.
- Limitations: The floor is a heuristic for cycle-start noise; very short high usage can still legitimately trigger throttle.
- Source: [ai-pace agy early pace](../../../../docs/postmortem/2026-12-20-ai-pace-agy-early-pace.md); reviewed hash and aliases in [sources.json](../sources.json).

## local-custom-font-window-manager-restart

- Status: **verified_fix**; confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: Pango/i3 titlebars show missing-glyph hex boxes such as `0FFF01` for newly generated custom PUA code points even though window titles carry the right code points, `fc-match` resolves the font, a fresh `pango-view` renders the glyph, and `fc-cache` reports the font installed.
- Applicability: A long-running i3 (or similar window manager owning Pango-rendered decorations) whose font was installed after the process started, especially with supplementary-plane PUA code points.
- Diagnostics: Compare a fresh `pango-view --no-display --font='<family> <size>' --text=$'\U000fff01'` render with an isolated fresh i3 against the live titlebar; inspect process start time versus font install time. Distinguish i3's Pango titlebar from Kitty tab/OSC titles by capturing the frame or testing after `i3-msg restart`.
- Remedy: Install the font and run `fc-cache -f ~/.local/share/fonts`, then restart the window manager (`i3-msg restart`) to reinitialize its Pango titlebar state; document the activation step alongside the font deployment.
- Verification: After `i3-msg restart` (same i3 PID, fresh decoration state), all three live OC titlebars rendered the custom outlined-square spinner glyph in 46px decorations with no hex boxes; `i3 -C -c ~/.config/i3/config` exited 0.
- Limitations: This is an activation requirement, not a code/font defect; an untouched running window manager cannot pick up the new font state without restart. Existing Kitty titles refresh automatically because the plugin updates the X11 title.
- Source: [Pango titlebar custom spinner glyph tofu](../../../../docs/postmortem/2026-12-16-pango-custom-spinner-glyph-tofu.md).


## local-cava-pywal-live-repaint-restart

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: A long-running curses app watches a rewritten palette/config but bar colors do not visibly change after redefining color pairs, pre-deploy processes may lack the watcher entirely, or the repaired palette source may keep accent colors static across theme changes.
- Applicability: Long-running curses/TUI processes that reload color definitions in place, especially live theme/wallpaper watchers.
- Diagnostic checks: Compare process start times with deployment time to detect stale in-memory code.; Check whether the render loop redraws cells with the same color-pair IDs after redefining pairs; force full repaint if so.; Diff the source palette accents across wallpapers; if a readable-palette pass rewrites them to fixed values, inspect the raw per-wallpaper scheme cache instead.
- Remedy: Call clearok(True) (or equivalent full repaint) after updating color pairs, and load wallpaper-varying raw palette values when the repaired palette holds static accents; verify with repaint and palette-switch tests, deploy, and restart already-running processes once.
- Verification evidence: Repaint and raw-scheme regressions failed before their fixes and pass afterward; 17 cava tests pass, refresh-config deployed the script, cmp matched source, and a pty run of the deployed script changed SGR color codes after a simulated wallpaper palette rewrite.
- Limitations: Code and pty verification prove repaint, watcher, and raw-scheme color changes; live terminal colors still require restarting existing cava processes and observing an actual wallpaper change.
- Source: [cava pywal live redraw outage](../../../../docs/postmortem/2026-12-16-cava-pywal-live-redraw.md); reviewed hash and aliases in [sources.json](../sources.json).

## local-spotify-blank-window-recovery

- Status: **verified_workaround**; root-cause confidence: **supported** (the wedged first launch is confirmed, its trigger is not); verification scope: **runtime** and **code**.
- Symptoms: Spotify is running and its window is mapped and titled, but the window is a uniform dark rectangle (`#121212`), later launches print "Opening in existing browser session" and nothing changes, and the process survives SIGTERM.
- Applicability: Snap Spotify on X11 where the client holds its single-instance lock without ever painting, and the window drawable can be sampled; the window must be on top, because a covered window reports the covering window's pixels.
- Diagnostic checks: Capture the window screen area and read its standard deviation (blank 1-2, real UI above 20); compare renderer CPU time and wait channel against elapsed time; check whether the snap config/prefs were ever written; confirm the process ignores SIGTERM and only SIGKILL clears it; compare the cache size with the launcher's 2048MB auto-clean threshold.
- Remedy: Run `~/scripts/spotify-fix`, which kills the snap process tree with SIGKILL, runs `spotify-clean --clean-only`, relaunches through `spotify-clean`, waits for a painted window and focuses it with the case-insensitive i3 criteria `[class="(?i)^spotify$"]`; fix the workspace assignment to the same criteria, because `WM_CLASS` is `("spotify", "Spotify")` and i3 class regexes are case-sensitive.
- Verification evidence: `tests/test_spotify_fix.sh` covers help, unknown flag exit 2, healthy focus without a kill, read-only `--check`, kill/clean/relaunch/repaint, `--dry-run` without mutation, `--json` parsing, ASCII `--plain`, and launching a stopped app; reverting the focus criteria makes the test fail. Live recovery painted 60s after a forced clean (std 10 to 52) and the deployed script reported `paint_std=50.498`.
- Limitations: The paint metric is a heuristic and on-screen sampling needs the window visible; recovery takes up to 240s on a loaded machine and loses playback position; the load, swap and VRAM pressure that accompanied the wedge are not addressed.
- Source: [Spotify blank window](../../../../docs/postmortem/2026-12-31-spotify-blank-window.md); reviewed hash and aliases in [sources.json](../sources.json).

## local-snap-cache-cleanup-path

- Status: **verified_fix**; root-cause confidence: **confirmed** for overlarge disposable cache and stale cleanup path; verification scope: **runtime** and **code**.
- Symptoms: Snap desktop app startup feels slow with a multi-GB cache and an old cleanup script targeting a nonexistent non-snap database path.
- Applicability: Snap-packaged desktop apps that keep login/preferences under `~/snap/<app>/<rev>/.config` and disposable Chromium/app caches under `~/snap/<app>/common/.cache`.
- Diagnostic checks: Inspect live process arguments and snap common/current paths before trusting old cleanup paths; check cache subdirectory sizes and preserve config/prefs; measure startup logical/disk reads and CPU over a fixed window rather than relying only on window appearance.
- Remedy: Replace the stale path with a stopped-process, size-gated launcher that removes only disposable cache directories and LevelDB metadata cache under snap `common/.cache`, preserves config/prefs and `Storage`, and route window-manager and shell launch paths through it.
- Verification evidence: Cleanup regression test covered over-threshold cleanup, small-cache preservation, running-session handoff/refusal, and clean-only; live cleanup reduced cache from 23G to 142M and 10s startup reads from about 512MB logical/162MB disk to about 89-144MB/0.3-16MB; deployed script and fish function matched source, i3 syntax check passed, and startup through the deployed launcher opened logged in.
- Limitations: Scripted window-visible startup was about 0.7-1.0s before and after; the felt content-load delay was not isolated. Launch paths bypassing `spotify-clean` do not auto-clean.
- Source: [Spotify snap slow startup](../../../../docs/postmortem/2026-12-16-spotify-slow-startup.md); reviewed hash and aliases in [sources.json](../sources.json).

## local-scoped-install-executable-mode

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: installed helper exists but cannot execute after scoped deployment; permission denied or fish Unknown command file is not executable.
- Applicability: manually installing a tracked `executable_` script whose Git mode may be non-executable.
- Diagnostic checks: compare source and live `stat` modes, `git ls-files -s` mode, and exact install flags.
- Remedy: mark tracked source executable, add a test guarding source mode, and scoped-install with explicit executable mode before checking live `stat` and `cmp`.
- Verification evidence: regression test failed on `664` source mode then passed after `chmod +x`; source and live modes `775`; bytes matched; bash syntax passed.
- Limitations: full `ubuntu-start` execution was not rerun because it launches desktop applications; only mode and syntax were verified live.
- Sources:
  - [2026-12-16-ubuntu-start-installed-mode.md](/home/example/linux-config/docs/postmortem/2026-12-16-ubuntu-start-installed-mode.md) (SHA-256 `efdd30938a9e`; 1 alias(es), all retained in [sources.json](../sources.json)).

## local-jarvis-bridge-restart-drops-queued-prompts

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: Owner Discord messages get no reply after a bridge restart while turns are queued or in flight; channel history shows user messages with no bot acknowledgement and the journal shows only a service restart.
- Applicability: Serialized Discord/chat bridge processes that restart while a turn is running or prompts are queued, where the platform does not redeliver missed messages.
- Diagnostic checks: Compare channel message history with bridge journal restart timestamps and confirm no message error lines were logged.; Check whether prompts are queued only in memory and whether the restart was triggered by the in-flight turn itself.
- Remedy: Send a deterministic read-back acknowledgement before queueing, persist queued prompts to a 0600 state file and replay them on startup, post a resume command follow-up, and make bridge restart the last action of a Discord-driven turn.
- Verification evidence: Bridge tests passed 102 tests across 5 files including e2e read-back, resume, and restart-replay cases; launcher shell tests passed; caveman harness unit test passed; OpenCode and Claude live adapter probes passed; refresh-config deployed matching files and jarvis restart brought the bridge online with commands synced.
- Limitations: The in-flight turn is still lost on restart; live Discord mid-queue restart replay was not manually exercised in this session.
- Source: [Jarvis dropped queued Discord messages](../../../../docs/postmortem/2026-12-17-jarvis-dropped-discord-messages.md); reviewed hash and aliases in [sources.json](../sources.json).

## local-claude-usage-notify-null-zero-reset-alerts

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: `#usage-alert` posts Claude `reset` messages at 0%/1% used once with `reset unknown` and again when the session reset timestamp reappears, with no usage change.
- Applicability: `claude-usage-notify` handling of `resetsAt` values that become or stop being `null` for idle/unstarted windows, and bare resets when prior usage is zero.
- Diagnostics: Match journal run times to Discord post times; compare saved `resetsAt`/`used` with fresh `quota-axi --json` output; check whether alert status is `reset` while bucket and used percentage stay at zero/low.
- Remedy: Treat missing `resetsAt` values as not a reset transition, update state silently, and emit `new window` only when prior `used` is above zero; retain normal 10% threshold alerts and resets after real usage.
- Verification evidence: Two new regression tests failed before the fix; `python3 -m unittest tests.test_claude_usage_notify -v` passed 13 tests; `refresh-config` completed and live script matched source; live `--dry-run` exited 0 with no message.
- Limitations: Genuine resets from 0% used are silent until a 10% crossing; a new window already above a threshold after 0% usage reports an update rather than a reset.
- Source: [Claude usage notifier alerts on idle null-reset transitions at 0% used](../../../../docs/postmortem/2026-12-19-claude-usage-null-reset-alerts.md); reviewed hash and aliases in [sources.json](../sources.json).

## local-claude-usage-notify-reset-drift-repeat

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: usage-notify posts the same Discord quota alert every few minutes while quota usage and reset window are unchanged.
- Applicability: `claude-usage-notify` state comparisons for quota providers whose `resetsAt` timestamp drifts slightly between polls.
- Diagnostics: Compare saved provider `resetsAt` with fresh `quota-axi --json` output; inspect title text for repeated `reset`/`new window`; confirm bucket and used percentage did not change.
- Remedy: Treat parsed `resetsAt` differences within a 1-hour tolerance as the same window while still updating stored `resetsAt`; keep exact comparison for unparseable timestamps.
- Verification evidence: drift regression test failed before the fix and passed after; `python3 -m unittest tests.test_claude_usage_notify -v` -> 10 tests OK; live run and subsequent dry-run emitted no alert and state moved to latest `resetsAt`; targeted live copy matched source.
- Limitations: A genuine reset shifting `resetsAt` by less than one hour without crossing usage thresholds is treated as the same window.
- Source: [Claude usage notifier repeats the same Discord message](../../../../docs/postmortem/2026-12-17-claude-usage-notify-repeat.md); reviewed hash and aliases in [sources.json](../sources.json).

## local-opencode-glm54-limit-compaction-loop

- Status: **verified_fix**; root-cause confidence: **supported**; verification scope: **runtime**.
- Symptoms: An OpenCode session runs an automatic compaction after nearly every step, assistant text never appears, and the session ends idle as failed with `compaction.failed: Compaction summary reached the output token limit`.
- Applicability: OpenCode sessions on a provider model whose configured `limit.context` and `limit.output` are smaller than the session's base context, with `compaction.auto` enabled and a reasoning-heavy variant active.
- Diagnostics: Run `opencode session export <id>` and count `compaction` messages with their `reason` and `error` fields; compare the failed compaction's output plus reasoning tokens with the model's `limit.output` (here 1118 + 6882 equals the 8000 limit); check `provider.<id>.models.<model>.limit` and `compaction.reserved` in `dot_config/opencode/opencode.json` and review their git history.
- Remedy: Raise the provider model limits to the real model window (`zai-coding-plan/glm-5.4`: context 1000000, input 872000, output 128000 in commit `0ea5860`), reload the config, and re-run the task in a fresh session.
- Verification evidence: Post-fix session `ses_d75631ea8ffeRo22M3WvYOVsjB` on the same model and variant ran 39 assistant steps at about 99000 average context tokens with 0 compaction messages and delivered the prompt; a paired archived check with and without 4 inline images showed no compaction under the fixed config.
- Limitations: The compaction threshold arithmetic (context minus reserved minus output) is inferred from usage numbers, not from OpenCode source, and no controlled reproduction under the old limits was run. Models with a small `limit.output` remain exposed whenever compaction does run.
- Source: [OpenCode plan session compacted every step and ended with no output](../../../../docs/postmortem/2026-12-18-opencode-compaction-loop-no-output.md); reviewed hash and aliases in [sources.json](../sources.json).

## local-opencode-deepseek-flash-limit-compaction-loop

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: An OpenCode DeepSeek V4.1 Flash session runs automatic compaction every few steps while pre-compaction context stays near 67,000–108,000 and compaction messages repeat.
- Applicability: OpenCode v2.6.7 sessions on a DeepSeek V4.1 Flash model whose configured `limit` is smaller than the real catalog window; `compaction.auto` enabled and legacy `compaction.reserved` migrated to `buffer`.
- Diagnostics: Export the session and count compaction messages; compare pre-compaction context with the model `limit.context`/`limit.input`; check `models.dev` for the real context/output window; apply OpenCode v2.6.7 `inputWindow = min(input, context)`, `ceiling = inputWindow - buffer` and `summaryRoom = max(0, inputWindow - min(16000, output))`.
- Remedy: Raise the configured DeepSeek V4.1 Flash limits to the real model window (`opencode/deepseek-v4.1-flash-free` 200000/168000/32000; `opencode-go/deepseek-v4.1-flash`, `opendesign/deepseek-v4.1-flash-eco` and `opendesign/deepseek-v4.1-flash` 1000000/616000/384000) in both repo and live `opencode.json`, then start a fresh session.
- Verification evidence: OpenCode v2.6.7 source formula puts the old ceiling at 100000 and the new `opencode-go/deepseek-v4.1-flash` ceiling at 604000 with summary room 600000; 279 session compactions had pre-compaction max 108288; repo and live config matched after the change.
- Limitations: No controlled old-limit reproduction or fresh-session runtime run was performed; a future model/catalog change can reintroduce the mismatch.
- Source: [OpenCode DeepSeek Flash session compacted every few steps](../../../../docs/postmortem/2026-12-23-opencode-deepseek-flash-limit-compaction-loop.md); reviewed hash and aliases in [sources.json](../sources.json).

## local-jarvis-tweet-unfurl-query-owner

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: Owner-posted X/Twitter share links with query strings or fragments in a Jarvis tweet-unfurl channel get no Jarvis reply while other unfurlers reply; link-only posts without query strings work.
- Applicability: Jarvis Discord bridge tweet-unfurl owner-only routing where owner messages unfurl only when content is tweet links plus whitespace and the channel policy lacks agent.
- Diagnostic checks: Reproduce extractTweetLinks and isOnlyTweetLinks against the actual X share URL including `?a=...&s=...` and check whether the regex leaves query text unmatched.; Inspect owner gating in the tweet-unfurl handler, resolved channel capabilities, and bridge fallthrough when the agent capability is absent.
- Remedy: Extend the tweet-link regex to consume optional query/fragment suffixes without accepting trailing text, add owner-handler and real share URL regression tests, deploy the updated runtime file, and restart the bridge.
- Verification evidence: RED tests failed with only=false and handled=false before the fix; focused tweet-unfurl tests passed 61 tests with 0 failures; full bun test passed 174 tests with 629 expectations across 6 files; deployed source matched repo and bridge was active; a live owner post of the reported query URL received a Jarvis embed reply in the smoke channel.
- Limitations: Pre-fix messages are not backfilled; video-path query and fragment forms are covered by tests rather than separate live posts; FxEmbed availability remains an external dependency.
- Source: [Jarvis tweet unfurl ignores owner-shared X links with query parameters](../../../../docs/postmortem/2026-12-18-jarvis-tweet-unfurl-query-params.md); reviewed hash and aliases in [sources.json](../sources.json).

## local-jarvis-tweet-unfurl-original-embed

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: After Jarvis replies with an unfurled X/Twitter embed or `fxtwitter.com` link, the original user message still renders Discord's native link embed beside Jarvis's reply.
- Applicability: Jarvis Discord bridge tweet-unfurl replies where `tweet-unfurl.ts` sends a reply but never edits the source message flags.
- Diagnostic checks: Read the source message's REST `flags` and embed count plus nearby Jarvis thread replies; inspect the unfurl handler to see whether it calls `suppressEmbeds(true)` on the trigger message after sending replies.
- Remedy: Track successful reply sends per link and call `suppressEmbeds(true)` on the source message once after at least one successful reply; leave it untouched on fetch failure, sensitive skip, capability rejection, or owner agent turn, and log suppression errors as non-fatal `tweet_suppress_failed`.
- Verification evidence: RED unit tests failed with no suppression calls for successful photo/video unfurls; focused tests passed 70 tests with 184 expectations; full `bun test` passed 221 tests with 1 skip (1043 expectations across 11 files); launcher tests passed; deployed runtime matched repo and bridge restarted online; live Discord REST PATCH on reported message `1583664096828596406` returned flags 4 (SUPPRESS_EMBEDS) and 0 embeds, confirming permission to suppress another user's message.
- Limitations: Live verification suppressed the reported pre-fix message through REST rather than posting a fresh trigger message as a separate user; the `messageCreate` hook is covered by the bridge e2e test. Existing pre-fix messages other than the reported example were not backfilled; suppression depends on the bot retaining `Manage Messages`.
- Source: [Jarvis tweet unfurl leaves native embed on original user message](../../../../docs/postmortem/2026-12-18-jarvis-tweet-unfurl-original-embed.md); reviewed hash and aliases in [sources.json](../sources.json).

## local-jarvis-tweet-unfurl-quote-video-translation

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: Jarvis tweet-unfurl reply for a non-English tweet quoting a video shows only original main and quoted text with no translation; the reply is the plain fxtwitter link.
- Applicability: Jarvis Discord bridge tweet-unfurl handling where a tweet has no main video but quotes a video (quote-video), or an English main video quotes non-English text.
- Diagnostic checks: Inspect the FxEmbed payload language and media fields: main lang non-en, no main media, quoted tweet lang non-en with media.videos.; Classify with classifyResponse and inspect the unfurlOne video/quote-video branch: quote-video previously returned a link reply before any translateTweet call.
- Remedy: Route video and quote-video through the translated embed plus attached MP4 whenever the main or quoted tweet needs translation, prefer the main video then fall back to the quoted video for MP4 variants, add real-payload regression tests, deploy the runtime files, and restart the bridge.
- Verification evidence: RED regression tests failed with zero translation calls; focused tweet-unfurl tests passed 72 tests with 201 expectations; full bun test passed 254 tests with 1 skip and 1274 expectations across 12 files; deployed files matched repo via cmp and SHA-256, bridge restarted active, live runtime probe with real FxEmbed, translator, and MP4 returned both translated texts and 1735503-byte tweet.mp4 with no failure logs; jarvis test claude and jarvis test opencode passed.
- Limitations: Pre-fix Discord replies are not edited retroactively; live probe called the deployed handler and real external services without sending a new Discord message; FxEmbed and translation availability remain external dependencies and translation still fails open to original text.
- Source: [Jarvis drops translations for a non-English tweet quoting a video](../../../../docs/postmortem/2026-12-20-jarvis-quote-video-translation-missing.md); reviewed hash and aliases in [sources.json](../sources.json).

## local-jarvis-chat-image-attachments

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: In Jarvis mention chat, replying to a Discord image message or attaching an image yields a text-only reply saying no image came through even though the opencode model path can read images passed with `--file`.
- Applicability: Jarvis mention-chat subprocess turns using `opencode run` where only message text is serialized into the prompt and attachments/referenced-message images are ignored.
- Diagnostic checks: Inspect the Discord trigger message's `attachments` and `message_reference`/`referenced_message` fields; verify `chatArgv` accepts no `--file` paths and the prompt lists no attached images; run the 1214 model with `--file` on a known image to confirm vision support.
- Remedy: Collect image attachments from the trigger message and referenced message with count/size caps, accepting arrays and discord.js `Collection`/iterable values, download them to a private transient `chat-images-*` directory, pass them only to the reply call with `--file`, list filenames/sources as untrusted prompt metadata, keep extraction text-only, and clean up after the reply.
- Verification evidence: RED unit/e2e failures preceded implementation; after the follow-up discord.js `Collection` fix, full `bun test` passed 201 tests with 1 skip (894 expectations across 10 files) covering direct/referenced images including `Collection` attachments, file modes, `--file` isolation, failure skipping, and cleanup; deployed source matched repo after `refresh-config`, bridge restarted online, and runtime probes of the deployed handler with real Discord attachments and real ds-1214 calls described the image and left no temp directory.
- Limitations: The original Discord reply was not reposted during verification; the runtime probe used the deployed handler and real model without a new Discord send. Task-agent paths and pre-fix messages are not covered.
- Source: [Jarvis chat image attachments](../../../../docs/postmortem/2026-12-18-jarvis-chat-image-attachments.md); reviewed hash and aliases in [sources.json](../sources.json).

## local-opencode-service-stale-env

- Status: **verified_fix**; confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: OpenDesign setup printed success via `opencode --standalone run` while normal `opencode run` failed with `missing_api_key` / `missing or invalid authorization header`.
- Applicability: OpenCode v2 background service handling plain `opencode run`, especially after a provider key is added to an untracked env file sourced by the shell; setup scripts that mask failed first checks with a `--standalone` retry.
- Diagnostics: Inspect `/proc/<pid>/environ` for `OPENDESIGN_API_KEY` on the `opencode serve --service` process and compare its start time with key export/sourcing time; reproduce with plain `opencode run` versus `opencode --standalone run`; inspect setup output for standalone fallback masking.
- Remedy: Source the key, run `opencode service restart` so the background service inherits `OPENDESIGN_API_KEY`, validate plain `opencode models` output filtering, and run the plain `opencode run` smoke test; keep `--standalone` only as a documented fallback. `fix-opendesign-service` automates stale-service detection/restart, and the fish `opencode` wrapper calls it quietly when `.env.local` exists (`OPENCODE_AUTOFIX_DISABLE=1` opts out).
- Verification evidence: `python3 -m unittest tests.test_setup_opendesign tests.test_ai_pace_lanes -q` passed 108 tests; after service restart with the key sourced, plain `opencode run -m opendesign/deepseek-v4.1-flash-eco` printed `GO-CHECK-218` and exited 0. Recurrence on 2026-12-21: `tests.test_fix_opendesign_service` passed 7 tests and live `fix-opendesign-service --check` exited 0.
- Limitations: Restarting the shared service can interrupt commands hosted inside an OpenCode session; run setup or autofix from a terminal and reopen sessions that need the provider. Wrapper autofix only applies to fish `opencode` launches; direct binary invocations need `setup-opendesign.sh` or `fix-opendesign-service` manually.
- Source: [OpenDesign stale service](../../../../docs/postmortem/2026-12-20-opendesign-setup-stale-service.md); reviewed hash and aliases in [sources.json](../sources.json).

## local-opencode-opendesign-routing-overwrite

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: `oc` launches `opencode-go/deepseek-v4.1-flash` after the OpenCode config and handoff default were changed to `opendesign/deepseek-v4.1-flash-eco`; live `~/.config/opencode/opencode.json` reverts default, small, general, and explore models to OpenCode Go after `ai-pace` routing or `ai-pace-sync.timer` runs.
- Applicability: `linux-config` `ai-pace` OpenCode routing through the fish `opencode` wrapper and `ai-pace-sync.timer` after changing the default away from free/Go Flash.
- Diagnostic checks: Compare live `~/.config/opencode/opencode.json` against `dot_config/opencode/opencode.json`; inspect the fish `opencode` function and timer path for `ai-pace --route-opencode` and `sync_if_due`; inspect `route_knobs`/`desired_opencode_knobs` for `FREE_FLASH`/`GO_FLASH` selection.
- Remedy: Pin OpenCode default, small, general, and explore route knobs to `opendesign/deepseek-v4.1-flash-eco` regardless of the advisory free Flash pool; align editor/overflow roles, the OpenCode adapter, and routing context; keep free and Go Flash as explicit `ocf`/`ocd` overrides; apply the live `ai-pace` script and config.
- Verification evidence: A `route_opencode` regression seeded with OpenCode Go failed RED on the old code and passed after the fix; `test_ai_pace_lanes` passed 104 tests, `test_ai_pace_agy` plus `test_ai_pace_mobile` passed 19, and `test_handoff_sa.sh` passed 5/5; live `--route-opencode` and `--sync-if-due` left all four live config knobs on `opendesign/deepseek-v4.1-flash-eco`; plain fish `opencode run` returned `OPENCODE_OK` and session export showed `providerID: opendesign` with model id `deepseek-v4.1-flash-eco`.
- Limitations: Free/Go failover and lane tracking remain for explicit `ocf`/`ocd` launches; the default no longer switches automatically away from OpenDesign.
- Source: [ai-pace routed OpenCode to Go](../../../../docs/postmortem/2026-12-21-opencode-ai-pace-routed-to-go.md); reviewed hash and aliases in [sources.json](../sources.json).

## local-jarvis-dashboard-orphan-status

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: Two `📊 Daily tweet summary` dashboards stay in the monitored channel; the older copy lacks the edit marker, shows the same counts, and never disappears after later refreshes.
- Applicability: Jarvis twitter-cap sticky dashboard when a bridge restart lands between the Discord send completing and the `status` row insert, leaving a real dashboard message with no local record.
- Diagnostic checks: Compare `status` rows in `~/.local/state/jarvis/twitter-cap/guilds/<guildId>/data.sqlite3` with the dashboards visible in the channel; count dashboard messages against tracked rows; check `journalctl --user -u jarvis-bridge` for `cap: could not remove old counter` and for restart timestamps near the duplicate.
- Remedy: `Dashboard.reconcile(channel, botId)` runs once per controller before the first refresh, adopts the newest bot-authored dashboard as the tracked status row, and deletes older dashboard copies; expect `cap: adopted existing counter ...`.
- Verification evidence: Three RED cases failed with `dashboard.reconcile is not a function`; `bun test dot_local/share/jarvis` gave 289 pass, 1 skip, 0 fail (1477 expects); `cap.test.ts` 33 pass including adoption and orphan-only cases.
- Limitations: Live activation waits for the next bridge restart; delete failures outside Manage Messages keep the row and log `could not remove duplicate counter` for the next repost.
- Source: [Jarvis posted two daily tweet dashboards](../../../../docs/postmortem/2026-12-21-jarvis-duplicate-tweet-dashboard.md); reviewed hash and aliases in [sources.json](../sources.json).

## local-jarvis-sticky-bottom-reply-and-startup

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: The `📊 Daily tweet summary` dashboard sits above a member's tweet link and Jarvis's unfurl preview reply instead of being the newest channel message, with counts still correct.
- Applicability: Jarvis twitter-cap sticky dashboard after a bot-authored reply (tweet unfurl preview) posts below the summary, or after a startup reconcile adopts a summary that has newer channel messages below it.
- Diagnostic checks: Compare the channel's newest messages with the tracked `status` row; the summary is kicked only by counted messages, and unfurl replies are bot-authored so `cap.handleMessage` ignores them. Check `cap-dashboard.ts` `kick`/`request` call sites and whether `reconcile` reposts.
- Remedy: Call `CapService.noteReplyActivity(channelId)` from every Jarvis reply path in the monitored channel (both tweet-unfurl call sites in `bridge.ts`); `Dashboard.reconcile` must `noteActivity()` when the newest fetched message is below the adopted summary so one refresh reposts it.
- Verification evidence: RED `bun test cap.test.ts` failed with `TypeError: cap.noteReplyActivity is not a function`; GREEN `cap.test.ts` 36 pass and full `bun test` 292 pass, 1 skip, 0 fail (1483 expects, 13 files); `bunx tsc --noEmit` 0 errors; live restart moved the summary below the preview pair, confirmed by Discord REST newest-first order summary, preview reply, link.
- Limitations: Other bot-authored reply paths still need the same kick; startup repost only sees the newest 20 fetched messages.
- Source: [Jarvis tweet summary not at the bottom](../../../../docs/postmortem/2026-12-21-jarvis-tweet-summary-not-bottom.md); reviewed hash and aliases in [sources.json](../sources.json).

## local-software-gain-clipping-static

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: Static or distortion during loud playback at a high desktop volume; clean again after lowering the slider toward software unity; hardware mixer attenuating while software sink gain boosts above 100%.
- Applicability: PipeWire/PulseAudio desktop sinks with dB-scaled hardware mixer gain and a software sink volume that can exceed 100%.
- Diagnostic checks: Read the player stream volume and the hardware sink volume together; a boosted sink plus a loud stream is the clipping path; compare `pactl get-sink-volume <hw-sink>` with `amixer -c <card> sget Master`; a mixer far below 0 dB means loudness is being recovered in software.; Confirm the cause by lowering the desktop slider toward unity: static stopping there means software gain above full scale, not routing or capture.
- Remedy: Restore the hardware mixer to 0 dB and take loudness from that headroom; keep software sink gain at or below 100% for clean playback.
- Verification evidence: Live, 100% sink gain was quiet but clean, then hardware Master raised from raw 56 to 87 with software at 41% (−23.23 dB) preserved loudness and stayed clean, and the user reported Master 60 with Spotify 70 clean. A login helper (`set-dual-jack-audio --restore-hardware-gain`, run from `ubuntu-start`) restores the mixer because ALSA resets it on boot. Code: 37 volmix/dual-jack tests, 7 i3blocks volume tests with 18 subtests, `py_compile` and `bash -n` passed; installed copies matched sources and `amixer sget Master` read 87 at 0.00 dB.
- Limitations: Software gain above unity can still clip loud material; no limiter was added. Covers the ALC897 dual-output path only, and the clean-at-60 result is user-reported rather than measured.
- Source: [Static from software sink gain](../../../../docs/postmortem/2026-12-21-software-gain-clipping-static.md); reviewed hash and aliases in [sources.json](../sources.json).

## local-opendesign-transient-invalid-api-key

- Status: **verified_workaround**; confidence: **supported**; verification scope: **runtime**.
- Symptoms: An OpenCode OpenDesign session fails with HTTP 401 `invalid_api_key` / `Invalid or revoked API key` while the stored `OPENDESIGN_API_KEY` is present and the background service environment matches it.
- Applicability: OpenCode v2 plain `opendesign/*` sessions using the stored key when a direct upstream call and a fresh plain `opencode run` succeed; distinguishes a transient `invalid_api_key` rejection from stale-service `missing_api_key`.
- Diagnostics: Compare `OPENDESIGN_API_KEY` in `/proc/<pid>/environ` for `opencode serve --service` against `~/.config/opencode/.env.local`; run `fix-opendesign-service --check`; test the same key directly against OpenDesign `/v1/models` and `/v1/chat/completions`; run a fresh plain `opencode run -m opendesign/...` smoke test and inspect `opencode.log` for near-simultaneous 401 timestamps.
- Remedy: Do not rotate the key or restart the service solely because of `invalid_api_key` when the service and stored key match. Confirm the direct API call and plain `opencode run` succeed, then retry the prompt in a fresh turn or session. Rotate or investigate upstream only if fresh calls continue returning 401.
- Verification evidence: On 2026-12-21 at 20:08:53–54 UTC two OpenCode sessions received HTTP 401 `invalid_api_key`; the same service and key then returned HTTP 200 on direct API tests including 16 concurrent calls, and fresh plain `opencode run` printed `GO-CHECK-218` and `GO-CHECK-219` with exit `0`.
- Limitations: The brief upstream 401 cause is unproven; the workaround does not prevent recurrence or automatically recover a session left in failed state; no provider incident correlation was available.
- Source: [OpenDesign transient invalid_api_key](../../../../docs/postmortem/2026-12-21-opendesign-transient-invalid-api-key.md); reviewed hash and aliases in [sources.json](../sources.json).

## local-jarvis-sticky-bottom-uncounted-message

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: The `📊 Daily tweet summary` dashboard sits above a newer plain chat message in `#twitter` (for example the tweet source's emoji reply) and shows Discord's `(edited)` marker instead of being reposted at the bottom, with counts still correct.
- Applicability: Jarvis twitter-cap sticky dashboard after any message in the monitored channel that `tracker.process` does not count: the tweet source's non-tweet text, a reset-suppressed message, or an already-seen id.
- Diagnostic checks: Check whether `cap.handleMessage` gates `dashboard.kick()` on the `tracker.process` return value; check `countsMessage()` and `JARVIS_CAP_PISTOL_ID` so the tweet source's plain text is expected to be uncounted; an `(edited)` tag on the summary means the activity-based repost path never ran.
- Remedy: Kick the dashboard after every non-bot message in the monitored channel, counted or not, so the summary reposts below it; keep counts unchanged. Test: `moves the sticky summary below a channel message that is not counted`.
- Verification evidence: RED `bun test cap.test.ts -t "not counted"` showed one `send` instead of two; GREEN `cap.test.ts` 37 pass and full `bun test` 293 pass, 1 skip, 0 fail (294 tests, 13 files) in `dot_local/share/jarvis`; applied live with scoped `chezmoi apply` plus `jarvis-bridge.service` restart (active, no `cap:` errors); next channel read showed the summary as the newest message below the 15:27 chat text and 15:29 unfurl, though startup reconcile caused that repost. No `tsc` gate exists in that directory.
- Limitations: The uncounted-message kick itself is unit-proven; the next plain chat message from the tweet source exercises it live. Every uncounted message now costs a summary send plus delete per drain pass; sustained chat traffic coalesces per pass but still risks message-create rate limits.
- Source: [Jarvis summary above an uncounted message](../../../../docs/postmortem/2026-12-22-jarvis-summary-uncounted-message.md); reviewed hash and aliases in [sources.json](../sources.json).

## local-dev-server-port-auto

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: A local web app exits with `Error: listen EADDRINUSE: address already in use 127.0.0.1:3000`, or `next dev` and a static export server cannot start on their default port although the app and build are healthy.
- Applicability: Local Node/Next.js web projects whose dev or static server binds a fixed port, default 3000.
- Diagnostic checks: Compare the listener owner from `ss -ltnp 'sport = :3000'` with the app process, and read `curl -D- http://127.0.0.1:3000/` headers: `Server: nginx` means another service owns the port. Serve the same build on a known free port to separate a port conflict from a broken build or missing export.
- Remedy: Route both `dev` and `start` through one Node wrapper that probes ports by binding and scans upward from the default, prints the URL it actually used, and exits 3 with actionable messages when `out/index.html` or `node_modules/next` is missing. Keep an opt-in strict mode that fails instead of moving.
- Verification evidence: With nginx holding 3000, `pnpm start` used 3001 and `pnpm dev` used 3002, both returning HTTP 200; the wrapper test suite passed 6 tests including auto-port serve and `ENOPORT`; boot copies without `out/` or `next` exited 3 with build/install hints; `--strict-port` exited 3 on the busy port.
- Limitations: Verified in one Next.js 16 project on Linux. The Windows PowerShell delivery server still binds a fixed port. A port can be claimed between the probe and the real listen.
- Source: [Local server port conflict](../../../../docs/postmortem/2026-12-22-local-server-port-conflict.md); reviewed hash and aliases in [sources.json](../sources.json).

## ranger-preview-script-syntax

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: ranger shows no image previews or highlighted code and prints no error; running `scope.sh` reports `syntax error near unexpected token`.
- Applicability: ranger with `use_preview_script` and a customised `scope.sh`.
- Diagnostic checks: Run `bash -n ~/.config/ranger/scope.sh`. Run `scope.sh FILE 80 40 /dev/null True` on an image and expect exit 7. Exit 2 can mean a syntax error, because ranger treats it as a plain-text preview.
- Remedy: Add the missing case terminators, replace uninstalled preview tools with installed ones, and keep a test that asserts the exit code for a text file and an image.
- Verification evidence: `tests/test_ranger_scope.py` failed with `2 != 5` before the fix and passes after it; the live script exits 7 for a PNG.
- Limitations: Verified by running the script directly, not by eye inside ranger.
- Source: [ranger scope syntax error](../../../../docs/postmortem/2026-12-22-ranger-scope-syntax-error.md); reviewed hash and aliases in [sources.json](../sources.json).

## local-xrandr-poll-storm-starves-desktop

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: A desktop application takes about a minute to open while the whole machine feels sluggish; `journalctl --user` shows roughly 2000 or more NVIDIA output-probe lines per minute.
- Applicability: X11 desktops with NVIDIA drivers where a user daemon polls `xrandr --listmonitors` at 1Hz or faster.
- Diagnostic checks: Time repeated `xrandr --listmonitors` calls (about 220ms each on this desktop means the caller serializes X server work); count NVIDIA probe lines in a 60s journal window, stop the candidate polling service, and recount over a fresh 60s window; compare a scripted app launch before and after; inspect the daemon loop for an unconditional geometry read on every short tick.
- Remedy: Cache monitor geometry with a 30s TTL and refresh only on expiry or failure, and drive event watchers from desktop events with a long idle fallback instead of a short polling tick.
- Verification evidence: The idle daemon went from 2 probes/second to 1 per 30s; NVIDIA probe logging fell from about 2240/min to 112/min at service restart, Xorg sampled 0% CPU, load average fell from 17–21 to 9.5–12.4, and a Spotify relaunch painted in 1678ms (down from about 12.7s to library content under the earlier load).
- Limitations: A layout change made inside the 30s cache window is noticed only after the cache expires; verified with one NVIDIA X11 desktop.
- Source: [Spotify slow launch from CPU starvation](../../../../docs/postmortem/2026-12-22-spotify-slow-launch-cpu-starvation.md); reviewed hash and aliases in [sources.json](../sources.json).

## local-ai-instruction-routing-drift

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: A Plan-mode agent writes its plan or metaprompt into a harness directory such as `~/.opencode/plan` or `~/.claude/plans` while the repository policy requires `plans/`, `prompts/` or `docs/`; the artifact is untracked, so workers in a checkout or a new session cannot read it.
- Applicability: Repository skills or rule text that describes Plan-mode file locations on Claude or OpenCode/Z.ai harnesses whose policy requires a tracked artifact.
- Diagnostic checks: Read the loaded skill body for the harness artifact directory it names and compare it with the canonical `AGENTS.md` and the newest `feedback.log` entries on plan location; search skill and instruction sources for harness paths, e.g. `grep -rn "opencode/plan|claude/plans|harness plan"` over the skill and instruction directories; check whether the skill is an audited KEEP entry with real use, since a loaded skill body can outweigh an always-loaded policy line.
- Remedy: Rewrite the bullet to write `plans/<slug>.md` and `prompts/<slug>.md` in the owning repository and commit them before handoff; state that Plan mode changes nothing and that an agent which cannot write files must stop and ask for a capable harness. Never draft a durable artifact in a harness plan directory.
- Verification evidence: Both plan skills now name `plans/<slug>.md` in the owning repository and prohibit harness plan directories; the admission gate re-scored `plan` at cost 113.45/score 7.93 and `plan-metaprompt` at 84.275/8.31; the skill-admissions unittest dropped both stale-cost errors while unrelated pre-existing failures stayed, and `trigger-eval` exited 0.
- Limitations: Proven on repository text and the admission ledger, not on a fresh harness session; live behaviour changes only after the skills are reinstalled. The admission gate still does not compare a skill body against the instruction policy.
- Source: [Plan skills routed plans to a harness directory](../../../../docs/postmortem/2026-12-22-plan-skill-harness-plan-dir.md); reviewed hash and aliases in [sources.json](../sources.json).

## local-fish-shortcut-deploy-path

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: A one-line fish shortcut request takes minutes and still ends with `reset`-less failure such as `❌ Apply stopped; review local differences privately with chezmoi diff` after `Preserving modified local managed files in source`.
- Applicability: Shortcut edits that only change `aliases/key_dirs`, `aliases/key_aliases` or `aliases/key_files` on a host whose `migrationPreservedTargets` list contains those three live catalog files.
- Diagnostic checks: `chezmoi data` filtered for `alias`/`fish` shows the three `aliases/*` targets in `migrationPreservedTargets`; `.chezmoiignore` ranges over that list, and `chezmoi managed --exclude=dirs` lists no `aliases/*` file, so `chezmoi apply` cannot deploy them. A failing refresh log shows unrelated drift, e.g. `.agents/skills/<dir> has changed since chezmoi last wrote it ... EOF`.
- Remedy: Skip `chezmoi apply` for shortcut-only changes. Render `chezmoi execute-template < aliases/<kind>.tmpl`, diff it against the preserved live file expecting only the requested lines, copy the render over that live file, run `sync-shortcuts`, then `scripts/executable_check-fish-abbr NAME 'EXPECTED'`. Use full `refresh-config` only when the change also touches chezmoi-managed targets; never debug unrelated drift on a shortcut request.
- Verification evidence: The render differed from `~/aliases/key_dirs` only in the requested `bg` lines; `sync-shortcuts` exited 0; `~/.config/fish/key_abbr.fish` gained `abbr bg 'cd ~/Backgrounds'`; the abbreviation checker printed `PASS: bg + Space -> cd ~/Backgrounds; never executed`. Deploy took seconds instead of the observed 4m15s failed refresh.
- Limitations: Aliases stay unmanaged by design, so each future shortcut edit still needs this explicit render step; unrelated `refresh-config` drift remains unresolved for changes that do need a real apply.
- Source: [Fish alias refresh took 4m15s](../../../../docs/postmortem/2026-12-23-fish-alias-refresh-4min.md); reviewed hash and aliases in [sources.json](../sources.json).

## local-privacy-gate-full-index-rescan

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: Every commit and push costs tens of seconds regardless of diff size; `🔒 Privacy gate: checking locally` counts up to 60s before a one-line change commits, and the same one-line change pushes in another 40s.
- Applicability: Repositories large enough that the gate's full `git ls-files --stage` scan dominates, where `.git/privacy-gate-cache.json` is absent or its fingerprint is stale.
- Diagnostic checks: Time `scripts/executable_privacy-gate check` alone and compare with `git push --dry-run`; a slow commit with a fast push means the cost is the index scan. Profile by counting `git cat-file` calls: the pre-fix loop spent one subprocess per index blob. Check for the cache file and its fingerprint, and whether the installed hook bundle matches `scripts/privacy_gate.py`.
- Remedy: Key a cache in `.git/privacy-gate-cache.json` (0600) by blob OID plus path reference, storing reviewed categories; fingerprint the gate source, scanner, approvals and private rules source; recompute path-derived categories, approvals and identities every run; bypass the cache for `--show-values`. Reinstall the hook bundle with `scripts/executable_privacy-gate install`.
- Verification evidence: Cold scan 38.3s and warm scan 2.7s over 3630 index entries; `tests/test_privacy_gate_cache.py` confirms cache population at mode 0600, no rewrite on a warm scan, and a block on a newly staged email leak; 95 gate tests pass with the two pre-existing fixture failures unchanged; `tests/test_fish_alias_latency.py` reports 9.29s end to end including the real gate scan.
- Limitations: The first scan after a rules, scanner or approvals change still pays the full cost; the cache is per-repository and local, so a fresh clone starts cold; value disclosure intentionally recomputes everything.
- Source: [Fish alias refresh took 4m15s and the gate rescanned the index](../../../../docs/postmortem/2026-12-23-fish-alias-refresh-4min.md); reviewed hash and aliases in [sources.json](../sources.json).

## local-alc897-front-jack-muted

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: a player reports a PipeWire audio output and exits normally, but the front headphone jack is silent; `pactl list sink-inputs` shows the stream on `alc897_dual_output` and the hardware `pro-output` sink is RUNNING.
- Applicability: This workstation's ALC897 dual-jack graph, where a startup hook restores `~/.local/state/dual-jack-output` and the saved choice is `speakers`.
- Diagnostic checks: Prove the file is not silent with `ffmpeg -af volumedetect`; then read `amixer -c <ALC897 card> contents` for `Front Playback Switch` (`off,off` is the signature) and compare with `Surround Playback Switch`. Read `~/.local/state/dual-jack-output`.
- Remedy: Unmute `Front` (and `Surround` when both jacks are wanted), write `both` to `~/.local/state/dual-jack-output`, or run `~/scripts/set-dual-jack-audio --output both`. `ubuntu-start` now always passes `--output both --restore-hardware-gain`, so a stale saved choice cannot mute headphones at launch.
- Verification evidence: The OBS recording measured mean -25.6 dB and max -4.0 dB; mpv played it on sink 41 unmuted at 130% while the ALC897 `Front` switch was off and the saved state was `speakers`. After the repair, numid 2 and 4 read `on,on` and mpv played the file again; 16 dual-jack tests and the startup-hook test passed.
- Limitations: One ALC897 host and one retask mapping; audible confirmation and a full relogin were not captured. A missing pro-audio sink, PipeWire routing failure or hardware fault presents differently.
- Source: [Headphones silent after reboot](../../../../docs/postmortem/2026-12-23-headphone-jack-muted-by-saved-speakers.md); reviewed hash and aliases in [sources.json](../sources.json).

## local-alc897-boot-audio-wedge

- Status: **verified_fix**; root-cause confidence: **supported**; verification scope: **runtime**.
- Symptoms: every ALC897 jack is silent after boot while mpv, Spotify and Chrome report normal playback; PipeWire logged `'hw:3,0': playback open failed: Device or resource busy` at boot.
- Applicability: This workstation's ALC897 Pro Audio graph after a boot where the hardware PCM never opened cleanly. A plain mixer mute presents differently: one switch off, or silence with no signal at the DAC monitor.
- Diagnostic checks: Record the hardware monitor (`pw-record --target alsa_output.pci-0000_30_00.6.pro-output-0.monitor`) and confirm real amplitude while listening stays silent; read `/proc/asound/card3/pcm0p/sub0/status` twice to see `hw_ptr` advance with low `delay`; check codec pins `0x14`/`0x1b` in `/proc/asound/card3/codec#0` for unmuted `Amp-Out` and `Pin-ctls: OUT`.
- Remedy: Stop `pipewire-pulse`, `pipewire` and `wireplumber`; play a short raw tone to `plughw:<ALC897 card>,0` to reinitialise the codec; restart the stack; wait for the `pro-output` sink and unmute `Front` and `Surround`. The registered script does exactly this by default; its `--check` mode only reports, because `journalctl --since boot` stopped returning the boot signature after the service restart.
- Verification evidence: DAC monitor carried mean -40.3 dB, max -8.8 dB while `hw_ptr` advanced ~96k frames in 2 s and both pins were unmuted and OUT, yet both jacks were silent; after the raw `aplay` (exit 0) and restart the hardware sink reappeared and the captain confirmed rear aux then both jacks.
- Limitations: Verified once on one host, and the poke and restart ran together so the load-bearing step is not isolated; restarting the stack stops all playback and the poke is briefly audible. The same script was rerun after its rewrite: exit 0 with the pro-audio sink present and both switches on. The boot trigger that held the device is unknown.
- Source: [Headphones and rear aux silent after reboot](../../../../docs/postmortem/2026-12-23-headphone-jack-muted-by-saved-speakers.md); reviewed hash and aliases in [sources.json](../sources.json).

## local-chezmoi-dir-conflict-prompts

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: `refresh-config` stops with `Apply stopped; review local differences privately with chezmoi diff`; the private log repeats `<path> has changed since chezmoi last wrote it (overwrite/all-overwrite/skip/quit)? chezmoi: <path>: EOF` and the prompting path moves after each retry.
- Applicability: Managed directory targets whose contents already match the source but whose saved write state is stale, including empty `__pycache__`-only skill directories left in source after a cull.
- Diagnostic checks: Run `chezmoi apply --exclude scripts,externals,remove --no-tty --dry-run </dev/null` and read the prompting path. For that path, count `^diff --git` file headers in `chezmoi diff --no-pager PATH`; only one directory header means contents match and only the saved state is stale. For source directories, check `git ls-files -- PATH` and look for regular files outside `__pycache__`.
- Remedy: Prune untracked source directories under `dot_agents/skills` that contain no regular files besides `__pycache__`, then reset stale directory state with a scoped `chezmoi apply --force --no-tty PATH` only when `chezmoi diff` shows no file-level changes; rerun `refresh-config`. `scripts/executable_fix-chezmoi-conflict-prompts` previews and applies both steps and refuses paths with real file differences.
- Verification evidence: After pruning `gh-fix-ci`, `imagegen` and `ui-ux-pro-max` empty source directories and resetting state for `.config/opencode`, `.local/bin` and `.local/share/applications`, the full dry run printed no prompts, `fish -c 'refresh-config'` ended with `REFRESH COMPLETE`, `chezmoi status` no longer listed the culled skills, and the helper exited 0 with `chezmoi has no conflict prompts`.
- Limitations: Paths with real file differences still need `chezmoi diff` review and `chezmoi merge`; pruning only covers empty skill directories; any future directory state change reintroduces the prompt until the helper runs.
- Source: [refresh-config stopped on chezmoi directory conflict prompts](../../../../docs/postmortem/2026-12-24-refresh-config-dir-conflict-prompts.md); reviewed hash and aliases in [sources.json](../sources.json).

## local-bitty-default-entry-silent-exit

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: Running a terminal's own binary on a live desktop prints nothing, exits 0 and opens no window; the only working path is a documented demo variable (`BITTY_SESSION_DEMO_MS=<ms>`).
- Applicability: Programs whose default entry short-circuits to the headless smoke behaviour (exit 0 with no output) whenever a demo variable is unset, so a live display and a missing display are indistinguishable.
- Diagnostic checks: Run the binary with `DISPLAY` set and with `env -u DISPLAY`; if both exit 0 silently, read the entry point for an early return that never inspects `DISPLAY`. Then smoke-run the binary with `DISPLAY` set: a tool that times out (`exited 124`) is inheriting the caller's display.
- Remedy: Make a usable `DISPLAY` the interactive default (run until the window closes or the last shell exits), keep the silent exit 0 only when `DISPLAY` is unset, and exit 3 with one actionable line when a display is set but unreachable. Any build/install smoke run must execute the binary under `env -u DISPLAY` so it cannot open or hang on a live desktop. Bitty does this in `app/main.blood`, `app/session.blood` (`hold_deadline`), `scripts/build` and `scripts/install`.
- Verification evidence: The pre-change Bitty binary failed the X11 acceptance harness with `[fail] Bitty exited before opening a window (0)`; after the change `tests/default_run_check.py` passed three consecutive private-Xvfb runs (window from `_NET_WM_PID`, interactive Fish on a PTY, `XSendEvent`-typed proof, silent exit 0 on `WM_DELETE_WINDOW`, reaped child, headless rc 0 silent, `DISPLAY=:404` rc 3 with one line), and the installed binary passed the same check. `scripts/build --check` and `scripts/install --check` both exit 0 silently with `DISPLAY=:1`; `blood test` passed 92 tests with and without a display.
- Limitations: The acceptance proof is a private Xvfb display, so real-desktop i3/picom focus, transparency and multi-monitor behaviour remain manual owner checks. A window failure that is not an unreachable display (for example no 32-bit ARGB visual) shares the same message and exit 3. Any other tool that smoke-runs the binary with an inherited `DISPLAY` would hit the same hang.
- Source: [Bitty exits 0 silently with no window](../../../../coding/blood/bitty/docs/postmortem/2026-12-26-bitty-default-run-exits-silently.md); reviewed hash and aliases in [sources.json](../sources.json).

## local-blood-parallel-sessions-desktop-freeze

For compiler pressure use agent-cpu --install and verify agent-cpu --status. All 287 observed threads shared nine of twelve CPUs. Polling can miss detached work.

- Status: **verified_workaround**; root-cause confidence: **supported**; verification scope: **workaround**.
- Symptoms: The Linux desktop on `ubuntu-h7` stops responding while many OpenCode sessions run concurrently under `/home/kevin/coding/blood`, forcing a reboot; session parts from several sessions stop within seconds and in-flight work is cut off.
- Applicability: 2026-12-27 freezes at 11:43:54 and 11:48:42 while 5-13 blood OpenCode sessions ran; 62 GiB RAM, NVIDIA 580.126.20, kernel 6.8.0-155-generic.
- Diagnostic checks: Compare reboot boundaries in `journalctl --list-boots` with the last `session_part` timestamps in `~/.local/share/opencode/opencode.db`. An OOM explanation requires an OOM kill in that boot; both freezes had none while `sar` still recorded samples, separating an OOM or kernel deadlock from a display or CPU stall. Treat a missing `event.kind` in session hooks as a primary call: older builds send no kind.
- Remedy: `dot_config/opencode/plugins/session-concurrency-limit.js` caps primary model calls at 3 globally through filesystem slots in `~/.local/state/opencode/concurrency/` (`OPENCODE_MAX_CONCURRENT` or plugin `options.maxConcurrent`). Slots release on response, retry, idle, failure or shutdown; dead holders and 30-minute leases are reclaimed; a 10-minute waiter logs a fail-open line and proceeds. `events.log` and `last-load.json` prove live state. It limits the trigger but does not fix the unproven i3/Xorg stall.
- Verification evidence: `tests/test_session_concurrency_limit.py` passes 7/7. Live: `last-load.json` named the service PID with `max: 3`, and `events.log` showed `acquire 0 <session> 0ms` then `release 0 ... response`. The freeze outcome under a full swarm has not been re-tested.
- Limitations: The provider stream can continue briefly past the release point, so admission is slightly optimistic. Root cause (i3/Xorg restart loop, libi3 surface-error flood) stays unproven, and a full 13-session swarm has not run under the cap.
- Source: [parallel blood OpenCode sessions froze the desktop](../../../../docs/postmortem/2026-12-27-blood-parallel-session-desktop-freeze.md); reviewed hash and aliases in [sources.json](../sources.json).


## local-hex-service-x-restart-headless

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: Hex dictation, its `Menu` toggle and `dictating`/`dictated` notifications keep working, but the Hex window and recording HUD are gone, and `hex window show` answers `code: unavailable` with a `Failed to open connection to X server` message.
- Applicability: X11 sessions where a systemd Hex background service restarts after an X server crash or restart, or is started at login from a leftover autostart entry instead of the graphical session target.
- Diagnostic checks: Compare journal times for the X connection break, the `hex.service` restart and the new Xorg start; a Hex start before the replacement server answers leaves the window dead. Confirm dictation and notifications still work so the failure is the window event loop, not the dictation helper. Check `systemctl --user is-enabled hex.service` and whether `graphical-session.target` is active or enabled at all.
- Remedy: Add an `ExecStartPre` display wait to the Hex unit (`hex-wait-display` waits up to 30s for `xset q` to answer and then starts Hex anyway), enable `hex.service` into `graphical-session.target`, and start an i3 helper service (there `i3-graphical-session.service`) from the i3 config because the target refuses manual starts and must be pulled in as a dependency. Remove the duplicate autostart entry.
- Verification evidence: The wait script passed four tests (no display, immediate answer, late display, timeout starts anyway). In the live chain a stopped `graphical-session.target` left Hex inactive; starting `i3-graphical-session.service` brought the target and Hex active, with `hex-wait-display: :1 already answers` and `Started hex.service` in the journal; `hex window show` answered `done` and `hex status --json` reported `window: {open: true}` while dictation was `idle`.
- Limitations: The wait activates only on the next `hex.service` start, and a live window still needs one restart. A display that never returns leaves Hex running headless by design. Units only `PartOf=graphical-session.target` are stopped by a full target stop and must be started by their own triggers.
- Source: [Hex lost its window and recording HUD after an X server restart](../../../../docs/postmortem/2026-12-30-hex-service-x-restart-headless.md); reviewed hash and aliases in [sources.json](../sources.json).

## local-hex-terminal-paste-keeps-dictation

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: Hex dictation lands in a Discord message box but nothing appears in a terminal or in Vim/nvim running there.
- Applicability: Linux or Windows desktop dictation into terminal emulators and editors that do not paste on Ctrl+V, such as kitty, while browser-style apps accept it.
- Diagnostic checks: Read `hex settings get paste_with_shift`; off means Hex sends Ctrl+V everywhere. Dictate the same sentence into Discord and into kitty: Ctrl+V is literal-next in kitty, so the terminal receives nothing and the transcript is dropped silently. Confirm the terminal pastes with Ctrl+Shift+V by hand before blaming Hex's model or transcription.
- Remedy: Turn Terminal paste on with `~/scripts/fix-hex-terminal-paste` (idempotent, `--dry-run` supported) or `hex settings set paste_with_shift true`, then read it back with `hex settings get paste_with_shift`. Rerun after a Hex reinstall or a settings reset.
- Verification evidence: On Hex 3.9.1 the setting read `false`, was set `true` and read back `true`; the fix script reports it already on and exits 0. `tests.test_fix_hex_terminal_paste` passes 12/12 against a stubbed Hex, and Hex's Linux docs name Terminal paste as the terminal requirement.
- Limitations: The agent session could not synthesize the paste keys, so the live check came from Kevin dictating into a terminal and Vim after the change. The setting is global, so an app that rejects Ctrl+Shift+V needs it off again, and Labs Transform typed text refuses while it is on.
- Source: [Hex dictation pasted only into Discord, not terminals or Vim](../../../../docs/postmortem/2026-12-31-hex-terminal-paste.md); reviewed hash and aliases in [sources.json](../sources.json).
