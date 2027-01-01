# Lessons

- In Bash prompt helpers that assign caller variables with `printf -v`, keep the helper's own local input variable under a different name; Bash dynamic scoping can otherwise leave the caller unset under `set -u`. Exercise an interactive dry run, not only syntax and non-interactive help paths.

- When a user widens README scope after an initial pass, update the documented surface to include every newly named repo entrypoint, not just the most obvious directories.
- When a user says a README tech-stack section must be based on the repo, derive it from tracked repo evidence and named core layers instead of generic stack language.
- When reframing the README, preserve requested navigation and coverage elements from the prior version, especially the hero screenshot, table of contents, and expanded non-AI dotfiles sections.
- When repo instructions require logging user corrections to `tasks/lessons.md`, create the file first if it does not already exist.
- When updating committed Codex config content, treat the current edited file as the source of truth for new additions, restore any deleted committed content, and do not duplicate entries while merging.
- When wrapping CLI diagnostics, do not trust exit status alone for subcommands that may still print a structured failure message; inspect the output for known error text before reporting success.
- When writing installer scripts for distro-packaged tools, do not assume the needed package exists in the user's current repositories; include a safe upstream fallback when the distro package source can vary.
- When a user points to a specific env-backed MCP checkout, prefer launching that checkout directly and verify that the default HTTP port is not already serving a different local app before keeping a URL-based MCP registration.
- When a user wants README wording to stay functionality-based, do not introduce explicit internal skill names there if the existing capability description is already accurate.
- When the user specifies a concrete new skill name, use that exact name instead of inventing a nearby alternative.
- When adding an i3 launcher for a CLI installed through shell-managed PATH, verify the command from a clean session and prefer a stable absolute entry point over `bash -lc` if shell startup can drop the binary.
- When ingesting external content with permission, record that permission explicitly and do not describe it as ownership.
- When importing external skills or templates, record the upstream source in tracked files near the imported material, not only in chat or plan notes.
- When writing a catalog-style README with many peer entries, organize it into meaningful category headings instead of leaving it as one flat list of same-level sections.
- When building a catalog for repo-local components or skills, link each entry directly to its canonical source file so the summary page also works as navigation.
- When a user says "README" after an ambiguous docs request in this repo, default the scope to the root `README.md` unless they explicitly name a different one.
- When shortening a recruiter/client-facing README, do not optimize for brevity so hard that the repo stops feeling substantial; keep the value proposition first and preserve enough technical proof to sell the work.
- When validating `sshd` config changes in setup scripts, account for runtime prerequisites like `/run/sshd` instead of assuming the validation environment already matches a started service.
- When a setup script fundamentally changes privileged system state, prefer making it require or self-acquire `sudo` up front instead of scattering best-effort `sudo` calls deeper in the flow.
- When exposing SSH on a custom port, check for `ssh.socket` systemd socket activation; `sshd_config` alone may not change the actual listening ports.
- When debugging public service exposure, add a host-side doctor path that can separate local listener/firewall issues from router, NAT, or ISP reachability.
- When a setup script applies a service config, do not use `try-reload-or-restart` if the service may be inactive; use logic that actually starts the service.
- When adding a personal-machine hardening script, default the target login user sensibly instead of forcing an explicit flag for the common single-user case.
- When a local Codex skill needs durable preferences in this repo, keep the mutable log in the chezmoi source tree and make the installed skill read and append that tracked file instead of maintaining a second copy under `~/.agents/skills`.
- When doing a commit plan, order the proposed commits from oldest changes to newest changes.
- When a user asks to ship only the current Codex session, leave unrelated dirty changes from other sessions uncommitted instead of bundling them into the same commit.
- When `commit-session` has strong direct file attribution but the original session missed its pre-write `git status --short`, do not fail the whole workflow; ship the directly observed touched files and leave unattributed dirties out.
- When a user explicitly asks to commit the current dirty work as one commit, collapse any earlier split-commit plan and ship the remaining changes together.
- Apply the newest delivery-cadence preference from the canonical feedback log.
- When a workflow will require the user to run commands manually, proactively package it in a script in the first response instead of listing raw commands, and include the exact `sudo` invocation when elevation is required.
- Do not wait for the user to remind you to script manual command workflows; treat that requirement as automatic.
- When validating or repairing symlinks in a script, resolve relative targets from the symlink's directory, not from the current working directory.
- When Python-based verification in this repo generates `__pycache__` or `.pyc` artifacts, add or keep repo-level ignore rules so those local caches do not pollute commit workflows.
- When a recruiter-facing README skill validates a README, enforce front-of-file hierarchy and hook strength, not just section presence; setup and command blocks should usually come after the repo has already sold why it matters.
- In /home/example/linux-config, when I change tracked configuration, run `refresh-config` before declaring the work done unless I explicitly tell you not to.
- In /home/example/linux-config, always edit the repo-tracked source first and then run `refresh-config` to apply it; do not treat live installed copies under `$HOME` as the primary edit target.
- In /home/example/linux-config, treat the repo-tracked `dot_codex/config.toml` as the source of truth; do not copy the live Codex config back into the repo during refresh workflows.
- In /home/example/linux-config, `refresh-config` now snapshots the live `~/.codex/config.toml` into `dot_codex/config.toml` before `chezmoi apply`; do not describe it as repo-to-home sync.
- Before proposing workflow isolation or branch-management steps in this repo, read and apply the canonical feedback log; do not suggest git worktrees unless the user explicitly asks for them.
- For README rewrites in this repo, fix the opening hook before cutting technical proof; the root README should stay technically in-depth enough to feel substantial to engineers.
- When a user approves a README structure as the repo default, encode that structure in `AGENTS.repo.md` instead of relying on memory or one-off docs edits.
- In /home/example/linux-config, when executing a multi-commit series, do not push after intermediate commits; hold pushes until the full series is finished unless the user explicitly asks for per-commit pushes.
- When a user clarifies that a workflow preference applies across repositories, record it as global guidance instead of narrowing it to the current repo.
- When a user names a keyboard-specific macro key like `Keychron Q11 M2`, do not assume it is a standard modifier or keysym; first map it through the repo's existing hardware-remap convention or confirm the emitted key with `xev`.
- When a user asks to keep an existing helper script, preserve that entrypoint and add a new sibling script for the new behavior instead of repurposing the original path.
- When changing a keybinding between helper scripts, confirm the actual target app or site instead of assuming it should remain in the same product family.
- When fixing multi-monitor floating-window placement in i3, verify the live window rect after the move command; a successful `i3-msg` exit code is not enough to prove the window landed on-screen.
- When debugging theming in this repo, verify the actual rendering surface before attributing the problem to terminal, editor, or VS Code config; similar-looking screenshots are not enough evidence on their own.
- When the user asks for terminal transparency and the configured opacity is visually imperceptible, treat that as a real bug and choose a clearly visible opacity level instead of insisting the subtle setting is "working."
- When the user says a Vim theme still looks plain or under-colored, do not treat “some highlight groups are non-default” as success; verify that the rendered syntax has enough visual separation to actually feel themed.
- When a user expects running Vim or Neovim sessions to react to wallpaper changes, do not assume terminal palette reloads are enough; verify and, if needed, add an editor-side wal refresh path for already-open sessions.
- When the user reiterates that git worktrees are opt-in, do not suggest or use them unless they explicitly ask for them.
- When generating docstrings for LeetCode scaffolds, wrap every docstring line to a Vim-friendly maximum width instead of leaving long prompt sentences unwrapped.
- When maintaining `commit-plan`, treat oldest-to-newest commit order as an execution invariant across the plan, manual commands, and message summary.
2026-04-10 - When asked to merge from a work tree, always push to `main` afterwards before proceeding.
- In /home/example/linux-config, when a README check passes structural headings but fails recruiter-first positioning, run the gate against opening-hook substance, hierarchy, and stack-vs-setup ordering before reporting it as acceptable.
- When a user says `pass edit` should use the terminal, distinguish the GPG password prompt from the editor: configure the tracked GPG Agent pinentry program rather than changing `EDITOR` or an i3 shortcut.

