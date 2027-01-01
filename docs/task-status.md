# Task status

This document records delivery milestones and verification for completed repository work.

## Jarvis tweet summary bottom — fix(jarvis): keep tweet summary below uncounted messages

- Complete: `CapService.handleMessage` kicks the sticky dashboard after every non-bot message in the monitored channel, counted or not, so the summary reposts below chat text that does not count.
- Scope: `cap.ts`, its regression test, `contract.md`, the new postmortem, and the postmortem ledger. Pre-existing dirty aliases, `dot_config/opencode/opencode.json`, untracked `docs/command-code.md`, and stray `os`/`subprocess`/`sys` files stay excluded.
- Verification: RED `bun test cap.test.ts -t "not counted"` showed one `send` instead of two; GREEN `cap.test.ts` 37 pass and full `bun test` 293 pass, 1 skip, 0 fail; live copy applied with scoped `chezmoi apply` and `jarvis-bridge.service` restarted active.
- Live: after the restart, a channel read showed the summary as the newest message below the 10:27 chat text and the 10:29 unfurl; startup reconcile caused that repost, so a later uncounted message still exercises the new kick.
- Rollback: restore the counted-only `dashboard.kick()` gate in `cap.ts`, drop the test, and apply live.

## aip cutoff warning — fix(ai-pace): remove Opus cutoff warning

- Complete: removed the `Save Opus for 20:30 Firstmate` Critical warning from `aip`; the live dashboard starts at the quota table.
- Scope: direct-write fallback because the scope helper lacked `CODEX_THREAD_ID`; include the observed `ai-pace` script, regression test, and this status entry. Pre-existing dirty aliases, untracked `docs/command-code.md`, and stray `os`/`subprocess`/`sys` files stay excluded.
- Verification: focused cutoff-warning regression passes; ai-pace lane/mobile/agy suites passed 125 tests; live `~/.local/bin/ai-pace --plain --once` starts at the table with no warning; scoped `chezmoi apply` hash matches source.
- Delivery: focused commit on `main`, then push to `origin/main` after the privacy gate and rebase.
- Rollback: restore the cutoff warning block in `executable_ai-pace` and the old regression assertions, apply live, and revert this status entry.

## work-done concise summaries — docs(skills): make work-done summaries succinct prose

- Updated `work-done` Summarize rules: simple local dates, separate `Commits` and `Avg/day` header lines, short high-level bullet points per repo, few representative short SHA links.
- Rewrote the current `docs/work-done/20261213T000000->20261219T172519.md` report to match.
- Verified: focused skill tests pass; live `~/.agents/skills/work-done/SKILL.md` matches source.
- Rollback: restore prior wording in skill and report.
- Delivery: focused commit and push to `origin/main`.

## work-done output path — docs(skills): save work-done reports under docs/work-done

- Added an Output section to `work-done` requiring `docs/work-done/<begin>-><end>.md` using simplified local timestamps.
- Verified: skill admission tests pass; refreshed work-done admission cost; live `~/.agents/skills/work-done/SKILL.md` applied via scoped chezmoi apply. Unrelated dirty work excluded.
- Rollback: revert the skill, README, admission ledger/reference and task status changes.
- Delivery: focused commit and push to `origin/main`.

## c4d-gemini wallpaper — fix(i3): use c4d-gemini at startup

- Scope: use `dim/editing/c4d-gemini.jpeg` in shared `ubuntu-start` path for i3 login and `ubs`; preserve all other startup actions.
- Verified: startup regression RED then GREEN; bash syntax, diff check, and deployed-script comparison covered before delivery.
- Rollback: restore `c4d-black-rainbow.jpg` in startup script and docs, deploy, and apply prior image.
- Delivery: focused session commit and push to `origin/main`; unrelated dirty work excluded.

## Black rainbow wallpaper — fix(i3): use c4d-black-rainbow at startup

- Scope: use `dim/editing/c4d-black-rainbow.jpg` in shared `ubuntu-start` path for i3 login and `ubs`; preserve all other startup actions.
- Verified: startup regression RED then GREEN; bash syntax, diff check, and deployed-script comparison covered before delivery.
- Rollback: restore `fn-jonesy-cool.jpeg` in startup script and docs, deploy, and apply prior image.
- Delivery: focused session commit and push to `origin/main`; unrelated dirty work excluded.

## Screensaver shortcuts — chore(fish): remap screensaver shortcuts

- Preview and apply the two power-options shortcuts, refresh the live fish catalog, then check both Space expansions without launching the timer.
- `sofs` selects the next daily 10 AM launch. `ssd HOURS` schedules a one-shot launch. The former delay and SSH mappings are preserved as comments, and `sofss` remains available for 10 AM.
- The README, screensaver guide and smoke checks describe the new names. See the smoke checks for physical wake and early wake by input. Roll back by restoring the prior source and live mappings and refreshing.
- Verified: shortcut-scoped refresh exited 0; installed `sofs`, `ssd` and `sofss` expanded correctly without execution. All 10 timer tests passed, and the README audit returned `pass_no_change`.
- Automatic approval review blocked publication to `origin/main`. The focused local commit is prepared on the upstream tip to keep the unrelated sprite shortcut commit out of delivery. See the [publication review incident](postmortem/2026-11-22-screensaver-shortcut-push-review.md).

## spr shortcut — chore(fish): add sprite directory shortcut

- Add `spr` in the Fortnite directory section. It expands to `cd ~/Pictures/fn-sprites`. Preview reported zero conflicts and the README gate passed.
- Verified: merged the row into the migration-preserved live catalog; refresh-config exited zero and the installed checker captured the exact Space expansion without executing it. Delivery target is origin/main.
- Manual check: type `spr` and Space in a new fish shell, then cancel. Remove the source and live rows and refresh to roll back.

## tbo shortcut — chore(fish): add tbo OBS directory shortcut

- Complete: tbo expands to `cd /mnt/usb-8tb/obs` in the existing directory-related command section; no conflicts were commented.
- Scope: directly observed session edits only; stage separate smoke-test and postmortem-ledger additions while preserving pre-existing hunks.
- Verification: refresh-config completed with exit 0; generated fish syntax passed; registered expansion inspected; repeat helper preview returned changed=false. README gate returned pass_no_change; all 21 fish-alias tests passed (43.858s); targeted postmortem ledger check passed.
- Delivery: commit on main and push to origin/main after focused checks and staged review.
- Remaining: unrelated dirty work excluded; default sandbox startup remains unresolved with a verified approved-route workaround.
- Rollback: remove the tbo mapping and refresh configuration.

## Vesktop shortcuts — chore(fish): add Vesktop and Discord shortcuts

- Complete: applications mappings `v vesktop`, `kav killall vesktop`, and `kad killall discord`; previous `v ./start.sh voice` preserved as a comment.
- Scope: session 01a136c2-4774-7b12-88c6-333b2b1bb714; helper could not detect successful writes, so direct conversation write evidence governs. Only session additions in mixed smoke-test and ledger files are eligible.
- Verification: refresh-config exited 0; generated fish syntax passed; all three installed expansions inspected without executing mapped commands; repeat previews returned changed=false. README gate returned pass_no_change; all 21 fish-alias tests passed in 27.697 seconds. Targeted incident ledger check passed.
- Delivery: commit on main and push to origin/main after staged review.
- Remaining: unrelated baseline dirty work stays excluded; default sandbox startup remains unresolved with the verified approved execution workaround.
- Rollback: remove these mappings, uncomment the previous v definition, and run refresh-config.

## Jenkins history scrub — security: scrub historical CI credentials

- Complete: rewrote all 18 local branch histories to replace two Jenkins API
  tokens and one hard-coded third-party bearer credential with explicit
  placeholders; restored the SSH `origin` without pushing.
- Scope: 691 commits mapped; 430 commit IDs changed, 261 stayed identical, and
  none were dropped. Messages, identities, timestamps, and topology were
  preserved except object IDs necessarily changed by sanitized content.
- Verification: exact-value scan found zero occurrences across 5,883 objects;
  the independent public-history auditor found zero issues across 691 commits
  and 5,192 blobs; all 18 tips map correctly; reflogs and unreachable-object
  inventories are empty before final closeout verification.
- Delivery: one local security/documentation closeout commit; explicitly no
  push. Exact force-with-lease commands live in
  `/tmp/ai-cli-jenkins-REPORT.md`.
- Remaining: GitHub still holds the pre-rewrite graph until the operator runs
  the report commands. Credential rotation/revocation remains an external
  operational responsibility.
