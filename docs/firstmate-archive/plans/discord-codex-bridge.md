# Persistent private Discord conversation

Preserve the verified private chat workflow as an opt-in Firstmate operator feature.
Package the bridge, document its setup and shutdown, and verify the commit before switching the local service over.

- [x] Verify the local prototype steers an active Codex turn, starts an idle turn, and returns replies in Discord.
- [x] Finish portable configuration and owner, bot, channel, and thread checks.
- [x] Verify no history replay, no message loops, and safe handling of uncertain delivery.
- [x] Verify portable tests, the systemd example, and read-only preflight against the live bindings.
- [x] Verify the staged files with the privacy gate and documentation audience checker.
- [x] Activate the committed release with the existing delivery journal and verify the private branch push.

The scope helper could not attribute work in the isolated checkout.
The initial clean status and directly observed edits establish the explicit file set.

The existing Discord transport and its validation run have independent custody.
The local installation remains in service until the committed version passes preflight.
Operator credentials, account identifiers, transcripts, and runtime journals stay outside the committed tree.

The portable suite passed 12 cases, the documentation inventory checked 136 surfaces and 774 links, and the sample systemd unit passed verification.
The local activation and remote push results belong in the private delivery record after the commit exists.

## Scoped review corrections

- [x] Confirm R1 against Discord's Message Content documentation and place the portal requirement before preflight and activation.
- [x] Confirm R2 at the shared outbound chunk boundary: clear confirmed client rejections, retain ambiguous attempts, and preserve confirmed sibling chunks across restart.
- [x] Confirm R3 at both Gateway reads: consume close frames and clear session, sequence, and endpoint for 4007 and 4009 while preserving resumable state.
- [x] Add offline regressions covering both mirrored message kinds, partial chunk delivery, restart suppression, close frames before Hello and after Ready, and ordinary owner wakes after reconnect.
- [x] Run one focused offline bridge verification after tracing all changed paths.

The postmortem-memory lookup for `Discord HTTP rejection Gateway resume close code` returned `ext-retryable-adapter-and-schema-check`.
Its transport-recovery principle applies, but its SQLite and worker-startup remedies do not address these journal receipts or Gateway session fields; the code paths and Discord protocol documentation establish the specific fixes.
No live credentials, private journals, Discord messages, or service-state changes are required for this round.

The focused verification ran `bash tests/fm-discord-bridge.test.sh` against both the original HEAD bridge modules and the corrected modules.
The original modules produced 12 expected regression assertion failures: eight rejected-chunk cases across both message kinds and four invalid-close cases across both Gateway reads.
The corrected modules passed all 15 tests, including existing privacy, owner filtering, inbound steering, restart suppression, and transport-ambiguity cases.
Live activation, broad tests, lint, push, and CI remain with the outer executor; no service or private configuration was changed.

## Assistant message rendering

- [x] Update the two existing behavior assertions to require exact assistant text while preserving credential masking and Discord reply threading.
- [x] Observe both assertions fail against the existing renderer before removing its assistant label.
- [x] Remove only the added assistant label and update the configuration and reusable smoke-test expectations.
- [x] Re-run the focused portable bridge suite, including rejected-send and invalid-session recovery.

The postmortem-memory lookup for `Discord assistant prefix rendering` returned unrelated terminal-rendering guidance; it does not apply to the bridge's explicit speaker label.
The intentional RED run passed 13 tests and failed exactly the two updated assertions because the renderer still added `Firstmate: `.
After the one-line rendering change, `TMPDIR="$PWD/.tmp-bridge-test" PYTHONDONTWRITEBYTECODE=1 bash tests/fm-discord-bridge.test.sh` passed all 15 tests with exit status 0; its temporary directory was removed.
This includes privacy refusals, credential masking, user labels, reply threading, duplicate suppression, rejected-send retries, ambiguous-send holds, and Gateway invalid-session reconnects.
No repository-wide suite, lint, static documentation or privacy gate, deployment, commit, push, or CI phase ran here; those checks remain with the outer executor under this phase's restrictions.

The outer executor reports that a deployed release with this exact formatting change accepted the owner's ordinary Discord steer, restarted on the same journal, reattached to the bound Codex thread and live Gateway, and automatically sent an exact prefix-free bot reply which the executor read back.
That deployment started from the prior released implementation, so it does not establish exact-head rejected-send or invalid-session recovery.
The existing deterministic tests verify those recovery paths on this candidate; exact-head live recovery proof remains missing.
This test phase does not access live credentials or journals, send Discord messages, or change service state.

## Concise chat skill

- [x] Vendor the standalone Caveman Codex skill and its MIT license from upstream revision `542c12f47697c621473bbd5c33c0f7c2c2baa29f`.
- [x] Require Caveman Lite for Firstmate chat in Codex CLI and mirrored Discord through the existing supervisor instructions.
- [x] Document the public skill and add a fresh-session smoke check.
- [x] Verify chat behavior from a new Codex CLI session using the shipped revision.

The approved patch applied cleanly to the candidate.
The pinned-artifact reproducer first failed because `skills/caveman/SKILL.md` was absent; after applying the patch, both skill and license SHA-256 values matched the owner-supplied contracts exactly.
The postmortem-memory lookup for `Discord Caveman vendored skill missing` returned transport and configuration guidance, which does not apply to missing vendored instructions.
Before and after this change, `TMPDIR="$PWD/.tmp-bridge-test" PYTHONDONTWRITEBYTECODE=1 bash tests/fm-discord-bridge.test.sh` passed all 15 tests with exit status 0.
The worktree-local temporary test directory was removed.
These checks establish artifact identity and preserve deterministic bridge behavior; they do not establish fresh-session model interpretation or live Discord recovery.
Fresh-session Caveman behavior, exact-head live rejected-send recovery, and exact-head live Gateway invalid-session recovery remain unverified under this phase's live-access restrictions.
The prior executor-reported deployment evidence above remains separate from this candidate's offline results.
No lint, static analysis, full repository suite, documentation gate, privacy gate, deployment, commit, push, PR, or CI phase ran here; the outer executor retains those phases.

## Integration with the local validation branch

- [x] Merge the verified CI repair from `main` and retain both sets of entries in the documentation audience inventory.
- [x] Register both Discord Python modules and their offline suite with affected test selection.
- [x] Map the Caveman skill to documentation checks and preserve refusal for unmapped executable files.
- [x] Ignore only the local profile image under `assets/`.
- [ ] Complete the affected Linux checks for the exact bridge merge commit before publishing.

The earlier bridge release received an owner message from Discord and sent the exact prefix-free reply after a restart.
A fresh Codex session also verified Caveman Lite. Deterministic tests cover rejected sends and invalid Gateway sessions.

The combined-tree rehearsal initially refused the unmapped Discord gateway path. A focused regression now covers both bridge modules, the public skill, its license, and an unmapped source beside it.
The disposable rehearsal passed 15 bridge cases, both changed-base selections, coverage, and the documentation inventory.
The branch update uses the actual fetched `main` as the affected-test comparison base.