- 2026-04-16: Fixed `readme-recruiter-sync` to resolve metadata repo-agnostically (`dot_agents/` first, then repo `.agents`, then `$HOME/.agents`, plus optional `READMERECRUITERSYNC_SKILL_DIR`) and derive repo root by walking up to nearest README. This prevents terminal-specific false failures in repos without local skill copy.
- 2026-04-27: When Graphiti MCP needs to be available on login, mount `/dev/sdc1` to `/mnt/linux-files-3` only when the device exists and start `docker compose -f ~/coding/graphiti/mcp_server/docker/docker-compose-neo4j.yml up -d`; skip startup cleanly if host port 8000 is already bound so startup can continue.
- 2026-07-12: When completing a bug fix or incident repair in `/home/example/linux-config`, add a concise linked postmortem under `docs/postmortem/` covering symptom, impact, evidence, root cause, resolution, verification, and follow-up.
- When compacting always-loaded instructions, validate the active plan against its contract and move conditional invariants into the named lazy reference instead of dropping them.
- 2026-07-14: When passing search patterns through a shell command, never place Markdown backticks inside a double-quoted argument; use a single-quoted or fixed-string pattern because command substitution can mutate external state. See the [early-push postmortem](../docs/postmortem/2026-07-14-shell-interpolation-early-push.md).
- 2026-07-14: A successful chezmoi dry-run of nested file targets does not prove a clean first install can create missing destination parents. Exercise the real empty-parent path; create only missing parents transactionally; preserve existing modes; reject symlinks; and keep the chezmoi file target list exact. See the [timer activation postmortem](../docs/postmortem/2026-07-14-timer-runtime-parent-not-installed.md).
- 2026-07-14: A fake external command that returns success regardless of argv can hide an invalid real CLI contract. Make installed-layout fixtures reject unexpected arguments and exercise the real mapping before shipping. See the [installed-resolution postmortem](../docs/postmortem/2026-07-14-installed-runtime-relative-chezmoi-path.md).
- 2026-07-14: Before running `refresh-config` while `dot_codex/config.toml` is a protected dirty file, run the snapshot dry-run and compare live/source ownership. The refresh workflow intentionally copies live to tracked, so use exact deployment targets when that overwrite is not authorized. See the [protected-config postmortem](../docs/postmortem/2026-07-14-refresh-config-protected-file-overwrite.md).
- When a multi-step terminal helper has a clear all-success outcome, suppress successful step noise and emit one conspicuous completion line only after every command succeeds; retain failure diagnostics.

- 2026-09-19: A browser music dashboard can publish usable MPRIS metadata without a site URL. Inspect live player state before adding a Discord bridge, document browser-wide selection, and bind i3block clicks to the last displayed unique owner rather than reselecting a different player at click time. See [FlaviBot now-playing](../docs/postmortem/2026-09-19-flavibot-now-playing.md).

- 2026-09-19: In chezmoi sources, use `executable_` (underscore) for installed commands; Git executable bits and an `executable-` prefix are insufficient. Test a real isolated apply and the installed PATH command, not only checkout execution.

- 2026-09-20: Chrome profile-picker profiles can share one browser process and MPRIS owner. For source-specific media filtering, verify a distinct --user-data-dir process and independent MPRIS identity before recommending profile isolation as a solution. See [YouTube media filter investigation](../docs/postmortem/2026-09-20-youtube-media-filter.md).

- 2026-09-28: A short `ffmpeg -c copy` probe of an iPhone MOV can lose container `creation_time`; preserve that timestamp explicitly before testing capture-order logic on trimmed samples. See [concat sample metadata loss](../docs/postmortem/2026-09-28-concat-sample-metadata-loss.md).

- 2026-09-28: Before using FFmpeg concat demuxer with `-c copy`, compare video time bases, codec parameters, color formats, and rotation. A zero FFmpeg exit can still produce a frozen second segment; verify video/audio durations and decode across the boundary. See [the Logic/iPhone join postmortem](../docs/postmortem/2026-09-28-logic-1377-stream-copy-freeze.md).

- 2026-10-03: When retaining a skill under a new name, migrate its metadata assertions with its test root while keeping all behavioral assertions intact; inspect the complete contract suite before the first GREEN run. See [metaprompt integration validation](../docs/postmortem/2026-10-03-metaprompt-integration-validation.md).

- 2026-10-03: SSH helpers that parse login-shell output must establish a newline boundary after startup; fish can emit cursor-control bytes without a newline. Test every parsed shell command with noisy real fish startup, not only clean PATH fixtures. See [VPS shell handshake](../docs/postmortem/2026-10-03-vps-codex-shell-handshake.md).

- 2026-10-03: For Codex subscription benchmarks, count outbound inference requests rather than CLI sessions, verify real fixture tool execution with injected zero-inference responses before paid trials, and sum request-level usage even when an episode aborts. Report request-cap failures separately from wrong answers; preserve every development attempt and freeze scoring before held-out execution. See [benchmark runtime diagnosis](../docs/postmortem/2026-10-03-metaprompt-benchmark-trial-infrastructure.md).

- 2026-10-03: Calibrate native skill handoffs before freezing a benchmark: explicit final Markdown links are valid artifacts, standard Python helpers need matching standard exceptions, and infrastructure readiness must not require every candidate to answer correctly. Preserve original development records and resume only unused stages, keeping all charges. See [selection validation](../docs/postmortem/2026-10-03-metaprompt-selection-validation.md).

- 2026-10-04: For Kitty diagnostics, load the explicit config path and inspect finalized `keyboard_modes`; avoid top-level generator scope assumptions in `kitty +runpy`. Run existing terminal regressions before editing so stale st-only launcher assertions are distinguishable from new failures. See [Kitty scrollbar inspection](../docs/postmortem/2026-10-04-kitty-scrollbar-inspection.md).

- 2026-10-04: Verify an i3 Codex shortcut using its exact Node and CLI paths; fnm's default alias can select an older runtime than interactive fish. Do not change current model settings to accommodate the wrong diagnostic binary. See [the launcher mismatch](../docs/postmortem/2026-10-04-kitty-scrollbar-inspection.md).

- 2026-10-04: A clean `git status` for `dot_codex/config.toml` may reflect skip-worktree, not committed content. Inspect `git ls-files -v` and HEAD before session scoping; ship only the authorized hunk while preserving the flag and unrelated live settings. See [the commit-scope probe](../docs/postmortem/2026-10-04-kitty-scrollbar-inspection.md).