- Rollback: the verified temporary bundle is retained only through final local
  verification, then destroyed so the scrubbed checkout cannot recover the
  removed values.

## Commit confirmation — docs: repeat commit and push confirmation

- Complete: canonical AGENTS guidance requires the commit hash and actual push status at both ends of delivery replies; durable feedback records the preference.
- Scope: direct-write attribution for session 01a15a20-5ada-7791-b991-6d09afcb0242; only the new refresh incident ledger entry is included from the mixed ledger file.
- Verification: README gate returned pass_no_change; diff whitespace and targeted postmortem ledger checks passed.
- Delivery: commit on main, then push to origin/main after candidate privacy review.
- Remaining: unrelated tmux/postmortem/prompt changes excluded. Full refresh remains blocked by unrelated live MIME settings drift.
- Rollback: remove the four-line delivery rule; preserve the append-only feedback history.

## Expanded confirmation — docs: include full commit message in handoff

- Complete: bottom confirmations include the full Git subject/body, a plain-language change summary, hash, and actual push status.
- Scope: directly observed AGENTS.md and append-only feedback edits; helper could not detect writes for this session.
- Verification: README gate pass_no_change; scoped diff whitespace check passed; exact candidate privacy review required before commit.
- Delivery: commit on main and attempt push to origin/main; earlier commit efacead remains local after a non-fast-forward rejection.
- Remaining: unrelated postmortem references/ledger and tmux prompt excluded; configuration refresh still blocked by existing MIME settings drift.
- Rollback: restore the prior confirmation wording; preserve append-only feedback history.

## Remote integration — chore: merge upstream before guidance push

- Complete: merged origin/main at 94eef13 with the two local confirmation guidance commits, preserving both histories.
- Verification: automatic merge completed without conflicts; README, merge whitespace and exact candidate privacy checks run before commit.
- Delivery: push the merged main to origin/main after commit; preserve unrelated edits via the named commit-confirmation-push-preserve-local stash until restoration.
- Remaining: full refresh remains blocked by existing MIME settings drift; unrelated postmortem edits and tmux prompt stay outside the commit.

## Summary ending — docs: put full commit message last in summaries

- Complete: canonical instructions and durable feedback put skipped checks/risks before the bold commit status, with the full recorded commit message last.
- Scope: direct-write fallback for session 01a15b52-f3a9-7e12-8679-288fba9267a0; the scope helper could not recognize this conversation's writes. Only AGENTS guidance, the appended feedback entry, and this milestone are included.
- Verification: refresh-config exited 0; README gate returned pass_no_change; scoped whitespace check passed. Exact candidate privacy gate must pass immediately before commit.
- Delivery: commit on main and push to origin/main after candidate review.
- Remaining: pre-existing postmortem references, staged/unstaged ledger edits, incident documents, plan, and prompts remain excluded; no implementation changes or runtime tests needed.
- Rollback: restore the previous AGENTS wording; retain append-only feedback history.

## Screensaver shortcut — feat(i3): add Alt+Shift+S screensaver shortcut

- Complete: left Alt (keycode 64, Mod1)+Shift+S launches the existing media preview on key release; Super+Shift+S remains available. Tracked template, README, usage and smoke checklist agree.
- Scope: direct-write fallback for session 01a15bd7-794d-7263-bbaa-935a7367f78c; the helper reports no recognized writes despite the pre-write baseline and observed edits in the conversation. Include only the shortcut/doc hunks, its incident and corresponding no-new-learning ledger record, plus this milestone.
- Verification: defining assertion observed RED then GREEN; focused independent checks4/4passed. Live i3 validation exited0 with existing wheel-command deprecation warnings; refresh-config exited0; reload succeeded. Injected Alt+Shift+S emitted the expected IPC binding, displayed the screensaver and Escape dismissed it. README gate returned pass_no_change; targeted incident ledger check and whitespace check passed. Exact staged privacy review is required before commit.
- Delivery: commit on main and push to origin/main after scoped staged review and privacy checks. No remaining implementation work or blockers.
- Remaining: preserve all unrelated baseline dirty work, including other hunks in README, smoke tests and the ledger. Physical keyboard acceptance remains manual; injected X11 behavior is verified.
- Rollback: remove the new Alt binding from tracked and live i3 configuration, then reload i3. Live i3 is unmanaged by chezmoi; no private live configuration is committed.

## Left monitor DND — fix(i3blocks): show DND before volume

- Complete: the secondary bar includes the existing clickable DND helper immediately left of volume, refreshing every two seconds. Source and preserved live config were updated; i3 reloaded successfully.
- Scope: session 01a15f91-de0d-7691-ab2b-7b47ceafde79; the helper detected no writes, so directly observed conversation edits govern. Only the DND hunks in README, smoke tests and postmortem ledger are included.
- Verification: live protocol reproduced the absent block before the fix and emitted `dnd → volume → calendar` afterward. Pause state stayed false. Targeted postmortem check and whitespace check passed; README gate returned pass_no_change.
- Delivery: one focused commit on main, then push to origin/main after staged privacy review. Initial review blocked a machine-specific ledger home path; the public candidate uses the repository-standard placeholder.
- Remaining: unrelated dirty work excluded; full refresh stopped safely at the pre-existing media-screensaver conflict. Visual and click verification remain manual.
- Rollback: remove only the DND stanza from source and preserved live secondary config, then reload i3.

## Volume clicks — feat(i3blocks): mute and unmute with clicks

- Complete: left-click explicitly unmutes; right-click explicitly mutes. Middle-click and scrolling retain their behavior; pywal colors load from HOME.
- Scope: direct-write fallback for session 01a15fe6-bffc-72d2-90b7-01a0f98f2637; scope helper detected no writes. Include only session additions in mixed README, smoke tests and incident ledger.
- Verification: defining regression observed RED then GREEN; fresh regression and Bash syntax checks pass. Refresh exited 0; exact installed source comparison passed. Real mixer checks for buttons 3/3/1/1 returned off/off/on/on and restored the original unmuted state. README gate pass_no_change.
- Delivery: one focused commit on main, then push to origin/main after exact staged privacy review. No implementation blockers remain.
- Remaining: preserve all unrelated baseline work. Physical mouse clicks remain manual.
- Rollback: restore the prior two click handlers and apply the volume script.

## Super mute toggle — feat(i3): toggle speaker mute with Super+M

- Complete: left Super (keycode 133)+M uses the existing speaker mute toggle and refreshes i3blocks. AGENTS.repo and append-only feedback require validating and reloading i3 after successful rf when i3 configuration changes. README and audio smoke checks describe the shortcut.
- Scope: direct-write fallback from the active conversation; helper recognized no writes. Include only observed shortcut/guidance/doc edits, the desktop-access report and its no-new-learning ledger entry. Mixed files retain unrelated hunks; public ledger aliases use the established placeholder home.
- Verification: refresh-config exited 0; i3 config validation exited 0 with existing wheel-command deprecations; reload returned success. Two injected Super+M presses toggled mute yes/no/yes and restored the initial state. README gate pass_no_change; targeted incident-memory check and whitespace check passed. Exact staged privacy review is required before commit.
- Automated validation warning: postmortem-memory tests passed 25/26; full-corpus coverage fails on absent placeholder home roots. Targeted report check passes. No unrelated corpus repair included.
- Delivery: one focused commit on main, then push to origin/main after staged checks. No remaining shortcut implementation work or blockers.
- Remaining: preserve all pre-existing and unattributed dirty files. Physical keyboard and subjective listening checks remain manual.
- Rollback: restore the previous Super+M binding in tracked and preserved live i3 config, then reload i3. Preserve append-only feedback history.

## Tcu directory shortcut — feat(fish): add tcu directory shortcut

- Complete: tcu expands to cd ~/coding/track-codex-sessions in the cdn section; existing tcs remains available and no conflicts were found.
- Scope: direct-write fallback for session 01a1645a-7540-7161-97de-cd4af4ec8701; helper recognized no writes. Only the shortcut, inspection report, its ledger entry and this milestone are eligible.
- Verification: refresh-config exited 0; host-preserved alias template was explicitly deployed and regenerated. Generated fish syntax, loaded tcu query and tcu/tcs definitions passed. README gate pass_no_change; targeted incident-memory check passed.
- Delivery: commit on main and push to origin/main after isolated candidate privacy review. No remaining implementation work.
- Remaining: unrelated staged and unstaged changes excluded; interactive expansion was not executed. Existing fish sessions may need reloading.
- Rollback: remove only tcu from the directory template, deploy it and regenerate shortcuts.

## Tw directory shortcut — feat(fish): update tw project shortcut

- Complete: `tw` expands to `cd ~/coding/triway-nextjs` in the sch section; its former mapping is preserved as a comment. Host-preserved alias inputs were explicitly deployed before a scoped refresh completed.
- Scope: direct-write fallback for session 01a1646d-0e19-7761-8e31-c948597f84d1; the helper detected no writes. Only the shortcut, two incident reports, their reviewed ledger entries and this milestone are eligible. Public ledger aliases use the established placeholder home.
- Verification: absolute and normalized requests are no-ops; generated fish syntax, installed abbreviation queries and template/live byte comparison passed. README gate returned pass_no_change; both targeted incident-memory checks passed. Exact candidate privacy review is required before commit.
- Delivery: one focused commit on main, then push to origin/main after isolated candidate review. No remaining shortcut implementation work or blockers.
- Remaining: preserve unrelated staged and unstaged work. Interactive keystroke expansion remains manual; existing fish sessions may need reloading.
- Rollback: remove the new tw mapping, restore its commented predecessor, deploy the reviewed directory template and regenerate shortcuts.

## Kitty scrollback — chore(kitty): increase scrollback to 500k lines

- Complete: Kitty retains up to 500,000 native history lines; tmux remains at 50,000 lines per pane. README and scrolling smoke checks match the configuration.
- Scope: directly observed config and documentation edits; the session helper did not recognize the writes, so direct-write fallback governs. Unrelated dirty work remains excluded.
- Verification: Kitty-scoped refresh-config exited 0; Kitty parsed both source and installed configuration as 500000. README gate returned pass_no_change; scoped whitespace checks passed. Exact staged privacy review is required immediately before commit.
- Delivery: one focused commit on main, then push to origin/main after staged review. No implementation blockers remain.
- Remaining: existing Kitty windows retain their original cap; create fresh windows to use the new limit. Full-buffer stress testing remains manual.
- Rollback: restore scrollback_lines to 50000 and apply the Kitty configuration with refresh-config.

## Twitch Grid shortcut — feat(fish): add va directory shortcut

- Complete: `va` expands to `cd ~/coding/twitch-grid` in the cdn section, with no conflicts. The smoke checklist and inspection incident describe deployment and verification.
- Scope: direct-write fallback for session 01a164f7-98eb-7040-9aea-282edf65b987; the scope helper recognized no writes. Include only the shortcut, smoke check, incident, its no-new-learning ledger object, and this milestone. The public ledger alias uses the established placeholder home; local attribution stays in the existing working ledger.
- Verification: scoped refresh-config exited 0; installed catalog matches the rendered template; Fish and Bash definitions were inspected without executing the mapping; repeated absolute request is a no-op. Generated Fish syntax and targeted incident-memory check passed. README gate returned pass_no_change. Exact staged whitespace and privacy review are required before commit.
- Delivery: one focused commit on main, then push to origin/main after staged review. No remaining shortcut implementation work.
- Remaining: preserve all unrelated dirty work, including other ledger changes. Unrestricted refresh retains the existing Kitty conflict; interactive keystroke expansion remains manual.
- Rollback: remove only va from the directory template, deploy the reviewed catalog and regenerate shortcuts.

## Handoff format — docs: standardize command-first task handoffs

- Complete: task handoffs start with three visible direct commands and immediate expected-output blocks, followed by Verified, Use and Implemented. Matching README/smoke checks and both chronological preference entries travel with the policy.
- Scope: only this session's handoff-format hunks, its refresh incident/ledger record, and this status milestone. Preserve unrelated README/recruiter edits, GitHub remote policy, Kitty changes, incident work and prompts.
- Verification: canonical/installed Handoff Format blocks match; count/order/visibility assertions and scoped whitespace checks passed. The targeted incident-ledger check exited 0. An initial commit was blocked by a real-home-path alias; the scoped public candidate now uses the existing neutral placeholder and the unchanged privacy gate passes. README gate: handoff coverage updated in this change; staged README retains the existing hook/stack/setup order.
- Activation: required refresh-config was attempted and stopped on existing Kitty monitor_font.py drift. The installed AGENTS file is ignored/unmanaged, so only its owned handoff section was merged; personalized policy remains intact. Fresh-model behavior was not tested.
- Delivery milestone: docs: standardize command-first task handoffs; commit on main and push the configured origin/main after staged review. No application deployment is relevant to this configuration/documentation commit.
- Remaining: unrelated dirty work stays local; broad refresh remains blocked by the existing Kitty conflict. No blocker to publishing the saved, scoped handoff policy.
- Rollback: revert the handoff policy/docs change and restore only the corresponding installed handoff section; keep feedback history append-only.

## Concerts directory shortcut — feat(fish): add cnc concerts shortcut

- Complete: `cnc` expands to `cd /mnt/usb-8tb/concerts` in the personal section; no conflicting mappings. The live migration-preserved alias file was updated only for this mapping and shortcuts regenerated.
- Scope: direct-write fallback for session 01a1844a-5079-7113-9579-fe6597e7762a; helper recognized no writes. Only the shortcut, inspection incident, its ledger record and this milestone are eligible. All pre-existing ledger hunks and other dirty work remain excluded.
- Verification: generated Fish syntax, loaded abbreviation query/definition and repeated-request no-op passed; targeted incident-memory check passed. README gate returned pass_no_change. Staged whitespace/privacy checks must pass immediately before commit.
- Delivery: one focused commit on main, followed by push to origin/main. No remaining shortcut implementation work.
- Remaining: unrestricted refresh-config stopped at existing .config/mimeapps.list drift; targeted shortcut regeneration succeeded. Interactive keystroke expansion remains manual.
- Rollback: remove only cnc from the template and live catalog, then regenerate shortcuts.

## Discord pronunciation — fix(notifications): pronounce Discord name as bitcoin

- Complete: Discord speech replaces the exact text `ビットコイン・スタッカー` with `bitcoin` in sender names and message bodies, including sender-only link announcements. Popup text stays unchanged.
- Scope: direct-write fallback for session 01a188c2-0c65-7fc0-9a92-25cfa01ce41b; the scope helper detected no writes through the orchestration tool. Include only the helper, defining test, notification guide, Discord README row, pronunciation smoke check and this milestone. Preserve every baseline-dirty hunk unrelated to this change.
- Verification: defining test failed before implementation; focused suite passed 91 tests and basedpyright reported 0 errors/warnings/notes. Scoped refresh-config exited 0; installed helper matched source and produced the expected channel, DM/link and body phrases. README gate returned pass_no_change. Fresh pre-commit checks passed: 91 focused tests, zero type-check diagnostics, README pass_no_change. Scoped staging required elevated Git metadata writes and then succeeded; the incident and its no-new-learning ledger entry ship with this task. Exact staged privacy/whitespace review is required before committing.
- Delivery: one focused commit on main, then push origin/main. Implementation and deployment complete; no blockers. Subjective listening and real incoming-message acceptance remain manual.
- Rollback: remove the exact pronunciation replacement and apply the helper; existing Discord speech activation and volume persist unchanged.

### Discord pronunciation remote-integration follow-up

- Milestone: pronunciation committed as `45777de`; the first push was safely rejected because origin/main had advanced. Both candidate and normal commit-hook privacy checks passed.
- Resolution: fetch and conflict-free normal merge prepared with no history rewrite; remote privacy-gate fixes combine with existing local fixes. All unrelated dirty work remains excluded.
- Verification: integration privacy-gate suite passed 60 tests; notification suite exited 0 (91 tests confirmed by the earlier fresh run). Exact staged whitespace, sub-3 MB blob sizing, README gate and candidate privacy review passed. Push receipt is the final delivery check. No application behavior changes beyond the pronunciation rule. Subjective listening remains manual.
- Next: commit the reviewed integration and push origin/main; no deployment service applies to this dotfiles repository.

## cg video shortcut — feat(fish): add cg video shortcut