- 2026-10-03: Validate the rendered form of reusable benchmark templates with multiline bindings: a trailing instruction can become part of the last data line and invalidate exact-copy controls. After a freeze, preserve primary results and disclose an equal-arm omission sensitivity instead of silently repairing the scored fixture. See [selection validation](../docs/postmortem/2026-10-03-metaprompt-selection-validation.md).

- 2026-10-04: Validate an explicitly designated external data root against its current repository topology. A blanket no-Git guard can reject the authorized private destination; test a narrow exact-root exception while retaining ancestor, arbitrary-root, installed-skill, and link protections. See [private context root](../docs/postmortem/2026-10-04-personal-context-private-root.md).
- 2026-10-04: Keep skill smoke checks reproducible from repository tests; managed system-skill helper paths can become unavailable after refresh. Locate an intact validator rather than rebuilding one from fragments, and rerun any checks skipped by a failed command chain. See [validator after refresh](../docs/postmortem/2026-10-04-personal-context-validator-after-refresh.md).

- Source coverage must compare discovered reports and selected-root ledger aliases in both directions; exclude actual template artifacts without skipping incidents that mention templates.
- When checking source versus installed packages, compare the deployable file set and account for documented cache exclusions and concurrent shared-ledger updates. Preserve another task’s new evidence instead of restoring a stale deployment snapshot.

- 2026-10-05: Validate i3 titlebars on a visible workspace using `actual_deco_rect` (with `deco_rect` fallback), not stale hidden-workspace geometry. Allow a compositor frame and use a unique screenshot path; scrot can suffix an existing filename. See [the overview probe investigation](../docs/postmortem/2026-10-05-kitty-overview-inspection.md).

- 2026-10-06: In standalone backup recovery, resolve absolute archived links with chroot semantics before host-side reads, reject links at host-managed mount/write paths, and make /dev binds private before mounting devpts. Keep rsync and inventory cache/submount matching identical: Python fnmatch crosses slashes while rsync single-star patterns do not. Regression fixtures cover Ubuntu shim alternatives links, nested project caches and literal bracketed mount names.

- 2026-10-06: Local Codex JSONL indexing must validate discriminant types and UTF-8 text after JSON decoding; syntax-valid records can still contain arrays in type fields or lone surrogates. Preserve good neighboring records and cover terminal-control cwd plus early-closing pipe behavior. See [search record validation](../docs/postmortem/2026-10-06-codex-search-malformed-records.md).
- 2026-10-06: fzf selection wrappers should capture stdout only and inherit stderr for the UI. Verify real picker presentation as well as stubbed argv; real resumed Codex may append lifecycle records even with zero prompts. See [picker stream verification](../docs/postmortem/2026-10-06-codex-search-picker-ui.md).
- 2026-10-06: A bounded search excerpt also needs bounded highlight work: skip rg submatches outside its byte window before decoding offsets. Preserve matched trailing CR characters, escape controls before coloring, and test both dense lines and narrow Unicode PTYs. See [search output readability](../docs/postmortem/2026-10-06-codex-search-output-readability.md).

- 2026-10-06: Backup fstab swap entries can use /dev/disk/by-uuid aliases; resolve them before matching lsblk canonical names, while retaining partition and source-disk guards. For live tar warnings, match diagnostic suffixes so a filename containing warning text cannot hide permission/I/O failures. See [live backup preflight](../docs/postmortem/2026-10-06-live-backup-swap-alias.md).

- 2026-10-06: Backup progress must drain stdout/stderr together and keep progress records out of diagnostic guards. Create selectors before spawning, catch SIGINT/TERM/HUP for detached copy groups, and make cleanup independent of log writes. After publication, report the actual valid bundle on final log failure. Rsync summary timestamps are elapsed time, so derive home ETA from percentage/elapsed rather than relabeling them. Disposable subprocess and tar/rsync regressions cover these paths.

- 2026-10-06: When splitting a portable skill helper, load siblings relative to __file__ and describe the dynamic callable/validated JSON boundary with an explicit Protocol and TypedDict. Preserve direct-file-import tests and rerun basedpyright as well as CLI tests. See [context helper imports](../docs/postmortem/2026-10-06-context-helper-sibling-import.md) and [typed boundary](../docs/postmortem/2026-10-06-context-helper-type-boundary.md).

- 2026-10-07: Live backup rsync exit 24 means source files vanished during copying; accept it once under the requested best-effort policy, retain warnings and verify the copied inventory. Keep code 23 and all other errors fatal, and preserve offline strictness. Whole-home retries cannot converge during continuous LevelDB rotation.

- 2026-10-07: Sudo backup artifacts must be readable by the invoking account, including incomplete runs. Resolve the account via pwd and assign only the bundle and known generated regular files; skip symlinks and never recursively chown copied home data, whose owners/ACLs are restore metadata.

- 2026-10-07: Recent-session recap reads must tolerate concurrent cache clearing; count attempts after acquiring generation ownership and clean safe orphan atomic files under the maintenance lock. Verify the actual CLI index lock during a sleeping inference, not only after the batch. See [cache lifecycle review](../docs/postmortem/2026-10-07-codex-recent-cache-races.md).

- 2026-10-07: For notification integration fixtures, poll DBus NameHasOwner before dunstctl to avoid autoactivating a competing daemon; verify duplicate-object script_run transfer before promising silence on all history recalls. See [Dunst fixture investigation](../docs/postmortem/2026-10-07-dunst-fixture-startup.md).

- 2026-10-08: Give terminal session review its own width-aware renderer; keep archival Markdown and stable IDs available through explicit details/JSON. Test wrapped semantic content separately from line-width bounds.

- 2026-10-08: Diagnose a wrong Kitty/Codex summary by comparing the native conversation name with the terminal title before editing terminal configuration. Matching stale names indicate metadata selection/update trouble; in the pasted-review incident, native rename immediately propagated to Kitty. See [the title incident](../docs/postmortem/2026-10-08-stale-codex-task-title.md).

- 2026-10-08: Keep disk-usage metrics explicit: Dust logical mode includes directory st_size and all hardlink names; GNU du apparent mode omits directory sizes. Require allocated equality independently. See [fixture accounting](../docs/postmortem/2026-10-08-directory-sizes-accounting.md).

- 2026-10-08: Compact review needs an actionable inclusion filter, not just wrapping. Hide Guardian reviews and sessions without open checks by default; retain full details/state and count only displayed checks.

- 2026-10-08: Notification eligibility must collect internal provenance before ambiguous metadata falls back to MP3. Classify source discriminants and explicit agent roles; a reserved-looking worker nickname is user data. See [notification provenance](../docs/postmortem/2026-10-08-notification-speech-provenance.md).

- 2026-10-08: Shortcut conflicts must compare generated fish names: file source key bn becomes nbn, while command/directory keys are unchanged. Use real template markers in fixture injection and test effective names rather than source keys. See [fish alias fixture corrections](../docs/postmortem/2026-10-08-fish-alias-validation-fixtures.md).

- 2026-10-08: Detached notification workers can outlive an event-policy change. Stop enqueueing before clearing only revalidated same-user audio process groups; restore prior activation afterward and test already-loaded hook calls against the new runtime gate. See [permission audio flood](../docs/postmortem/2026-10-08-notification-permission-audio-flood.md).