- Complete: cg expands to the requested looping mpv command with the absolute USB concert-video path; no conflicts.
- Scope: session 01a189a3-f878-7453-aa21-176919d7c433; direct-write fallback because the scope helper could not detect orchestration writes. Only the alias, inspection incident, its isolated ledger record and this milestone are included.
- Verification: refresh-config completed; generated Fish syntax and exact loaded expansion passed; repeated request is a no-op. README gate returned pass_no_change; targeted incident ledger check passed. Privacy review and staged diff inspection precede commit.
- Delivery: one commit on main, then push origin/main. No implementation blockers or remaining work.
- Remaining: preserve all baseline dirty work, including unrelated ledger hunks. Playback and interactive keystroke expansion were not exercised. USB mount must be available.
- Rollback: remove cg from the source and live alias catalog, then refresh shortcuts.

### cg delivery follow-up

- Milestone: shortcut committed as 5331db7; automatic review blocked the initial push before execution.
- Verification: GitHub confirms the configured Kevin-Mok/ai-cli-workflow destination is public and the authenticated viewer has ADMIN permission. Restricted network and guessed executable-path diagnostics were resolved by approved read-only access and executable discovery.
- Delivery: record the incident in a follow-up commit, then retry the scoped series push to origin/main. Unrelated dirty files remain excluded; playback remains untested.

## Weather scraping recovery — docs: record weather scraping recovery

- Complete: reviewed cacheable issuance-redirect workaround and preserved unresolved extraction evidence; restored live publication remains separate from failed48/48 reliability acceptance.
- Scope: direct-write fallback for session01a189a0-c670-74f3-b8b8-aed63509182a because the helper cannot recognize nested tool writes. Only two weather finding sections and three reviewed report records enter the candidate; unrelated dirty memory sources and reference sections remain excluded.
- Verification: targeted canonical report checks pass; companion scraper49tests plus local browser fixture pass, and automatic18:30publication reached the deployed API. README gate pass_no_change for this knowledge-only scope; exact isolated candidate privacy check required before commit.
- Delivery: one focused documentation commit on main, then push to origin/main. Scraper implementation/plans/tests ship separately on feat/playwright-diagnostics in scrape-weather-network.
- Remaining: unrelated dirty work and all private runtime artifacts stay outside commits; original extraction cause and24-hour/DST reliability remain unverified.
- Rollback: remove only these two scoped findings/reports, preserving all other reviewed knowledge.

## Workspace padding — fix(i3): increase workspace button padding

- Complete: minimum button widths increased from 144/95/144 to 204/155/204 logical pixels; the live excluded config received only these substitutions.
- Scope: session 01a189d6-659e-71b1-8f30-e97365a5f8ee direct-write fallback; unrelated baseline hunks remain excluded.
- Verified: refresh completed, config validation exited 0 with existing wheel-binding deprecations, one reload succeeded, and live IPC returned 204/155/204. Workspace smoke check and 17 status-layout tests passed; README gate pass_no_change. Exact candidate privacy gate runs before commit.
- Delivery: one focused commit on main, then push origin/main. No implementation work remains.
- Limits: physical pixel spacing and clicks not inspected; widths are minimums scaled by DPI.
- Rollback: restore minimum widths to 144/95/144 in source and live config, validate and reload once.

## Right-screen bar font — fix(i3): reduce right-screen bar font

- Complete: HDMI-0 main-bar font reduced from50pt to35.6pt, equivalent to27px at135DPI; other bars remain30pt and50pt. Source and excluded live config match.
- Scope: session01a189d8-b778-7141-a732-c6d7a7b4e2df direct-write fallback because the scope helper did not recognize orchestrated writes. Only the font, matching smoke check, activation report, its isolated ledger entry and this milestone ship.
- Verified: refresh-config completed; deployed config validation and one reload passed; live IPC confirmed all three font sizes. Existing wheel-binding deprecation warnings remain. README gate pass_no_change. Targeted postmortem ledger check and exact staged privacy review precede commit.
- Delivery: one focused commit on main, then push origin/main. No implementation work remains; preserve unrelated dirty files/hunks.
- Limits: screenshot pixel measurement was not performed; conversion assumes135DPI. No web deployment applies.
- Rollback: restore main-bar font50 in source and live config, run refresh-config, validate and reload once.

## Wallet directory shortcut — chore(fish): add wallet directory shortcut

- Complete: wl expands to `cd ~/coding/wallet-gas-cost` in cdn; previous Watson definition retained as a comment. Matching smoke check and reviewed inspection incident included.
- Scope: session 01a18d7e-f7a1-7861-8cd3-6aa283efaf9e; direct-write evidence because the helper did not detect nested tool writes. Include only this session's ledger record; preserve unrelated ledger hunks and two other-session reports.
- Verification: installed abbreviation and Fish syntax pass; repeated request is a no-op; README gate pass_no_change. Focused suite cannot parse unchanged tests/test_fish_alias.py:74 and ran no tests. Targeted incident check and staged privacy review precede commit.
- Delivery: one focused commit on main, then push origin/main (Kevin-Mok/ai-cli-workflow). No implementation work remains; full refresh is blocked by pre-existing mimeapps drift, while scoped catalog regeneration succeeded.
- Limits: interactive typing was not exercised. The invalid test identifier remains outside session scope.
- Rollback: remove wl from directory source/live catalogs, uncomment its Watson mapping, and regenerate shortcuts.

## Bar block order — fix(i3): put redshift before volume and music

- Complete: 4K status order is Redshift, volume, Spotify, calendar; source and installed config match. Existing smoke checks updated.
- Scope: session 01a18ddf-fce9-70b1-9518-7e2fe3cf457a; direct-write fallback because the scope helper cannot detect nested tool writes. Include only the bar template, two smoke expectations, scheduler regression expectation, activation incident, its ledger record and this milestone.
- Verification: refresh-config succeeded with approved home-write access; i3 validation exited 0 with existing wheel-command deprecations, one reload succeeded, and populated deployed renderer confirmed the named block order. README gate pass_no_change; targeted incident ledger check passed. Focused layout regressions: 21 unit tests passed; scheduler expectation updated for the requested order after its initial failure, then rerun before commit. Exact staged privacy review precedes commit.
- Delivery: one focused commit on main, followed by push origin/main (Kevin-Mok/ai-cli-workflow). Preserve unrelated dirty ledger records and reports.
- Limits: visual placement and clicks remain manual; no application deployment applies.
- Rollback: restore volume, Redshift, Spotify, calendar order in the template, refresh configuration, validate and reload i3 once.

## TradingView shortcut activation — docs(fish): record TradingView shortcut activation repair

- Complete: reconciled the missing tv entry into the unmanaged installed directory catalog, preserved existing mappings, and regenerated shortcuts with refresh-config. Repository template already contained the correct mapping.
- Scope: session 01a18e24-2f9c-7ae0-8c18-988f03f6804b direct-write fallback; only the incident report, its ledger record, and this milestone ship. Other dirty records and reports remain excluded.
- Verified: refresh-config succeeded; fresh isolated fish reports tv as cd ~/coding/jay-tradingview; fish -n passed; targeted incident coverage check passed; README gate pass_no_change. Exact candidate privacy gate precedes commit.
- Delivery: one documentation commit on main, then push origin/main. No shortcut implementation change remains.
- Limits: existing interactive terminal may require sourcing key_abbr.fish; interactive typing was not exercised.
- Rollback: remove only the tv line from the installed directory catalog and regenerate shortcuts; retain unrelated mappings.

## Chrome link previews — docs(agents): require Chrome for link previews

- Complete: canonical and active AGENTS instructions explicitly select Google Chrome for link previews; durable feedback appended.
- Scope: session 01a198d2-8b34-7bc0-b1e6-25c90be219f8; direct-write fallback because the helper did not detect orchestrated writes. Only the Chrome additions and this milestone ship; pre-existing PR-review additions and all other dirty work stay excluded.
- Verified: refresh-config exited 0; active instruction readback passed; README gate pass_no_change; exact candidate assertions, whitespace and privacy checks precede commit.
- Delivery: one focused commit on main, then push origin/main. No implementation work remains.
- Limits: browser launch and already-running session adoption were not tested.
- Rollback: remove the Chrome rule from canonical and active instructions; preserve the append-only feedback history.

## Grok Bot shortcut — feat(fish): add gb abbreviation for grok-bot

- Complete: gb expands to grok-bot in work; previous git branch mapping preserved as a comment. Installed preserved catalog reconciled and refreshed.
- Verified: second refresh exited 0; isolated fish registration/readback and fish -n passed; README gate pass_no_change; targeted incident ledger check passed.
- Delivery: user explicitly requested automatic fish-alias push; include the skill policy and related README/smoke documentation with the pending gb mapping, then commit and push origin/main. Preserve unrelated dirty work.
- Limits: grok-bot never executed; existing terminals may need to source key_abbr.fish. No new manual check needed: existing shortcut activation smoke check covers preserved catalogs.
- Rollback: remove the new gb entry, uncomment git branch in source and installed catalog, then refresh.

## Fish-alias automatic push — feat(fish): push shortcut changes automatically

- Scope: strengthen existing commit guidance with explicit invocation authorization and automatic upstream push; preserve no-op and local-only handling, unrelated-work exclusions and normal failure reporting.
- Baseline: previous gb delivery stopped for separate commit authorization despite the skill requiring a commit.
- Verified: skill metadata valid; independent delivery scenarios passed; installed delivery section matches canonical source; refresh exited 0; gb registration and fish syntax passed; README gate pass_no_change. Staged review/privacy checks run before commit.
- Delivery: one focused commit with pending gb mapping, this policy, required incident learning and scoped documentation; push origin/main. No force-push or unrelated commits.
- Rollback: restore previous delivery paragraph; gb can be reverted independently by restoring git branch in both source and installed catalog.


## Right-screen Redshift — feat(i3): duplicate Redshift on right screen

- Complete: HDMI-0 main bar duplicates the middle DP-2 Redshift block immediately left of volume, sharing its manual temperature and controls. README and smoke expectations updated.
- Scope: session 01a1998d-cea9-7e93-9818-af3a811e143e direct-write fallback; helper did not detect orchestrated edits. Stage only the bar insertion, related README/smoke hunks, incident, its ledger record and this milestone. Preserve all pre-existing dirty work.
- Verified: placement assertion RED then GREEN; block tests 7 passed and status-wrapper tests 21 passed. refresh-config exited 0; migration exclusion required the same insertion into the preserved live file. i3 validation exited 0 (existing wheel deprecations); restart succeeded and deployed output emitted Redshift, volume, calendar at preserved 1700 K. README gate pass_no_change; targeted ledger/privacy checks precede commit.
- Delivery: one focused commit on main, then push configured origin/main; no web deployment applies.
- Limits: physical visual placement and mouse clicks remain manual. Future migrated installs may need direct bar synchronization because chezmoi excludes preserved targets.
- Rollback: remove only the four-line Redshift addition from source and preserved live main config, refresh, validate and restart i3.

## Firstmate directory shortcut — feat(fish): add Firstmate directory shortcut

- Complete: fm maps to ~/coding/firstmate in cdn, with no conflicting definitions. Reconciled migration-preserved installed catalog and refreshed.
- Verified: refresh exited 0; isolated fish abbreviation readback matched cd ~/coding/firstmate; generated fish syntax passed; README gate pass_no_change. Existing shortcut smoke procedure covers activation.
- Delivery: focused commit on main, then configured origin/main push; preserve unrelated dirty work.
- Limits: interactive typing and terminal wrapped-copy behavior were not exercised; no supplied command executed.
- Rollback: remove only fm from the source and preserved installed directory catalogs and refresh.

## Lavish dark preference — docs(lavish): prefer GitHub-style dark artifacts

- Complete: saved the public-safe preference for charcoal surfaces, light text, subtle borders and blue links; local Firstmate Lavish artifact restyled with light toggle preserved.
- Scope: session 01a1b293-7daf-76d1-b910-392c3a9a4dec direct-write fallback because the helper missed orchestrated writes. Commit only the new preference, browser incident, its ledger record and this milestone.
- Verified: README gate pass_no_change; feedback diff whitespace check passed; targeted incident ledger check passed. Privacy gate and staged review precede commit.
- Delivery: one focused commit on main followed by origin/main push. Preserve pre-existing edits in mixed feedback and ledger files.
- Limits: the ignored Firstmate .lavish artifact remains local and is not included; Chrome bridge and CUA unavailable, so browser rendering and toggle execution remain unverified. Prior static artifact checks reported contrast above 4.5:1 and preserved graph/content.
- Rollback: revert this focused commit to remove the recorded preference and incident; local artifact is independent.

## Prompt attachments — docs(agents): package external-model prompt attachments

- Complete: external-model prompts needing attachments require a ZIP with the compiled prompt, required files, upload note, and chat link; generated prompt ZIPs are ignored. The live global Codex instructions contain the same rule. Admission evidence is linked from the bounded ledger.
- Scope: direct-write fallback because this ephemeral conversation has no local session log. Commit only the rule, ignore pattern, admission record/link, new feedback entry, and this milestone; preserve earlier feedback and all unrelated dirty work.
- Verified: seven instruction-admission tests passed; vetted inventory has no missing/stale entries; direct/nested prompt ZIPs are ignored while Markdown and unrelated ZIP locations remain visible. README gate pass_no_change; exact staged privacy review precedes commit.
- Delivery: focused commit on main, followed by the configured origin/main push. No runtime research or service integration is part of this change.
- Limits: fresh-session behavioral adherence is untested. The rule was activated by a targeted live-file update; broad configuration refresh was not run from the side conversation.
- Rollback: revert the focused rule/ignore/admission changes and remove the rule from live global instructions; preserve append-only feedback history.

## Firstmate commit boundary — docs: record Firstmate privacy gate blocker

- Complete: Linux-config prompt-packaging commit `c184f63` was pushed to origin/main. Firstmate's session candidate and ignore-only subset were refused by the same 25 hashed privacy findings as unchanged HEAD; no Firstmate commit or push was made.
- Evidence: [baseline privacy report](postmortem/2026-11-06-prompt-zip-commit-privacy.md); reviewed source hash/aliases recorded with no new learning because the existing gate/safe-subset policy covers this case. No baseline matches were sanitized or classified as confirmed secrets.
- Scope: commit only the new report, its single source-ledger record, and this milestone. Preserve all earlier dirty report/learning/feedback/configuration work and the parent thread's Firstmate files.
- Verification: targeted learning coverage and exact-candidate privacy checks precede this documentation follow-up; the seven instruction tests, README gate and ZIP integrity checks already passed in this delivery.
- Delivery: documentation follow-up on main, then configured origin/main push. Firstmate remains locally dirty and blocked; remediation and upstream contribution authority are separate work.

## BTW file shortcut — feat(fish): add btw file shortcut

- Scope: add `btw ~/coding/btw.md` in the existing cdn file section; generated fish name is `nbtw`, expanding to `$EDITOR ~/coding/btw.md`. Preview found zero conflicts. No editor execution is part of verification.
- Verified: README gate `pass_no_change`; targeted incident ledger check passed; scoped refresh-config exited 0; installed syntax and real interactive `nbtw` + Space matched `$EDITOR ~/coding/btw.md` without execution. Because the live catalog is migration-preserved, only its new row was merged and refresh skipped unrelated managed-file application. Focused staged review and normal privacy hooks guard delivery.
- Delivery: one focused commit followed by configured origin/main push; preserve all unrelated dirty changes. Includes the inspection incident and its explicit no-new-learning ledger entry.
- Use: reload generated abbreviations in existing shells, then type `nbtw` and Space. Migration-preserved live file catalog receives only the reviewed mapping.
- Rollback: remove the new mapping from source and preserved live catalog, then refresh. Existing generic shortcut smoke procedure remains applicable.

## Cure shortcut — chore(fish): add cure concert shortcut

- Scope: add the exact cure mpv command in applications; no conflicts; preserve all unrelated dirty files.
- Atomic plan: preview and apply one mapping, document its safe check, run README gate, refresh, verify installed Space expansion, then commit and push origin/main.
- Verification before activation: helper preview/apply showed exactly one mapping and zero conflicts; README gate pass_no_change; lookup incident recorded with no new learning.
- Verification complete: refresh-config exited 0 (REFRESH COMPLETE); exact installed abbreviation checker passed syntax and interactive Space expansion without execution. Targeted postmortem ledger check passed. Migration-preserved live source received only the cure row; identical MIME duplicate restored.
- Manual test: source ~/.config/fish/key_abbr.fish, type cure then Space, inspect and cancel without execution.
- Remaining/risk: playback and USB file availability are not tested; no playback is executed.
- Rollback: remove cure mapping and refresh-config.
- Cursor follow-up prompt: Verify the installed cure abbreviation without executing mpv; preserve unrelated work and use the documented checker.
- Delivery: focused commit chore(fish): add cure concert shortcut, followed by push to origin/main; actual result reported in the conversation.

## Firstmate resume shortcut — feat(fish): add Firstmate resume shortcut