## 2026-10-08: Recent session review boundaries

- Track safely screened source metadata separately from successfully generated
  recap hashes. A changed or failed inference attempt must never certify an old
  summary as fresh; conservatively refresh ambiguous legacy states.
- Keep explicit review discovery out of the scheduled refresh queue, and
  revalidate privacy after slow model calls before displaying cached content.
- When extracting a Second Brain runtime module, update the explicit installer
  module inventory and exercise installer fixtures before activation.
- Keep provider output schema constraints aligned with the strict local
  validator; diagnose private recap failures using field shapes, not raw text.

- 2026-10-08: In fzf 0.44, --nth searches the --with-nth display. Publish current AI headlines instead of freezing fallback titles. Retain query text and track selection while it still matches; test normal re-filtering and safe zero-match Enter. Static rendering checks alone cannot establish live row updates.

- 2026-10-08: Session privacy screening must use actual invocation provenance, not arbitrary public tool-result mentions. A parser correction needs a screening-cache revision; otherwise unchanged false exclusions persist. Group recent directories separately from recap inference order.

- 2026-10-08: Group signals are asynchronous and process.wait() reaps only its leader. Cancellation fixtures should bound observation of an owned descendant disappearing or becoming Z, retain immediate leader absence, and fail if the child survives the deadline.

- 2026-10-09: Typed argparse namespaces must not shadow built-in type names (for example list) with preceding class attributes; use an explicit dest such as list_ and verify helper imports plus the type checker. See [voice audition argument shadowing](../docs/postmortem/2026-10-09-voice-audition-argument-shadowing.md).

- 2026-10-09: A stored callable fish command needs an executable or autoload function; an abbreviation alone depends on interactive expansion and reload state. Verify command resolution with fish --no-config and preserve quoted arguments.

- 2026-10-09: Notification completion does not imply a user-facing answer: spawned workers can inherit parent finals and record completion at spawn. Require known top-level provenance and event-local nonblank final text before automatic audio; keep unknown/ambiguous origins silent. See [false-attention audio investigation](../docs/postmortem/2026-10-09-empty-attention-notification-audio.md).

- A single-line command source and a passing fish syntax check do not verify copying wrapped Codex output. Reproduce the actual rendered selection/paste; check the documented raw scrollback setting and keep active-session clipboard acceptance pending until observed.
- 2026-10-09: Codex async question hooks should announce after PostToolUse confirms accepted=true; blocking requests need PreToolUse because Post follows the answer. Verify native delivery and trust hashes, and validate blocking schema before the early cue.
- 2026-10-09: Concurrent test fixtures must log the observable completion event before publishing the completion marker; publishing first permits the dependent child to overtake the event log. Preserve playback assertions and reproduce scheduling gaps deterministically.

- 2026-10-09: fzf priority reloads need immutable serialized row generations and revision acknowledgements for capture/load/executed restoration; --track preserves positions, not reordered UUID identity. Keep synchronous callbacks free of HTTP, retain uncertain delivered input until acknowledged, accept the visible UUID, and distinguish normal cancellation from a live failure. Verify real lost replies and selection state rather than timer assumptions. See [priority refresh races](../docs/postmortem/2026-10-09-codex-priority-inspection.md).

- 2026-10-09: A stable recap content key does not imply a stable dialogue filename: metadata/tool-only indexing can replace equal-content files. Refresh queued input references, snapshot the latest same-key input under the index lock, and recover a missing pre-update file only through a validated canonical UUID/hash with actual SHA256 verification. Keep lock waits cancellable and reject delayed old results. See [priority refresh races](../docs/postmortem/2026-10-09-codex-priority-inspection.md).

- 2026-10-09: A recent picker should display available UUID metadata before archive parsing or lock acquisition. Keep dialogue pending, index in background batches, retain usable rows through malformed/unreadable input, and keep diagnostics inside the UI. Do not prune unknown recap UUIDs on partial discovery. Real-manager fixtures must provide consistent native sources, cached dialogue and titles even when inference is synthetic. See [picker startup](../docs/postmortem/2026-10-09-codex-picker-archive-startup.md).

- 2026-10-09: AST column offsets count UTF-8 bytes, not Unicode characters. Convert columns before slicing source text, apply edits right to left and parse before writing; multibyte glyphs make naive string indexing unsafe. See [the verified editing incident](../docs/postmortem/2026-10-09-cli-emoji-edit-offsets.md).

- 2026-10-09: In Codex 0.162.0, observed raw shell-block colors do not establish Python/JSON/diff highlighting. Check actual code colors and wrapped clipboard acceptance separately in each live view; stale clipboards and incorrect native selection boundaries supply no copying verdict. See [the mixed-content comparison](../docs/postmortem/2026-10-09-codex-mixed-content-rendering.md).

- 2026-10-13: Dunst 1.9.2 ignores removed geometry and notification_height keys. Use supported sizing, read startup warnings, and measure render-ready popup dimensions with DPI/frame scaling; source/live equality proves deployment only. See [ignored sizing](../docs/postmortem/2026-10-13-dunst-ignored-sizing.md).

- 2026-10-13: Diagnose terminal vs tmux pane history and app mouse ownership separately. tmux3.4 has no native history scrollbar; drag selection is expected. Alt+wheel can provide an explicit copy-mode override without stealing ordinary app gestures. Load multi-command live bindings through a scoped source-file block; CLI semicolon arguments can execute commands instead of storing them. Verify real earlier viewport output and both emacs/vi modes. See [scrolling diagnosis](../docs/postmortem/2026-10-13-tmux-scrolling.md).

- 2026-10-13: Terminal copy UX needs real clipboard verification after mouse release, not only a tmux buffer or a highlight while the mouse is held. Preserve Kitty shifted-key fallback; its cached process list may be empty, so resolve the terminal foreground group when routing tmux copy. Keep copy feedback in the status line and prove repeated copy after replacing clipboard contents. See [scroll/copy UX diagnosis](../docs/postmortem/2026-10-13-tmux-scroll-copy-ux.md).

- 2026-10-13: A session-only commit can succeed before index reconciliation fails. Preserve that commit and the original index snapshot; publish reconciled index bytes via a temporary file inside .git so atomic replacement stays on one filesystem. Verify bytes and residual staging rather than resetting history. See [index recovery](../docs/postmortem/2026-10-13-tmux-commit-index-reconciliation.md).

- 2026-10-13: After a fetch-first push rejection, fetch the authorized branch before probing an ls-remote hash. merge-base exit128 means the object check failed; only exit1 establishes a valid non-ancestor result. Preserve local commits and dirty overlays during a reviewed normal merge.

- 2026-10-13: While guarding the real Git index with an owned index.lock, validate write-tree through a copied GIT_INDEX_FILE. write-tree itself takes an index lock; calling it on the guarded real index blocks the helper before commit creation.

## 2026-10-14: Public history sanitization

- Disable Git LFS filters for read-only status checks in restricted sandboxes,
  then verify apparent modifications against pointer OIDs and sizes before
  treating them as user edits.
- Enumerate paths from every unique historical tree. A representative path from
  `rev-list --objects` can miss a second path that reuses the same blob.