- Atomic plan: preview/apply fmc in work, README gate, shortcut-scoped refresh, installed Space expansion, focused commit and origin/main push.
- Scope: `fmc` expands to `codex resume -C /home/kevin/coding/firstmate`; zero conflicts. Preserve all pre-existing dirty changes.
- Verified: preview/apply exact diff, zero conflicts, README gate pass_no_change, targeted ledger check passed; shortcut-scoped refresh-config exited 0; installed syntax and real interactive fmc + Space expansion passed without execution.
- Activation: merge only the new row into migration-preserved live catalog; run refresh-config with unrelated managed-file apply excluded because existing duplicate MIME sources prevent broad chezmoi enumeration.
- Manual test: source ~/.config/fish/key_abbr.fish, type fmc then Space, inspect and cancel without Enter. Existing generic shortcut smoke checks apply unchanged.
- Rollback: remove fmc from template and preserved live catalog, regenerate shortcuts.
- Limits: Codex resume itself and wrapped clipboard paste are untested; supplied command is never executed.
- Cursor prompt: Verify fmc using the installed check-fish-abbr helper without executing Codex; preserve unrelated work.
- Delivery blocked: automatic approval review twice rejected focused commit/push to default main despite the user-supplied skill authorization. No staging, commit or push occurred. User confirmation requested; preserve unrelated work. Intended subject: feat(fish): add Firstmate resume shortcut.

## lc prompt shorthand — docs(agents): define lc prompt shorthand

- Scope: `lc` in user prompts means `/home/kevin/linux-config`; canonical rule, admission evidence and refresh incident only.
- Verified: 7 admission tests passed; README gate pass_no_change; targeted postmortem ledger check passed.
- Delivery: one focused commit and push to origin/main; actual SHA and push result reported in the conversation.
- Remaining: live refresh blocked by sandbox home/runtime writes and existing source/live instruction drift; three existing skill inventory warnings remain.
- Attribution: session 01a1e1bb-239d-7f41-9d1b-ef21b7fe0186, direct observed writes; scope helper did not detect tool-wrapped edits. Pre-existing mixed-file hunks excluded.

## Jonesy wallpaper — fix(i3): use Jonesy wallpaper at startup

- Scope: use fn-jonesy-cool.jpeg in the shared ubuntu-start path for ubs and i3 login; retain existing startup behavior.
- Verified: startup regression RED then GREEN; bash syntax and diff checks passed; live script matches source; pywal reports wallpaper set and records the requested image; i3 validation exits 0 with existing wheel binding deprecation warnings and reload succeeds.
- Activation: direct scoped install succeeded; full refresh-config blocked by pre-existing duplicate MIME destination sources. Fresh graphical login and wrapped command paste remain untested.
- Docs: README usage, existing wallpaper smoke check and inspection postmortem updated.
- Rollback: restore previous wallpaper path and deploy startup helper, then apply the prior image through apply-pywal-theme.
- Cursor prompt: Verify ubs and a fresh i3 login use fn-jonesy-cool.jpeg; preserve unrelated dirty work and diagnose duplicate MIME sources separately.
- Delivery: session-owned hunks only; commit fix(i3): use Jonesy wallpaper at startup, then push origin/main; result reported in the conversation.

## xhpp shortcut — chore(fish): add xhpp video shortcut

- Atomic plan: preview/apply the requested mapping, README gate, shortcut-scoped refresh, exact installed Space expansion, focused commit and origin/main push.
- Scope: applications mapping `xhpp "mpv /home/kevin/Videos/xhpp.webm"`; zero conflicts; preserve all baseline staged and unstaged work.
- Verified before activation: helper exact diff and zero conflicts; README gate pass_no_change; discovery incident resolved and recorded with existing-learning decision.
- Activation gate: merge only this row into the preserved live catalog; run the existing refresh-config with a disposable source containing only that catalog, then require installed syntax and exact interactive Space expansion before committing. This avoids applying unrelated dirty configuration.
- Manual check: load generated abbreviations, type xhpp and Space, inspect then cancel without Enter. Existing generic smoke-test procedure applies unchanged.
- Use/rollback: new interactive shells load xhpp; remove its row and refresh to undo. Playback is intentionally not executed.
- Cursor prompt: Verify xhpp using executable_check-fish-abbr with expected mpv /home/kevin/Videos/xhpp.webm; never execute playback; preserve unrelated work.
- Verified activation: shortcut-scoped refresh-config exited 0; installed checker passed Fish syntax and actual xhpp + Space expansion without executing mpv.
- Earlier delivery: automatic approval review blocked publication before execution. User then explicitly required always commit/push and authorized the skill correction plus pending shortcut delivery; focused delivery is resumed below. Playback, file availability and wrapped clipboard selection remain untested.

## Fish-alias delivery — fix(fish-alias): require focused commit and push delivery

- Complete: existing delivery rule explicitly includes verified configured default branches and required related docs, and resumes attributable pending work when mapping preview is unchanged. Fully delivered no-ops remain silent; actual approval denials remain binding.
- Verified: admission tests7/7 and skill frontmatter validation passed; independent four-case review passed after qualifying the overview. Vetted inventory has three existing unrelated warnings. See plans/fish-alias-delivery.md for atomic plan, manual checks and rollback limits.
- Activation/delivery gate: refresh reviewed installed skill and preserve live xhpp catalog through a disposable chezmoi source; require exact installed xhpp Space-expansion checker before isolated-index commit and origin/main push with normal hooks.
- Scope: skill, its existing admission and smoke check, session status/plan, durable correction and existing xhpp shortcut/incident only. Preserve all unrelated edits/index entries. No playback or clipboard acceptance is claimed.
- Commit: fix(fish-alias): require focused commit and push delivery. Actual hash and upstream result are reported in chat.

- Fish-alias activation verified this turn: scoped refresh-config exited0, installed skill matches reviewed source and exact xhpp + Space check passed without playback. Remaining delivery: focused commit and configured origin/main push.

- Fish-alias activation verified this turn: scoped refresh-config exited0, installed skill matches reviewed source and exact xhpp + Space check passed without playback. Remaining delivery: focused commit and configured origin/main push.

- Delivery verified: `52b4aa3` committed the skill fix and pending xhpp; origin/main push succeeded with both privacy gates passing. This documentation closeout records the observed result; no implementation work remains.

## Kitty font shortcuts — fix(i3): free font size shortcuts for Kitty

- Complete: remove i3 Ctrl+Alt+Up/Down Redshift grabs; existing Kitty mappings resize fonts by one point. Source and preserved live i3 file updated; refresh-config completed and i3 reloaded.
- Verified: defining assertion RED before removal, GREEN after; live i3 validation exited0 with existing wheel-command deprecations; loaded config has neither grab. Isolated real Kitty key events produced19→20→19pt. Targeted postmortem coverage and diff checks passed.
- Scope: direct-write fallback for session01a1ebab-0a47-72a3-8cd7-d2340faf8f66 because helper did not recognize wrapped writes. Only attributed hunks, activation report and its ledger record; unrelated baseline work excluded.
- Manual test: focus Kitty, press Ctrl+Alt+Up then Down; font grows and returns while Redshift stays unchanged. Outside Kitty these keys no longer adjust Redshift.
- Rollback: restore the two Redshift bindings in source and preserved live i3 config, validate and reload; this intercepts Kitty font keys again.
- Cursor prompt: Verify Ctrl+Alt+Up/Down reaches Kitty using an isolated display and preserve unrelated working-tree edits.
- Delivery: focused commit followed by origin/main push; resulting hash and actual push status reported in chat. No implementation remains; active-desktop key injection and unrelated mouse-wheel deprecations are outside scope.

## OpenCode transparent theme — feat(opencode): add transparent TUI theme

- Scope: `dot_config/opencode/cli.json` gains the `theme` block; new `dot_config/opencode/themes/opencode-transparent.json` copies the built-in v2.5.1 default theme with the main, raised, and diff backgrounds set to `transparent`. README and the `## Terminal` smoke check document the change in the same commit.
- Source reconciliation: the live `~/.config/opencode/cli.json` and theme file were written first, then copied into this repo because the managed targets were newer; `opencode.json` and the plugins directory needed no changes.
- Verified: both source JSON files parse and match the live targets byte-for-byte; `chezmoi diff` on the two opencode paths is empty; the staged diff passed the public privacy gate. Full `refresh-config` was not run because it would import or apply unrelated dirty managed sources from other sessions (for example `vetted-skills.md` and `delivery.md`); the per-path copy follows the repo's scoped-refresh precedent.
- Manual check: restart the OpenCode TUI in kitty and confirm the wallpaper shows behind text at the existing 0.9 opacity; `/themes` lists `opencode-transparent` as selected.
- Rollback: remove the `theme` block from `cli.json` or select the built-in `opencode` theme with `/themes`, then delete the theme file and re-apply.
- Delivery: focused commit and configured `origin/main` push; resulting hash and actual push status reported in chat.

## ai shortcut — chore(fish): add ai-pace shortcut

- Atomic plan: preview/apply `ai "ai-pace"` in basic, merge the conflict handling into the migration-preserved live catalogs, run shortcut-scoped refresh, verify installed Space expansion, update docs/status, then focused commit and origin/main push.
- Scope: `aliases/key_aliases.tmpl` adds `ai "ai-pace"`; `aliases/key_dirs.tmpl` comments the conflicting `ai ~/coding/ai-blog` directory mapping. Preserve all pre-existing dirty work.
- Verified: preview/apply exact diff; merged only the row and comment into the migration-preserved live catalogs; shortcut-scoped refresh exited 0 with REFRESH COMPLETE; generated Fish syntax passed; `executable_check-fish-abbr ai 'ai-pace'` passed without execution; 23 fish-alias tests passed.
- Manual check: after refresh, source `~/.config/fish/key_abbr.fish`, type `ai` then Space, inspect, cancel without Enter. Existing shells need a reload.
- Rollback: restore the prior directory mapping, remove the command row from source and preserved live catalogs, regenerate shortcuts.

## ai-pace handoff continuation — fix(ai-pace): repair apply backups, revert and adapters

- Scope: `dot_local/bin/executable_ai-pace` backup batches + manifest, revert latest batch, apply preview values/history old values, fish adapter quoting, context percent typo, overflow free-tier routing parity; `references/delivery.md` handoff convention; `docs/handoffs/2026-12-14-ai-pace-sync.md` continuation.
- Verified: timer fired and refreshed state; all `--for` adapters and `--details`; temp-HOME `--apply --yes`/`--history`/`--revert` (new and existing CLAUDE block) restored originals; temp-HOME auto-sync hysteresis applied and reverted fixture quota; `ai-pace --for fish | source` sets quoted values; `python3 -m py_compile` and `git diff --check` pass.
- Activation: installed `~/.local/bin/ai-pace` byte-matches source; full `refresh-config` skipped to preserve unrelated dirty managed files (per-path copy precedent). No live `--apply` run.
- Delivery: focused commit and `origin/main` push; resulting hash/status reported in chat.

## CLI-output trigger test — test(trigger-eval): verify terminal-output routing and polish TTY UX

- Complete: added routing regression cases for simple terminal-output prompts; `trigger-eval --prompt` now routes one request with color/emoji TTY sections, `NO_COLOR` color suppression, `--plain` ASCII and `--json` matched skills.
- Scope: direct-write fallback; helper could not identify an OpenCode session. Only `scripts/trigger-eval`, `tests/test_trigger_eval.py`, `README.md`, `docs/smoke-tests.md`, append-only feedback log and this milestone are eligible.
- Verification: focused trigger-eval tests passed with 8 subtests; `git diff --check` clean; `--plain` and `--json` route checks returned `cli-output`; staged privacy gate required immediately before commit.
- Delivery: focused commit on `main`, then push to `origin/main`; resulting hash and actual push status reported in chat.
- Remaining: unrelated pre-existing dirty and untracked work stays excluded; full `test_trigger_eval.py` retains two pre-existing active-pointer baseline failures.
- Rollback: restore prior `trigger-eval` output, remove the new tests/docs feedback lines and revert this milestone.

## ai-pace watch mode — feat(ai-pace): auto-refresh dashboard like watch

- Complete: interactive `ai-pace`/`ai` dashboard now auto-refreshes every 5 seconds on a TTY until Ctrl-C, using the alternate screen with a refresh/Ctrl-C footer. Added `--watch [SECONDS]` for explicit/custom intervals (including non-TTY) and `--once` for one-shot snapshots; non-TTY dashboard output and machine/action flags remain one-shot, and transient watch errors retry instead of exiting.
- Scope: `dot_local/bin/executable_ai-pace`, `tests/test_ai_pace_lanes.py`, README ai-pace paragraph, `docs/smoke-tests.md` ai-pace checks, this status entry, and `plans/ai-pace-auto-watch.md`; unrelated dirty managed files preserved.
- Verified: focused watch tests 6/6 and `tests.test_ai_pace_lanes` 71/72 (one pre-existing missing `private_opencode.json` error) passed; `py_compile` and `git diff --check` clean; live/source SHA-256 match after scoped chezmoi apply; PTY `ai-pace --plain` refreshed twice, restored alternate screen, and Ctrl-C exited 130; `--once` and piped runs produced one frame; invalid `--watch` combinations exited 2.
- Manual check: run `ai` in a terminal, wait 5 seconds for the timestamp/rates to refresh, then press Ctrl-C to restore the previous screen.
- Rollback: remove watch helpers/args and docs lines, restore the prior `dot_local/bin/executable_ai-pace`, apply the scoped chezmoi target, and rerun focused tests.

## Usage notify repeat — fix(usage): ignore reset timestamp drift

- Scope: `claude-usage-notify` treats `resetsAt` drift within one hour as same window instead of reposting an unchanged alert.
- Verified: drift regression RED then 10 notifier tests GREEN; live script deployed and live run/dry-run emitted no alert; targeted postmortem ledger check passed.
- Rollback: restore exact `resetsAt` comparison in the notifier and redeploy the script.
- Delivery: focused commit and push to `origin/main`; unrelated dirty work excluded.

## xqc swarm brief propagation and default count — feat(xqc-swarm): propagate slang to briefs and default to 3 clones

- Scope: `dot_agents/skills/xqc-swarm/SKILL.md` brief rule includes active user directives/slang and default clones change from 3-6 to 3; `docs/skill-admissions-current-main.json` refreshes xqc-swarm body cost and score.
- Verified: skill-admissions unittest 7/7 OK; trigger-eval accuracy gate PASS (63/69 unchanged, description untouched); scoped chezmoi apply live file byte-matches source.
- Rollback: remove the directives/slang clause, restore 3-6 default and prior cost numbers, and reapply the skill.
- Delivery: focused commit and push to `origin/main`; unrelated dirty work and concurrent work-done edits excluded.

## xqc swarm max clones — chore(xqc-swarm): cap swarm concurrency at 5

- Scope: `dot_agents/skills/xqc-swarm/SKILL.md` default 3 clones and max 8 replaced with max 5 in the ground rules and zerg-it dictionary entry.
- Verified: skill-admissions unittest 7/7 OK (body bytes unchanged); scoped chezmoi apply live file byte-matches source.
- Rollback: restore max 8 in both lines and reapply the skill.
- Delivery: focused commit and push to `origin/main`; unrelated dirty work excluded.

## cr shortcut — chore(fish): point cr at Claude resume

- Scope: `aliases/key_aliases.tmpl` comments `cr "codex resume"` and adds `cr "claude --dangerously-skip-permissions -r"`; migration-preserved live `~/aliases/key_aliases` reconciled with the same change. Postmortem records why the first refresh did not activate it.
- Verified: `refresh-config` exited 0 with REFRESH COMPLETE after live reconciliation; `executable_check-fish-abbr cr 'claude --dangerously-skip-permissions -r'` passed without executing the command; generated fish syntax passed `fish -n`.
- Rollback: comment the new row, restore active `cr "codex resume"` in source and live catalog, then refresh.
- Delivery: focused commit and push to configured `origin/main`; resulting hash and push status reported in chat.

## pywal wallpaper-derived accents — fix(pywal): derive accent hues from wallpaper palette

- Complete: `repair_palette()` now computes a chroma-weighted circular mean hue from extracted accents, quantizes it for idempotent restores, and spreads six paired accent families over a 90° arc instead of forcing fixed semantic red/green/yellow/blue/magenta/cyan hues.
- Scope: `scripts/executable_pywal-readable`, `tests/test_pywal_readable.py`, README and pywal comfort/smoke docs; unrelated pre-existing `docs/smoke-tests.md` hunk is left unstaged, and `docs/task-status.md`.
- Verified: 33 focused pywal tests pass; installed adapter matches source; live `c4d-red-black.jpeg` palette has hues 344.8°–75.5° with no green and all seven running Kitty sockets received it.
- Rollback: restore prior `comfortable_colors()` and tests/docs, reinstall adapter, and rerun `apply-pywal-theme`.
- Delivery: focused commit on `main`, then push to `origin/main`; resulting hash and actual push status reported in chat.