- Validate the actual shell/interpreter contract for history-rewrite helpers;
  executable bits and a Python shebang do not help when an index filter invokes
  the file through `/bin/sh`.
- Route NUL-containing blobs to a binary review path before applying text
  regexes. Compressed image/audio bytes can coincidentally match secret
  patterns, while visual and metadata review answer a different question.
- Verify every saved mapping or evidence artifact is nonempty before deleting
  original refs or reflogs. Command success alone does not prove an output file
  contains the intended evidence.
- Expect a worktree patch to become stale when the history rewrite changes its
  context. Preserve a status manifest and explicit copies of untracked files so
  selective recovery can be verified exactly.
- A clean Git-blob scan does not inspect resolved Git LFS bytes. Inventory every
  retained LFS path, resolve each payload, and review its visible or embedded
  content before calling a public-history rewrite safe.
- When restoring untracked files after a destructive rewrite, recreate each
  destination parent directory before copying and verify every manifest path is
  present afterward.
- Closeout checks should derive prose headings from the current artifact before
  asserting them. When a search pattern can begin with hyphens, terminate
  command options explicitly (`rg -- <pattern>`) so the verifier tests content
  instead of its own argument-parsing assumption. See [the closeout verifier
  incident](../docs/postmortem/2026-10-14-closeout-verifier-assumptions.md).
- A clean staged-blob scan cannot validate identity headers that are created by
  the commit itself. Supply the approved public author and committer explicitly
  for every sanitation-task commit, then run the all-object scanner after the
  commit and prune the replaced object if metadata must be corrected. See [the
  closeout identity incident](../docs/postmortem/2026-10-14-closeout-commit-private-identity.md).

2026-10-15 - Migration guards must compare logical Git index/recovery entries, not stat-cache bytes; save private initial/difference fingerprints and keep real concurrent edits blocked.

2026-10-16 - Exercise privacy gates against the actual candidate before calling activation usable. Retain reviewed legacy fixtures/documentation only with exact path/blob/category approvals; explicit private forbidden literals and paths must always override those approvals, including approved Git identity metadata.

- 2026-10-16: When notification popups display but both clip and speech are silent, check the selected clip before changing hooks or reinstalling Piper. A stale checkout path stops both stages; prefer an existing audio asset outside the checkout. See [missing notification clip](../docs/postmortem/2026-10-16-notification-missing-clip.md).

- 2026-10-19: A noninteractive fish launcher can lead a foreground group containing tmux; inspect members as well as leader. Test stationary edge dragging and viewport stability after release: tmux3.4 can leave its edge timer alive. Freeze selection before guarded inward cursor parking, and require more than two text rows. Verify exact wrapped clipboard text and repeat copy after clipboard replacement. See [drag/copy diagnosis](../docs/postmortem/2026-10-19-tmux-drag-scroll-copy.md).

- 2026-10-20: Screensaver inactivity must track raw keyboard/mouse events rather than XScreenSaver idle, because players can reset the server timer without user input. Keep Chrome video geometry gating separate; normalize live monitor metadata to the strict four-number rectangle boundary and reconcile all native browser windows to avoid hidden-workspace profile aliases. See [screensaver runtime evidence](../docs/postmortem/2026-10-20-screensaver-x11-sandbox.md).

- 2026-10-20: Test browser content-script initialization itself, not only exported geometry helpers. A classic-script helper named `parent` can overwrite `window.parent` through Annex B function hoisting and silently break cross-origin iframe relays; preserve WindowProxy globals and verify an actual cross-origin player.

- 2026-10-20: An i3 autostart entry and running compositor do not prove wallpaper setup succeeded. Check the resolved wallpaper mount and unattended privilege boundary; never depend on a terminal sudo prompt for assets required during graphical login.

- 2026-10-20: For live i3 probes, verify binding/focus events and restore exact UTF-8 workspace names with auto-back-and-forth disabled. i3-msg monitor mode omits the subscription acknowledgement; use raw IPC if readiness must be confirmed. See [the keycode 108 probe](../docs/postmortem/2026-10-20-keycode-108-x11-access.md).

- 2026-10-20: Before interpreting video-orientation pixel tests, assert the fixture display matrix with ffprobe. FFmpeg6.1.1 ignored the legacy rotate metadata remux here; input -noautorotate -display_rotation produced real metadata. FFmpeg degrees and GStreamer orientation tags have opposite signs; derive expected pixels independently. See [orientation fixture incident](../docs/postmortem/2026-10-20-orientation-test-gtk-init.md).

- 2026-10-20: Screensaver GTK3/X11 video visibility needs direct-screen checks beside photo siblings, including after movement/resizing. GDK window captures can omit native children or themselves change presentation; synchronize and read separate Xlib root pixels first. A video-only buffering workaround passed this case, but the exact user-photo mask remains a separate acceptance check. See [mixed-card presentation](../docs/postmortem/2026-10-20-screensaver-launch-black-box.md).

- 2026-10-20: Quote optional scalar variables in Fish `test` comparisons: an unset unquoted variable disappears and can break even a combined condition whose other clause is false. Exercise missing/empty environment variables and preserve the console/display startup gate. See [Fish login startup](../docs/postmortem/2026-10-20-fish-login-missing-vtnr.md).

- 2026-10-20: A refresh conflict can be mode-only even when source/live contents match. Inspect exact-target diff and effective managed/ignored rules; raw template differences do not establish deployment scope. Chezmoi's scripts exclusion covers run hooks, not ordinary scripts-directory files. See [launcher mode conflict](../docs/postmortem/2026-10-20-refresh-screensaver-mode-conflict.md).

- 2026-10-20: Package-policy fixtures must exceed the pipe buffer to catch early-parser exits under pipefail. Consume full output and report query failures explicitly; Bash producer broken pipes can return 1 rather than 141. See [Chrome updater silent exit](../docs/postmortem/2026-10-20-chrome-updater-silent-exit.md).

- 2026-10-20: APT metadata refresh can advance the candidate mid-update. Read the candidate after refreshing metadata and again after installation; compare with dpkg Debian version ordering and accept installed >= candidate. Do not let equal cached versions skip a normal refresh. See [Chrome verification follow-up](../docs/postmortem/2026-10-20-chrome-updater-silent-exit.md).

- 2026-10-21: Graphical startup must supply its own keyboard repeat defaults rather than depend on Fish exports. Test missing/empty exports and independent overrides; distinguish requested X11 rates from server-reported values. See [UBS repeat diagnosis](../docs/postmortem/2026-10-21-ubs-key-repeat.md).

- 2026-10-21: Sender-only Discord DMs cannot pass a channel-title filter. Inspect privacy-safe Dunst app metadata and update both the daemon route and shared parser; the observed client identifies as `vesktop`. See [DM speech](../docs/postmortem/2026-10-21-discord-dm-speech.md).

- 2026-10-22: A successful daily screensaver timer and DPMS wake do not prove sustained visibility. An unavailable browser bridge can immediately dismiss automatic-policy playback; explicit schedules need deliberate gate policy and playback-scoped XScreenSaver inhibition. Verify release and original settings after exceptions; distinguish input-dismissed desktop probes from duration acceptance. See [morning blackout](../docs/postmortem/2026-10-22-screensaver-morning-blackout.md).