## 8TB USB path remap — chore(config): remap lf2 paths to usb-8tb

- Scope: `aliases/key_dirs.tmpl`, `aliases/key_aliases.tmpl`, `dot_config/fish/config.fish.tmpl`, `dot_config/fish/functions/ipad/rsync-ipad-vid.fish`, `dot_config/neofetch/config.conf`, and `scripts/executable_dual-monitor-slideshow` now point old `/mnt/linux-files-2` references at `/mnt/usb-8tb`; relocated `hv`/`snpv` point to `/mnt/usb-8tb/hevin` and `/mnt/usb-8tb/Pictures/ipad/marvel-snap`. Existing fstab and udev automount config unchanged.
- Reconciled live aliases and fish config, ran scoped `chezmoi apply` for neofetch and slideshow, and regenerated shortcuts with `sync-shortcuts`; generated `lf2`, `hv`, and `snpv` resolve to the new paths.
- Verified: `tests/test_fish_alias.py` and `tests/test_usb_8tb_automount.py` passed (29 tests, 19 subtests); no `/mnt/linux-files-2` refs remain in `aliases`, `dot_config`, or `scripts`; mount active as `/dev/sdc1` on `/mnt/usb-8tb`.
- Rollback: restore the six source files, re-apply managed targets, and regenerate shortcuts.
- Delivery: focused commit on `main`, then push to `origin/main`; unrelated dirty and untracked work excluded. Pre-existing unpushed `46db647` is also included by the branch push.

## OpenDesign transient invalid_api_key postmortem — docs(postmortem): record transient OpenDesign auth rejection

- Complete: added living postmortem and `local-opendesign-transient-invalid-api-key` operational-drift finding; ledger maps reviewed report hash. Distinguishes transient upstream 401 from stale-service `missing_api_key`.
- Verified: service env key matched stored key, `fix-opendesign-service --check` exited 0, direct API tests returned HTTP 200 (5 sequential, 16 concurrent), fresh `opencode run` printed `GO-CHECK-218`/`GO-CHECK-219`, and targeted `postmortem_memory.py check` reported no errors.
- Manual check: if `invalid_api_key` recurs, record UTC timestamps and run the postmortem diagnostics before rotating the key or restarting the service.
- Rollback: remove the postmortem, finding section, ledger finding/report entries, and this milestone; reapply the skill files.
- Delivery: focused commit and push to `origin/main`; pre-existing dirty/untracked work and unrelated ledger entry excluded.

## Eco swarm cap 10 — feat(xqc-swarm): allow 10 eco swarm workers

- Complete: swarm cap is 10 for all-eco workers, 5 otherwise, counted machine-wide; skill-audit PASS in `docs/skill-admissions-xqc-swarm.md`.
- Verification: skill admission/vetted tests show the same failures before and after; live skill matches source.
- Unverified: no swarm above 5 has run under the new rule.
- Rollback: revert the commit and rerun the scoped `chezmoi apply`.

## ai-pace-rs renamed to ai-pace-rust, ai shortcut switched — refactor(ai-pace-rust): rename crate and point ai at Rust port

- Complete: crate directory, package/lib/bin names, env seams (`AI_PACE_RUST_*`), state directory `~/.cache/ai-pace-rust`, build/bench scripts, harness records and docs renamed from `ai-pace-rs` to `ai-pace-rust`; Fish `ai` now expands to `ai-pace-rust`, and the old `ai "ai-pace"` row plus Python `pace` shortcut are preserved for the production Python dashboard.
- Scope: `ai-pace-rust/`, `scripts/executable_ai-pace-rust-build`, `scripts/executable_ai-pace-rust-bench`, `aliases/key_aliases.tmpl`, live migration-preserved `~/aliases/key_aliases`, `.gitignore`, README, `docs/smoke-tests.md`, plan/prompt/handoff and harness docs. Unrelated dirty `dot_agents/skills/postmortem-memory-fix/sources.json`, untracked work-done reports, `prompts/portfolio-site-ai-pace-rs-benchmark-extension.md`, and stray `os`/`subprocess`/`sys` stay excluded.
- Verified: `cargo test --release --manifest-path ai-pace-rust/Cargo.toml` all suites green; `gen.py --check` and `gen_write.py --check` parity; `scripts/executable_ai-pace-rust-build` installed `~/.local/bin/ai-pace-rust`; `ai-pace-rust --help` prints the renamed help; `fish -n ~/.config/fish/key_abbr.fish` and `executable_check-fish-abbr ai 'ai-pace-rust'` pass. Full `refresh-config` remains blocked by pre-existing `.agents/skills/gh-fix-ci` drift, so the migration-preserved live alias catalog was reconciled directly and `sync-shortcuts` regenerated abbreviations.
- Rollback: rename back to `ai-pace-rs`, rebuild/install, restore the `ai "ai-pace"` row in the repo template and live catalog, then rerun `sync-shortcuts`.
- Delivery: focused commit and push to configured upstream.

## ai-pace-rust moved to its own repository — refactor(ai-pace-rust): move the port to its own repo

- Complete: the crate, scripts, docs, plans, prompt, handoff and harness records now live in https://github.com/Kevin-Mok/ai-pace-rust with their 77 original commits; this repository no longer carries a copy. Plan: `plans/extract-ai-pace-rust.md`.
- Verified: extracted crate byte-identical to this repository before new commits; 111 tests pass in a fresh GitHub clone; installed binary built from `~/coding/ai-pace-rust`; live reload rebuilt and swapped the running process.
- Known: `gen.py --check` and `gen_write.py --check` report drift that predates the move (Python `ai-pace` changed in `a107e8b7`). The warm table benchmark measured 54.6 ms against a 50 ms budget on a busy machine; old and new binaries timed the same.
- Rollback: revert this commit and run the restored `scripts/executable_ai-pace-rust-build`.

## orch-eco orchestrator skill — feat(orch-eco): fan out N eco subagents under an orchestrator-only role

- Complete: new `orch-eco` skill (explicit N, `opendesign/deepseek-v4.1-flash-eco` workers, orchestrator never implements a shard), admission PASS at 186B description / 3174B body, frozen case `orch-eco-swarm`, vetted inventory entry, `sync-paths` registration, live `~/.agents` copy and `~/.claude` link.
- Verified: 7/7 admission tests pass; trigger eval 73/81 with gate PASS; two eco smoke shards ran and returned real reports; repo and live `SKILL.md` both 3397B.
- Unverified: no 3+ writer orch-eco run yet; model selection is proven only in OpenCode.
- Rollback: revert the commit, remove `~/.agents/skills/orch-eco` and its `~/.claude` symlink, then rerun `refresh-config`.
- Delivery: focused commit and push to `origin/main`; pre-existing dirty and untracked work excluded.

## orch-eco sizing retune — feat(orch-eco): default one worker, swarm 3, zerg 30, cap 20

- Complete: default `orch-eco` now spawns 1 eco worker under this eco orchestrator; `swarm` caps at 3; `zerg` is 10x swarm (30) clamped by a new 20-worker machine cap; explicit N still allowed, also clamped at 20.
- Verified: admission ledger refreshed at 200B description / 3473B body (cost 136.825, score 6.578); 7/7 admission tests and trigger gate PASS; live copy reapplied from source.
- Unverified: no real `swarm` or `zerg` run yet; the 20-worker cap is enforced by counting rules, not by an external limiter.
- Rollback: revert this commit, remove the live `~/.agents/skills/orch-eco` copy and its `~/.claude` link, then rerun `refresh-config`.
- Delivery: focused commit and push to `origin/main`; pre-existing dirty and untracked work excluded.

## feat(fish): point bw at Brightwick

Interactive Space expansion and fish syntax passed. Restore the commented Bloodwork row to roll back.

## Bloodstack brief check

Recorded the verified editor check in incident memory. The brief opened in Neovim after removing an unnecessary quoted expression. No change to the editor or terminal was needed.

## feat(fish): map bu to Bullet

Preserve the Buku shortcut as a comment. Verify interactive expansion with check-fish-abbr before commit.

## Brightwick drawing room brief check

Recorded the successful Neovim check and verified the handoff copies. Existing backup and terminal records block the shared ledger checker. Keep the shell command simple.