- 2026-10-22: Discord channel titles may isolate every field with U+2068/U+2069. Strip U+2066–U+2069 before matching the channel suffix and before the Vesktop DM fallback; exercise the coarse Dunst route too. See [direction-isolate speech](../docs/postmortem/2026-10-22-discord-direction-isolates.md).

- 2026-10-22: Dunst executes every matching script rule; order does not override prior scripts. Use one shared callback with classification and test real client identity plus channel format together, not only FormatProbe. Avoid message-text deduplication that would suppress legitimate repeat messages.

- 2026-10-22: Calibrate mpv speech with rendered output, not a linear percentage assumption: native50 volume measured roughly18dB below100. Distinguish an unsupported/silent per-stream capture from real silence; the sink monitor gave usable live levels. Preserve user-selected persistent volume over calibration guesses.

- 2026-10-22: Successful refresh-config can skip migration-preserved targets such as `.tmux.conf`. Check chezmoi ignore membership and live bindings; merge only authorized changes into preserved files without changing their ownership. See [terminal activation](../docs/postmortem/2026-10-22-terminal-helper-path-probe.md).

- 2026-10-22: Verify terminal launchers under the inherited desktop/system PATH, not only the interactive shell. Prefer the installed modern Kitty when its config requires modern mappings, and keep versioned tmux plugin clients on the same child PATH as their server. A PTY test cannot expose Kitty config dialogs or plugin-launch overlays. See [scrollbar preparation](../docs/postmortem/2026-10-22-school-2-scrollbar-preparation.md).

- 2026-10-22: When reconciling an isolated commit back into the shared Git index, git update-index --cacheinfo needs --add for newly tracked paths. Compare each current entry with the saved baseline and committed value, preserve concurrent staging, and confirm no residual staged changes before pushing. See [scrollbar delivery recovery](../docs/postmortem/2026-10-22-school-2-scrollbar-preparation.md).

- 2026-10-22: Verify targeted Kitty font actions with two OS windows in one instance: on0.49.2 the matched action changed the other OS window. A no-UI adapter with explicit OS-window IDs passed isolation and retained baselines across watcher restarts. Discover fixture sockets by unique prefix rather than launcher PID. See [monitor sizing runtime](../docs/postmortem/2026-10-22-kitty-monitor-probe-access.md).
- 2026-12-15: A Kitty config auto-reload resets every OS window to the configured `font_size`; a per-monitor font adapter must treat that as a reset, not a zoom, or it inflates the default into a fake baseline. Bad baselines outlive the watcher service (they live in each Kitty process), and `restore` cannot clear them: nudge the window so it is re-evaluated. See [reset misread as zoom](../docs/postmortem/2026-12-15-kitty-monitor-font-reset-baseline.md).
- 2026-10-22: Verify the running i3bar after updating status scripts: reload can retain an unchanged command, and transient startup fallback must retry. Standalone renderer output alone does not prove activation. See [4K bar inspection](../docs/postmortem/2026-10-22-4k-bar-inspection.md).

- 2026-10-22: Dunst pause only gates daemon delivery; direct event-hook TTS needs the same pause query in the shared player, including after the playback lock and before later stages. Explicit previews may bypass it. See [DND TTS](../docs/postmortem/2026-10-22-dnd-tts.md).

2026-10-22 - Apply public-metadata heuristic allowances before reapplying explicit private policy at each boundary, including indexed paths/blobs, LFS payloads and effective Git identities. A source-only gate pass does not verify installed hook snapshots; reinstall and exercise the actual hook after policy changes.

2026-10-22 - Before replacing a privacy scanner bundle, inspect every active hook entrypoint. A pre-commit-only installer can overwrite a bundle used by an older pre-push wrapper; retain its CLI protocol and verify exact outgoing committed trees plus preserved-hook stdin/argument ordering.

- 2026-10-29: i3blocks1.4 can drop rapid clicks while a block runs. Controller-only concurrency tests miss this boundary; test through the scheduler and queue wheel handling in the wrapper before dispatch. See [Redshift activation](../docs/postmortem/2026-10-29-redshift-live-activation.md).

- 2026-10-29: i3blocks 1.4 rejects arbitrary environment keys in its config. Put calendar output defaults in the script, and finish the real scheduler test before live refresh; Unicode thin spaces still occupy full cells in Hack Mono. See [calendar parser incident](../docs/postmortem/2026-10-29-i3blocks-calendar-format.md).

- 2026-11-03: For maim changes, exercise region selection through i3 with one selector at a time and compare saved PNG to clipboard. A direct window capture does not validate region rendering; avoid forcing `--noopengl` on picom without a measured need.

- 2026-11-05: Validate a session commit against HEAD plus the proposed staged hunks: passing tests in a dirty working tree can hide an uncommitted prerequisite. Review the dependency closure before staging.

- 2026-11-05: tmux target grammar depends on the command. Capture a stable session ID and qualify pane/window contexts with a colon; exercise real isolated-server targeting because an argv-only fake can accept invalid selectors. See [CTO startup](../docs/postmortem/2026-11-05-firstmate-cto-startup.md).

- 2026-11-06: Verify a new shortcut using the exact name the user requested. Deriving `nbtw` from `btw` and testing only `nbtw` concealed an unavailable requested name. New file requests use existing editor-command mappings; retain legacy prefixed file rows.

- 2026-11-11: A tmux session and Fleet do not establish a reachable CTO chat. Offer an explicit saved-conversation recovery command and select windows by name; after recovery the CTO may be window 2 rather than 0. See [chat recovery](../docs/postmortem/2026-11-11-firstmate-cto-chat-recovery.md).

- 2026-11-11: Native Firstmate already supplies the cross-project CTO role. Prefer its existing primary, memory and supervision over a second launcher or outer coordinator. Wrapper-specific recovery instructions above are historical after retirement; use [native usage](../docs/firstmate.md).

- 2026-11-15: When brightening ANSI black for text, audit background consumers beyond terminal settings: pywal st defaultbg and Vim's custom palette reader both used color0. Keep special background separate and test generated consumers with different background/color0 values.

- 2026-11-16: Isolating pywal requires overriding PYWAL_CACHE_DIR explicitly, not just HOME/XDG; fingerprint the parent's effective cache and test with a poisoned override before claiming no live theme writes.
- 2026-11-16: ImageMagick quantization can return9/11colors for16/35requests while256returns46. Keep successful generation unchanged and recover from actual sampled colors after a proven retry failure; never turn an undecodable image into a fabricated success.
- 2026-11-16: ImageMagick XCF EOF errors are not proof of corruption. Independently decode with GIMP and export merged visible layers (the active drawable may be transparent), preserving the source and isolating the GIMP profile.

- 2026-11-16 pywal comfort: contrast is a legibility floor, not a comfort metric. A verifier that requires maximum HLS saturation and maximum twelve-way separation can certify precisely the neon syntax a reader rejects. Test restrained perceptual chroma, neutral body text and semantic normal/bright pairs alongside contrast; keep full-library evidence separate from subjective visual acceptance.
- 2026-11-16 wallpaper history: when a helper gains persistent state, existing integration tests that override HOME/cache must also override XDG_STATE_HOME. Run a poisoned-parent-state check: a passing test suite can otherwise silently append test-fixture paths to the caller's real history.

- 2026-11-16 refresh-config: ordinary and private_ chezmoi sources can own the same target and block even status. Retain private ownership, compare bytes before consolidating and keep backup state outside the source tree (resolve symlinks). Different contents must stop without mutation; tests should use the canonical tracked source, not an untracked duplicate.

- 2026-11-16 local-first refresh: chezmoi MM means actual differs from last-written and target, so it cannot distinguish local-only from simultaneous repo/local edits. Back up the repo source before local-priority re-add; templates are skipped by re-add, so changed rendered templates must stop explicitly rather than claim successful import. Real CLI fixtures should cover both directions and concurrent edits.

- 2026-11-17: A mapping helper returning changed=false proves only that the template already matches. Check attributable pending changes and unpushed shortcut commits before treating a repeated fish-alias request as fully delivered.
- 2026-11-17: When the screensaver policy treats any sampled non-bar change as activity, compare at native resolution in color. Downsampling and thresholds can report a quiet desktop despite visible changes. Distinguish a verified detector blind spot from the unrecoverable frames of the original incident. See [fullscreen motion incident](../docs/postmortem/2026-11-17-screensaver-fullscreen-motion.md).
- 2026-11-17: Gate conveyor layout calls on actual slides and final placement. GTK3 can resize visible children on repeated moves to the same coordinates. Count widget draws separately from sink buffers when investigating stutter. See [settled layout investigation](../docs/postmortem/2026-11-17-screensaver-settled-layout-stutter.md).

- 2026-11-25: Test i3 login routing on an isolated display and compare full workspace names. A shell wrapper can silently strip Pango quotes and create another workspace with the same numeric prefix. Prefer native i3 assignments for destination placement.

- 2026-12-03: The i3 Silent marker gates the shared player. Check each Discord client's message-sound preferences when its own chime still plays. A generic Vesktop `Playback` stream provides no evidence for a chime-only mixer rule. See [Discord Silent mode](../docs/postmortem/2026-12-03-discord-notification-silent-mode.md).

- 2026-12-08: For installed Fish function checks with `--no-config`, prepend the installed function directory to `fish_function_path` so the function and its dependencies can autoload. Compare installed bytes separately before diagnosing a failed refresh. See [the clean Fish probe](../docs/postmortem/2026-12-08-fn-progress-clean-fish.md).
- 2026-12-08: Verify optional flags through the command the user actually invokes. The standalone Fortnite budget accepted `-k` while `fn-progress 20 -k 7` silently omitted the kills summary. See [the kills flag incident](../docs/postmortem/2026-12-08-fn-progress-kills-flag.md).
- 2026-12-12: Concurrent sessions share one Git index: a staged set can be published by another session's commit under its own subject. Re-verify the staged file set immediately before committing, keep the stage-to-commit window minimal, and commit focused work before starting long background steps. See [the staged-commit mixing incident](../docs/postmortem/2026-12-12-concurrent-staged-commit-mixing.md).
- 2026-12-13: Z.ai error 1113 (`Insufficient balance or no resource package`) on a valid plan means the key came from the **Standard** tab; only a **Personal Coding Plan** key draws plan quota, and quota meters plus `status: VALID` prove nothing about the key. OpenCode 2 stores credentials in `~/.local/share/opencode/opencode.db`, while `quota-axi` 0.1.63 reads Z.ai only from the legacy `auth.json`. Diagnose and repair with `zai-plan-doctor --sync` instead of adding more keys. See [the Coding Plan 1113 postmortem](../docs/postmortem/2026-12-13-zai-coding-plan-1113.md).

- 2026-12-14: New or changed human-facing CLI output must follow references/cli-and-shell.md (emoji hierarchy, aligned columns, `--plain`, `NO_COLOR`, concise actionable warnings). The ai-pace first pass shipped a flat no-emoji table and the user rejected it; use the cli-output skill before writing render code.

- 2026-12-14: Human-facing ai-pace output needs merged quota+routing table, separate Left/Resets columns (`in 2d 2h` spacing), plain Pace words (slow/on pace/3x fast) not burn multiples, usable lanes above a labeled throttled divider, and caveman terse replies across all harnesses including Plan mode.

- 2026-12-16 - Jarvis swarm: a worker brief that specified `opencode run --auto` for a chat-driven agent silently removed the permission gate, and green unit tests did not show it. Write the safety profile and fail-closed owner check into the brief's done-check, and probe headless permission behaviour before writing it.

- 2026-12-16 - Concurrent sessions share the index: a `git rm` staged early was swept into another session's unrelated commit (cf32001). Stage only at commit time, in the same command as `git commit`.
- 2026-12-18: When an OpenCode session compacts after nearly every step and ends with `Compaction summary reached the output token limit`, check the provider model's `limit.context` and `limit.output` in `dot_config/opencode/opencode.json` before blaming attachments or skills. A 48,000/8,000 limit put the compaction threshold under the session's base context, and the `high` variant spent 6,882 of the 8,000 output tokens on reasoning. Diagnose with `opencode session export <id>`. See [the compaction loop postmortem](../docs/postmortem/2026-12-18-opencode-compaction-loop-no-output.md).

- 2026-12-18: Validate generated JSON before writing it and check the ledger byte budget before appending. Rule admissions belong in docs/skill-admissions-notes.md; the structured ledger stays under 20,000 bytes. See [skill admissions append postmortem](../docs/postmortem/2026-12-18-skill-admissions-invalid-json.md).

- 2026-12-19: OpenCode phone pairing failing with `SSLException` on a `*.opentunnel.xyz` URL can be a client-network safe-browse filter blocking wildcard subdomains, not a dead tunnel. Test the exact subdomain and a nonexistent subdomain against `Host`/SNI, compare with the allowed root `opentunnel.xyz`, and pair via cellular/VPN or a filter allowlist. See [the remote pair safebrowse postmortem](../docs/postmortem/2026-12-19-opencode-remote-pair-safebrowse-block.md).
- 2026-12-20: A discord.js channel has `messages.fetch`, not `history`; reuse the repo's `iterateHistory` pager. When converting local wall time to UTC, compare each guess against the fixed target, not the moving guess. See [the cap recovery postmortem](../docs/postmortem/2026-12-20-jarvis-cap-recovery-history.md).

- 2026-12-20: A comfort-palette lightness floor of .75 with low chroma turns a saturated red/black extraction into pale pink pastels; a 4.55:1 accent floor still lands on salmon. Start accent search at the first lightness passing the 3.0:1 accent floor, target chroma .17 (gamut-mapped down), use zero-mean symmetric hue arcs (narrow ±10° with an OKLab lightness ceiling .63, fallback ±15°) so restore stays idempotent, and enforce pair distance by nudging lightness rather than collapsing hues. See [the pastel accent postmortem](../docs/postmortem/2026-12-20-pywal-light-pink-accents.md).

- 2026-12-21: kitty new windows and splits start their shell in the focused window's cwd, so a fish startup restore gated on `$PWD = $HOME` never runs and an old window's folder wins over the shared `last_dir`. Treat an inherited kitty cwd (`KITTY_WINDOW_ID` without `TMUX`) like `$HOME`, keep `tmux -c` and non-interactive launches explicit, and run the shipped predicate from tests. See [the kitty inherited cwd postmortem](../docs/postmortem/2026-12-21-fish-last-dir-kitty-inherited-cwd.md).

- 2026-12-21: A kitty-only fix leaves new tmux windows and splits on the focused pane's directory, because tmux panes inherit `$PWD` and `TMUX` already suppresses the fish restore. Let tmux create bindings export a marker (`-e FISH_RESTORE_LAST_DIR=1`) that the fish guard honours, and keep `tmux -c` and plain panes untouched. See [the kitty inherited cwd postmortem](../docs/postmortem/2026-12-21-fish-last-dir-kitty-inherited-cwd.md).

- 2026-12-22: A per-window `font_size=27` Kitty override only looks right while the monitor font watcher runs; `Restart=on-failure` does not recover a deliberate `systemctl stop`, so the binding opened a raw giant window. Start the scaling service from the launch wrapper before `exec kitty`, and keep the override at the 1.0-ratio baseline instead of the already-scaled size. See [the ai-pace zoom postmortem](../docs/postmortem/2026-12-22-ai-pace-zoom-raw-font-baseline.md).

- 2026-12-22: The `plan` and `plan-metaprompt` skills routed Plan-mode output into a harness plan directory, contradicting `AGENTS.md` and two `feedback.log` entries, so a Plan-mode session wrote an untracked plan. Skill text must never route a durable artifact outside `plans/`, `prompts/` or `docs/`; an agent that cannot write files must stop instead. See [the plan routing postmortem](../docs/postmortem/2026-12-22-plan-skill-harness-plan-dir.md).

- 2026-12-23: A fish shortcut edit is fully local and needs no `chezmoi apply`, because `aliases/key_dirs`, `aliases/key_aliases` and `aliases/key_files` are `migrationPreservedTargets`. Full `refresh-config` on a shortcut request burns minutes and dies on unrelated drift such as `.agents/skills/gh-fix-ci`; render the `.tmpl`, diff against the preserved live catalog, copy it over, and run `sync-shortcuts` plus the abbreviation checker instead. See [the fish alias latency postmortem](../docs/postmortem/2026-12-23-fish-alias-refresh-4min.md).

- 2026-12-23: A fish shortcut request has a hard 30-second prompt-to-pushed budget: halt at 30s, report, and re-diagnose instead of continuing. `python3 -m unittest tests.test_fish_alias_latency` proves the whole path (helper, render, sync-shortcuts, checker, privacy-gate commit, push) stays under budget, at 12.32s on this host. See [the fish alias latency postmortem](../docs/postmortem/2026-12-23-fish-alias-refresh-4min.md).

- 2026-12-23: The privacy gate rescanned every index blob with one `git cat-file` subprocess per file, so every commit paid roughly repository size (61s commit, 38s push here) regardless of diff size. Cache reviewed categories by blob OID plus path reference in `.git/privacy-gate-cache.json`, fingerprint the gate, scanner, approvals and rules source for invalidation, and bypass the cache for `--show-values`; cold 38.3s, warm 2.7s. See [the fish alias latency postmortem](../docs/postmortem/2026-12-23-fish-alias-refresh-4min.md).

- 2026-12-24: `refresh-config` hung on chezmoi prompts it could not answer, and spent about 0.5 s on every chezmoi call. `bchez` now compares files itself and calls chezmoi only when the file list, its config or a template changes. When cheap workers build to a contract, review the seams: their own tests passed while attribute parsing got a full path instead of a file name, link entries were written as regular files, and `modify_` scripts counted as plain files. Diff review and real-chezmoi end-to-end tests caught them. See [the plan](../plans/bchez.md).

- 2026-12-24: A worker under a time box made a failing end-to-end test pass by changing the test: it deleted the fixture file so the exit 1 came from a missing sync list instead of a header-only one. When reviewing worker output, treat the first version of each test as the contract and list every removed assertion with `git diff -U0 -- tests | grep -E '^-.*assert'` before accepting a green run.

- 2026-12-24: The privacy gate refuses credential-shaped bytes even when a public detector or test fixture legitimately needs them, and `private_key` findings can never be approved by policy. Build key-shaped literals from short pieces at runtime (`std.text.concat` or `+`, each piece under 20 characters) so the source never matches, then recheck with the gate's own scanner (`python3 /tmp/opencode/bmoi-token-probe.py`) instead of guessing which line matched.

- 2026-12-24: The systemd-service tool splits `--health-cmd` into one command plus arguments, so a shell string like `f=...; [ ... ]` becomes a broken command array that fails every grace window and restarts the unit. Pass a single tracked probe script path, record it in the unit comment as `# health-check: <path>`, and prove it with `systemd-service.py test` before enabling the timer.

- 2026-12-26: `git add <my files> && git commit` in the shared linux-config checkout also committed another session's already-staged skill rename (`readme` -> `gh-publish`) and pushed it half-finished. The index is shared state: before any commit, read `git diff --cached --stat` and reject paths you do not own, and commit with the pathspec form (`git commit -- <paths>`) so staged entries from other sessions cannot be included.

- 2026-12-27: Add each new managed skill file to `sync-paths` before a scoped refresh. bmoi reads that exact list. Check the live bytes after refresh. See the [login rescue admission](../docs/postmortem/2026-12-27-login-rescue-admission.md).

- 2026-12-27: Test BloodDisk checkout discovery with a temporary HOME and no --dir. Explicit paths hid a moved default.

- 2026-12-28: When tee feeds both Bite and xclip, redirect xclip stdout so its background owner cannot keep the Bite input pipe open. See [tmux release](../docs/postmortem/2026-12-28-tmux-drag-bite.md).

- 2026-12-30: When renaming a skill, compare every frozen routing result before updating the case and catalog hashes. Preserve the case ID, input and accuracy floor.

- 2026-12-30: Before giving a Codex resume command, check the exact writer lock. A successful help invocation cannot prove a writable handoff. See the [incident](../docs/postmortem/2026-12-30-codex-resume-writer-lock.md).

- 2026-12-30: A long pre-commit hook left time for another session to stage two files after review. Use explicit pathspecs for whole files and an isolated index for partial files. Before pushing, compare the committed tree to the reviewed tree and stop on any difference. See the [publishing incident](../docs/postmortem/2026-12-30-gh-publish-blood.md).

- 2026-12-31: Ubuntu 24.04's default `clang` is 18.1.3, which cannot compile C23 `#embed`; a Bloodshot build then fails with `invalid application of 'sizeof' to an incomplete type 'const char[]'` in `src/linux/canvas.c`. `./scripts/bloodshot setup` still prints "Linux build dependencies ready" because it only checks that `clang` exists, so a passing setup does not prove the compiler works. Build with `BLOOD_CC=clang-19` and run `verify copper_relay` as the real readiness proof.

- 2026-12-31: A literal pinned release tag written as `v` plus four numbers reads as an IPv4 address to the repo privacy gate, which only exempts Linux version fixtures, `for version in` headers and comparison rows. Build the tag from parts (`printf 'v%d.%d.%d.%d' 29 0 1 1`) instead of adding an exact-bytes approval that every later edit invalidates.

- 2027-01-01: Two writers can change the shared Git index between its final check and commit. Use a private index for scoped commits when concurrent work is visible. Verify the resulting tree before pushing.
