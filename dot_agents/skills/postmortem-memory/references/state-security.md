# State and security boundaries

Use these reviewed findings to compare a failure with prior evidence. Check applicability and diagnostics before choosing a remedy; keep its verification scope and limits explicit.

## ext-csp-safe-browser-probe

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: wait_for_function string predicate blocked; unsafe-eval disallowed by Content Security Policy
- Applicability: Playwright probes against pages with a strict production CSP.
- Diagnostic checks: Determine whether the failing evaluator is part of the harness rather than the application.; Keep independent console, HTTP and external-request checks.
- Remedy: Use locator assertions to wait for control state; retain the strict CSP.
- Verification evidence: Corrected integrated browser probe completed search/context paging and attachment download with empty console/HTTP/external-request failures; CSP unchanged.
- Limitations: This verifies the corrected probe path; avoid relaxing CSP to satisfy a harness helper.
- Sources:
  - [2026-10-04-browser-csp-probe.md](/home/example/coding/discord-backup/docs/postmortem/2026-10-04-browser-csp-probe.md) (SHA-256 `5cfb990b3e57`; 1 alias(es), all retained in [sources.json](../sources.json)).

## ext-gitea-abuse-exposure

- Status: **verified_workaround**; root-cause confidence: **supported**; verification scope: **runtime**.
- Symptoms: new Gitea PID immediately CPU-heavy; junk unauthenticated route traffic; slow SQL and indexer cancellation under abuse
- Applicability: A personal Gitea instance where public registration/browsing is unnecessary during recovery.
- Diagnostic checks: Audit service access settings and logs for abusive route patterns.; Separate observed abuse reduction from hypotheses about SQLite amplification.
- Remedy: Disable unnecessary registration and OpenID signup, require sign-in for viewing when that matches the service's intended audience, then restart under the authorized operational scope.
- Verification evidence: The live access restrictions stopped the abusive expensive-route traffic and the service became responsive without an Nginx change.
- Limitations: Restricting browsing changes public access and is not a universal remedy for public forges. Database amplification remains a supported theory; PostgreSQL migration and upgrade were follow-ups, not completed fixes.
- Sources:
  - [2026-03-18-gitea-spam-induced-latency.md](/home/example/coding/fixes/docs/incidents/2026-03-18-gitea-spam-induced-latency.md) (SHA-256 `0739ee9baaa9`; 1 alias(es), all retained in [sources.json](../sources.json)).

## ext-locked-authorization-deadline

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: reset confirmation expires while awaiting quota lock; moderator permission revoked during queued mutation; pre-lock authorization allows stale reset
- Applicability: Queued privileged mutations whose authorization/deadline can change during lock waits.
- Diagnostic checks: Hold the mutation lock, queue a request, expire its deadline or revoke permission, then release.; Fetch current member roles and effective permissions at the point of mutation.
- Remedy: Recheck original deadline and current permissions inside the same lock immediately before mutation; use the locked returned prior value for queued feedback.
- Verification evidence: Expected failing reproductions preceded correction; final 51 tests and Pyright passed.
- Limitations: Development used no live Discord server. Runtime activation and real command smoke checks remain separate.
- Sources:
  - [2026-10-02-reset-confirmation-queue.md](/home/example/coding/twitter-cap-bot/docs/postmortem/2026-10-02-reset-confirmation-queue.md) (SHA-256 `255ebb927c01`; 1 alias(es), all retained in [sources.json](../sources.json)).

## ext-retryable-adapter-and-schema-check

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: OSError ends status/midnight worker; failed worker prevents shutdown; malformed SQLite schema passes --check; channel dereference before ready
- Applicability: Long-running Discord adapters with persisted counters and asynchronous startup/shutdown.
- Diagnostic checks: Inject HTTP/OSError/TimeoutError/client transport failures.; Validate actual SQLite columns, integrity, ID types and counter consistency.; Test pre-ready calls and shutdown after worker failure.
- Remedy: Normalize expected transport failures into retryable adapter outcomes, guard unset channels, shut down safely after failed workers, and validate persisted structure/data before reporting success.
- Verification evidence: Each recovery/schema/readiness reproducer was RED before correction; 30 tests passed and Pyright reported zero errors/warnings.
- Limitations: No real live Discord testing occurred; documented outage/atomicity limits remain. Code verification is not process activation.
- Sources:
  - [2026-10-02-adapter-verification.md](/home/example/coding/twitter-cap-bot/docs/postmortem/2026-10-02-adapter-verification.md) (SHA-256 `7981990b082b`; 1 alias(es), all retained in [sources.json](../sources.json)).

## ext-runtime-root-ownership-boundary

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: runtime destination rejects shared /tmp ancestor; repeat rehearsal changes generated credentials; credential-preservation guard correctly refuses redeployment
- Applicability: Temporary isolated deployment fixtures with protected reusable credentials and runtime directories.
- Diagnostic checks: Scope ownership checks within the workflow-owned runtime root.; Keep symlink rejection for every ancestor.; Reuse a mode-protected state directory for repeated harness invocations.
- Remedy: Enforce ownership only on owned runtime destinations while retaining ancestor symlink checks; reuse protected saved credentials across repeated rehearsals.
- Verification evidence: Host regressions and real Ubuntu rehearsal passed after correcting the boundary and state-dir handling; full infrastructure suite passed.
- Limitations: Do not weaken credential-preservation or other-writers guards to satisfy a fixture; shared ancestors may be valid while owned destinations still require strict controls.
- Sources:
  - [2026-10-04-vps-workflow-inspection.md](/home/example/coding/example-client-app/docs/postmortem/2026-10-04-vps-workflow-inspection.md) (SHA-256 `409c6dd1137b`; 1 alias(es), all retained in [sources.json](../sources.json)).
  - [2026-10-04-vps-recovery-implementation.md](/home/example/coding/example-client-app/docs/postmortem/2026-10-04-vps-recovery-implementation.md) (SHA-256 `db3fcc8d0ae1`; 1 alias(es), all retained in [sources.json](../sources.json)).

## ext-safe-error-correlation

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: Preview lead submission 500 without reference; raw Supabase error exposed to browser; configuration errors differ by route
- Applicability: Server routes persisting sensitive lead/attribution data and browser support flows.
- Diagnostic checks: Audit each branch for stable codes and request IDs.; Compare deployment environment variables to actual failing route configuration.; Correlate browser reference to structured server logs without logging personal inputs.
- Remedy: Use a shared safe error contract with stable codes and UUID references; log route/status/code/reference only. Correct missing server configuration and test persistence independently of notifications.
- Verification evidence: Sixteen focused tests and build passed; protected Preview and Production submissions later created matching lead/conversion rows and normal success state.
- Limitations: The full suite/typecheck/lint initially remained blocked by a pre-existing truncated test file; successful controlled data-path checks do not establish email delivery.
- Sources:
  - [2026-08-17-preview-lead-submission-diagnostics.md](/home/example/coding/example-client-app/docs/postmortem/2026-08-17-preview-lead-submission-diagnostics.md) (SHA-256 `552f9e8c9851`; 1 alias(es), all retained in [sources.json](../sources.json)).

## ext-snapshot-consistency-durability

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: relevance cursor stale during ingestion; successful media rename lacks directory fsync; queued channel starts after authentication failure
- Applicability: Concurrent readers and durable file/database operations.
- Diagnostic checks: Test relevance cursors across an ingestion revision.; Inject directory fsync and integrity failures.; Queue work behind terminal authentication failure.
- Remedy: Bind relevance cursors to transaction-consistent message revisions; fsync media directory entries before committing success; stop queued channel work after terminal authentication failure.
- Verification evidence: Expected regressions preceded narrow fixes; final 97 backend tests plus lint/mypy passed.
- Limitations: SQLite success does not itself prove renamed file entries survived power loss; filesystem durability checks must be explicit.
- Sources:
  - [2026-10-04-review-findings.md](/home/example/coding/discord-backup/docs/postmortem/2026-10-04-review-findings.md) (SHA-256 `cc3fd381068a`; 1 alias(es), all retained in [sources.json](../sources.json)).

## ext-snapshot-persisted-paths

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: snapshot path traversal through persisted ../ path; manifest claims complete despite missing attachments
- Applicability: Backup/snapshot exporters using persisted relative paths and attachment availability state.
- Diagnostic checks: Resolve and validate source containment and destination containment independently.; Test malformed persisted paths and queued/failed media.; Compare manifest completeness to every known attachment.
- Remedy: Use normalized constrained paths for both source and destination; include every known attachment in the manifest and exit nonzero for missing media.
- Verification evidence: Reviewer reproduced traversal; expected RED regressions preceded fixes; final 97 backend and nine browser tests passed.
- Limitations: These regressions used synthetic data. Source containment alone never guarantees safe destination construction.
- Sources:
  - [2026-10-04-review-findings.md](/home/example/coding/discord-backup/docs/postmortem/2026-10-04-review-findings.md) (SHA-256 `cc3fd381068a`; 1 alias(es), all retained in [sources.json](../sources.json)).

## ext-transactional-migration-validation

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: migration commits before validation; SQLite comparison accepts text IDs; rejected migration leaves schema partially changed
- Applicability: Persisted schema migrations and stored identifier validation.
- Diagnostic checks: Inject rejected migration and compare prior schema version, columns and data.; Check stored SQLite types rather than relying on coercive comparisons.
- Remedy: Wrap DDL, schema version changes and validation in one explicit transaction; require integer types for stored override IDs and reject malformed data actionably.
- Verification evidence: Rejected-v1 migration and malformed-ID regressions were RED then GREEN; 51 tests and Pyright passed.
- Limitations: Test validation does not establish migration of a live user's database; preserve backup and rollback scope.
- Sources:
  - [2026-10-02-reset-confirmation-queue.md](/home/example/coding/twitter-cap-bot/docs/postmortem/2026-10-02-reset-confirmation-queue.md) (SHA-256 `255ebb927c01`; 1 alias(es), all retained in [sources.json](../sources.json)).

## local-benchmark-host-context-guard

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: benchmark receives global AGENTS despite discovery-disabled flags; installed skill auto-injection contaminates candidate context
- Applicability: Isolated Codex CLI evaluation harness with explicitly excluded host instruction context.
- Diagnostic checks: Use zero-permit probes to inspect wrapper metadata without saving instruction bodies.; Recognize exact AGENTS and separate installed-root skill envelopes.; Keep guards for unknown framing and preserve supplied candidate/task content.
- Remedy: Apply disclosed symmetric host-context removal only to recognized user fragments; record counts/names rather than bodies and fail closed on remaining contamination.
- Verification evidence: Zero-permit probes reached budget gate without upstream calls; boundary regressions passed and all 14 held-out pairs later ran with no infrastructure errors.
- Limitations: This is an explicitly isolated benchmark adaptation, not permission to strip normal repository instructions. Runtime framing is version-sensitive.
- Sources:
  - [2026-10-03-metaprompt-benchmark-trial-infrastructure.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-10-03-metaprompt-benchmark-trial-infrastructure.md) (SHA-256 `8e4453378c36`; 2 alias(es), all retained in [sources.json](../sources.json)).

## local-browser-source-process-identity

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: artist metadata admits YouTube uploader as song; different Chrome profiles share MPRIS owner; proc cmdline arrives as one space-separated entry
- Applicability: Selecting one browser application while excluding other sites that omit source URLs.
- Diagnostic checks: Compare actual D-Bus owner/PID for the intended and unwanted source.; Verify separate --user-data-dir, not only profile picker identity.; Test both NUL-tokenized and rewritten single-entry proc command lines.
- Remedy: Launch a dedicated user-data directory, resolve the live MPRIS owner to its process and require the exact directory for selection and controls; preserve Spotify fallback.
- Verification evidence: 33 media tests and launcher regression passed; sign-in/playback established independent owner/process; installed helper rendered the intended dedicated source.
- Limitations: Sites within the dedicated process remain indistinguishable; reserve it for the intended player. Live YouTube-playing/FlaviBot-paused separation was fixture-covered, not observed at final deployment.
- Sources:
  - [2026-09-20-youtube-media-filter.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-09-20-youtube-media-filter.md) (SHA-256 `b4c0cf347c97`; 2 alias(es), all retained in [sources.json](../sources.json)).

## local-displayed-owner-control-binding

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: bar displays wrong player while browser track is active; cache write failure retains old click target; unresponsive browser hides healthy fallback
- Applicability: MPRIS status selection and click controls across multiple players.
- Diagnostic checks: Inspect structured live metadata and playback status.; Reproduce cache-write failure, stale identity and unresponsive-source cases.; Bind controls to last rendered unique owner and recheck current capabilities.
- Remedy: Prefer eligible playing tracks with a deterministic tie rule, read healthy fallback before potentially hanging calls, clear obsolete click state on cache failure, and require consumed display state plus current owner/capability validation before controls.
- Verification evidence: 24 new regressions and existing desktop checks passed; installed helper matched source and live rendering selected the actually playing browser over paused Spotify.
- Limitations: No live playback controls were sent; clicks/transitions were fixture-tested. MPRIS checks and actions are not atomic; a browser may retain stale paused metadata.
- Sources:
  - [2026-09-19-flavibot-now-playing.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-09-19-flavibot-now-playing.md) (SHA-256 `1fa8a032a220`; 2 alias(es), all retained in [sources.json](../sources.json)).

## local-fail-safe-test-transport

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: expected local 403 instead receives official HTTP 401 during RED; test accidentally sends unauthenticated network request
- Applicability: Proxy safety-boundary tests before the rejecting feature exists.
- Diagnostic checks: Inject fake upstream unconditionally, including expected local-rejection cases.; Prohibit real transport suite-wide.
- Remedy: Make the reproducer incapable of public network regardless of absent/regressed guard; preserve and conservatively account for the unintended attempt.
- Verification evidence: Fake-only RED demonstrated missing guard without network; subsequent guard tests passed with real upstream forbidden.
- Limitations: No model output was observed for the unintended 401, and server-side execution/billing was not independently known. A guard under test is not sufficient test isolation.
- Sources:
  - [2026-10-03-runtime-red-test-uninjected-upstream.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-10-03-runtime-red-test-uninjected-upstream.md) (SHA-256 `105198976749`; 2 alias(es), all retained in [sources.json](../sources.json)).

## local-ignored-merge-collision-preflight

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: Git ort merge overwrites ignored file despite --no-overwrite-ignore; literal bracket ignore pattern is not actually ignored
- Applicability: Git helpers protecting local ignored data during non-fast-forward merges and cleanup.
- Diagnostic checks: Verify ignored fixtures with git check-ignore, including literal glob escaping.; Compare NUL-separated ignored paths with computed incoming merge paths, including file/directory and directory-rename collisions.
- Remedy: Preflight ignored-data collisions explicitly before merging, retaining Git protection flag as a second check; preserve unrelated ignored directories and real conflict resolve/abort behavior.
- Verification evidence: Git 2.43.0 disposable reproducer overwrote ignored file with the flag; seven protection regressions and all 32 tests passed after explicit preflight.
- Limitations: The flag alone is insufficient for the demonstrated strategy/version. Do not reject every ignored path or create/merge a worktree without authorization.
- Sources:
  - [2026-10-05-worktree-ignored-merge-safety.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-10-05-worktree-ignored-merge-safety.md) (SHA-256 `316458264532`; 1 alias(es), all retained in [sources.json](../sources.json)).

## local-intentional-capture-target-apply

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: refresh snapshots live config then prompts to overwrite same target; chezmoi persistent lock while original interactive process remains; blank Git helper assignments cause whitespace failure
- Applicability: A refresh intentionally captures live Codex/Git configuration before an otherwise protected broad apply.
- Diagnostic checks: Inspect the exact target named by ChezMoi and existing interactive process.; Validate the captured diff and normalize only semantically blank helper assignments.
- Remedy: Force-apply only each intentionally captured managed target, then leave the broad apply unforced for unrelated conflicts.
- Verification evidence: Focused regression was RED/GREEN; a live refresh completed snapshots, exact applies, broad apply, shortcut sync and Fish reload without prompts; captured Git whitespace check passed.
- Limitations: Never generalize exact-target force to the full apply. Protected dirty-source ownership still requires preflight.
- Sources:
  - [2026-08-17-refresh-config-snapshot-prompt.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-08-17-refresh-config-snapshot-prompt.md) (SHA-256 `a019916583c5`; 2 alias(es), all retained in [sources.json](../sources.json)).

## local-ledger-invalid-link-diagnostic

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: argument of type NoneType is not iterable; malformed sources null hides finding field diagnostic
- Applicability: Persisted JSON with malformed source or finding link lists
- Diagnostic checks: Inject null or non-string link fields in a temporary ledger; Read complete structured errors, not just the nonzero exit
- Remedy: Validate field types and guard reciprocal-link membership before using malformed values; retain actionable finding and field errors.
- Verification evidence: Each defining temporary-fixture regression failed for the expected gap, then all 24 helper tests passed after minimal fixes; corrected discovery found no additional old reports.
- Limitations: Schema checks cannot establish that human-authored prose or source claims are true.
- Sources:
  - [2026-10-05-postmortem-memory-coverage-review.md](/home/example/linux-config/docs/postmortem/2026-10-05-postmortem-memory-coverage-review.md) (SHA-256 `65b00c1d9bc4`; 1 alias(es), all retained in [sources.json](../sources.json)).

## local-scoped-fixture-mcp-approval

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: MCP tool call requires approval but approval policy is never; fixture trace empty after requests spent
- Applicability: Authorized isolated benchmark fixture MCP under never-approval global policy.
- Diagnostic checks: Check actual per-tool approval behavior with synthetic CLI responses.; Separate infrastructure failure from candidate-quality failure and retain every charge.
- Remedy: Approve only the named fixture read/write/list tools and keep the exact enabled-tools allowlist, native filtering and disabled host; detect repeated approval failure before another permit.
- Verification evidence: Actual installed-CLI synthetic integration probe executed confined fixture reads/writes with zero remote/model calls; boundary tests passed; subsequent held-out execution had zero infrastructure errors.
- Limitations: This approval setting applies only to the controlled fixture, not arbitrary MCP tools. The original failed attempts stayed archived and charged.
- Sources:
  - [2026-10-03-metaprompt-benchmark-trial-infrastructure.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-10-03-metaprompt-benchmark-trial-infrastructure.md) (SHA-256 `8e4453378c36`; 2 alias(es), all retained in [sources.json](../sources.json)).

## local-quota-reset-chronological-replay

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: Old reset cohort returns after manual reset and bridges work across the reset.; Raw latest stale quota reading overstates remaining allowance.
- Applicability: Allowance-report replay joining account-wide quota snapshots to counted working time across manual resets.
- Diagnostic checks: Replay A, B, stale A chronological reset sequence; assert no elapsed-work duplication.; Replay rising used-percent followed by a stale lower reading; compare latest to accepted evidence.; Record distinct reset identities at one timestamp; verify conflict excludes attribution instead of relying on sort order.
- Remedy: Replay chronological reset retirement; ignore stale returns and choose latest from accepted non-stale evidence. Group each stream timestamp before retirement: conflicting same-timestamp reset identities clear pair baselines and add explicit quality. Preserve jitter and gap exclusions.
- Verification evidence: Three defining counterexamples failed intentionally before their corrections; 15 focused tests and final 101-test suite passed, with mypy 16 modules, Ruff/build and 47 smoke checks green.
- Limitations: Checks cover sanitized local fixtures; quota remains account-wide and model mix cannot identify intrinsic model cost. Live installation is a separate verification.
- Sources:
  - [2026-10-06-burn-reset-cohort-review.md](/home/example/coding/track-codex-sessions/docs/postmortem/2026-10-06-burn-reset-cohort-review.md) (SHA-256 `7301d78866bb`; 1 alias retained in [sources.json](../sources.json)).

## local-recap-cache-concurrent-lifecycle

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: Concurrent clear aborts reads, lock contention leaves stale generating state, or interrupted atomic writes block maintenance.
- Applicability: Asynchronous local recap caches with concurrent read/maintenance/generation.
- Diagnostic checks: Delete between exists/read, release a competing lock without a save, and leave a safe atomic temporary file after writer termination.
- Remedy: Treat disappearing files as missing, reconcile lock liveness without consuming attempts, and clean owned regular atomic temporaries under the maintenance lock. Preserve lock inodes and reject unsafe paths.
- Verification: All three defining cases observed RED; 17 recap, seven picker and eight recent CLI tests pass, with active-inference index-lock and cancellation checks.
- Limitations: Synthetic subprocess coverage is not provider availability evidence.
- Source: [Recent cache races](../../../../docs/postmortem/2026-10-07-codex-recent-cache-races.md).

## local-inherited-environment-assertion-output

- Status: **verified_workaround**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: unittest assertion prints a whole inherited environment, including credential-bearing values.
- Applicability: tests or diagnostics whose assertion operands include sensitive mappings.
- Diagnostic checks: inspect failure formatting; use synthetic cleared fixture environments and safe variable-name-only reporting.
- Remedy: use `patch.dict(..., clear=True)` for the fixture environment and boolean membership assertions, then record any actual disclosure without values and inform the user.
- Verification evidence: all seventeen runtime tests passed after fixture hardening; no environment dump was written to repo artifacts or a separate temporary log.
- Limitations: this prevents recurrence in the fixture but cannot erase transcript exposure. Credential rotation was not attempted or verified.
- Sources:
  - [2026-10-07-codex-recap-runtime-probe.md](/home/example/linux-config/docs/postmortem/2026-10-07-codex-recap-runtime-probe.md) (SHA-256 `85c19fb97675`; see [sources.json](../sources.json)).

## local-notification-provenance-before-fallback

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: internal notification audio leaks through ambiguous duplicate metadata; worker nickname review mistaken for internal provenance.
- Applicability: Codex notification event resolution using session metadata and conservative title fallback.
- Diagnostic checks: Reproduce one identity with guardian and CLI transcript metadata; test an ordinary worker with a reserved-looking nickname.
- Remedy: Collect internal exclusions before ambiguity fallback; classify source discriminants (including nested subagent.other) and explicit roles instead of arbitrary serialized metadata values.
- Verification evidence: Two defining tests observed RED, then 35 notification tests passed; changed helpers type-checked without errors.
- Limitations: Transcript format can drift; live hook trust and subjective speech acceptance remain manual.
- Sources:
  - [2026-10-08-notification-speech-provenance.md](/home/example/linux-config/docs/postmortem/2026-10-08-notification-speech-provenance.md) (SHA-256 `ab49bc9e58d8`; 1 alias, retained in sources.json).

## local-shortcut-template-input-execution

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: Literal command/path request text is evaluated as chezmoi template code during shortcut preview.
- Applicability: Helpers inserting user text into executable template sources.
- Diagnostic checks: Use an isolated harmless hostname expression; check whether delimiters are interpreted before apply. Do not execute output functions as probes.
- Remedy: Reject request template delimiters before any rendering or writing, unless a separately validated literal-escaping path exists.
- Verification evidence: Defining RED test observed acceptance; guarded helper rejects the request with unchanged fixture bytes. Final 15-test suite passes; installed helper matches guarded source.
- Limitations: Trusted existing chezmoi directives remain intentional. The guard covers newly supplied requests, not arbitrary existing untrusted templates.
- Sources: [fish alias validation fixtures](/home/example/linux-config/docs/postmortem/2026-10-08-fish-alias-validation-fixtures.md).

## local-digest-private-tool-provenance

- Status: **verified_fix**; confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: newest real conversations disappear as private_context while old recaps remain; public AGENTS or skill output mentions private-context guidance.
- Applicability: Private conversation digests that exclude tool results from model input.
- Diagnostics: Compare safe record types, call identities and arguments with exclusion reasons; do not log tool-result prose or private conversation text.
- Remedy: Screen actual private invocation identities (top-level and nested), executable arguments and private session/turn working directories. Do not scan irrelevant public tool-result mentions. Keep unknown executable input conservative, protect actual private access, and revise metadata screening fingerprints so old exclusions are rechecked without losing summary freshness or dispositions.
- Verification: Native-shape regressions reproduced false exclusions and private invocation gaps before fixes. 92 session tests pass; installed fixture verifies fifteen sessions, and live default exits 0 with five directories and thirteen recaps. An active conversation changing during inference remains explicitly stale.
- Limitations: Unknown source-edit scripts containing inert private-path literals can remain excluded; report incomplete coverage. Fixture inference does not establish provider availability.
- Source: [Missing recent directory sessions](../../../../docs/postmortem/2026-10-08-recent-directory-review-missing-sessions.md).

## local-notification-user-facing-completion

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: question audio without a user-facing answer; worker spawn copies completed parent responses; unknown identity falls back to MP3.
- Applicability: local Codex speech-mode event bridges using event payloads and transcript metadata.
- Diagnostic checks: inspect source/parent provenance and event-local last-assistant-message; reproduce worker, blank/missing, unknown and conflicting metadata cases; exercise installed CLI with an isolated silent player.
- Remedy: require unambiguous top-level cli/vscode metadata without parent linkage and nonblank string final text. Keep helpers/internal threads and unknown origins silent; missing-title MP3 fallback applies only to verified user-facing answers. Historical/copied transcript finals cannot establish readiness.
- Verification evidence: defining RED, 67 notification/speech tests GREEN, zero-error type check, private Dunst pass, refresh-config and target verification, installed eight-event probe with completion=one and false triggers=zero; real user/helper identity check.
- Limitations: exact historical playback unlogged; silent installed probes do not prove hardware listening. Other provenance formats fail silently. Broader193 suite retains one unrelated concurrent fzf/picker failure.
- Source: [2026-10-09-empty-attention-notification-audio.md](/home/example/linux-config/docs/postmortem/2026-10-09-empty-attention-notification-audio.md) (SHA-256 `6c3e5daec804`).

## local-restore-proof-current-boot

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: Partial all-green check lists accepted as server recovery. An earlier boot report certifies a later changed overlay. Unattributed HTTP or generic databases can substitute unrelated application evidence.
- Applicability: Local VM restore certification that gates subsequent cloning or recovery claims.
- Diagnostic checks: Reject missing named checks, wrong domain UUID and old boot nonce. Reproduce two boot cycles with actual qcow2 fixtures and bind normal shutdown to the current overlay. Inspect service-owned listener ports and configured database paths/schemas.
- Remedy: Require a complete explicit checklist; identify the marked domain and fresh per-start SMBIOS nonce; match stopped-domain shutdown evidence and overlay hash before sealing or cloning. Attribute HTTP and database checks to the actual restored services.
- Verification evidence: Defining RED regressions followed by35 host and12 checker tests; independent probe rejects old nonce and accepts current nonce; full264-test recovery suite passes with one optional live-VM skip.
- Limitations: Real libvirt boot, application/database acceptance and GNOME login remain operator checks. A nonce binds host-managed starts; it does not prove external networking or every runtime database sidecar is unchanged.
- Source: [Graphical VPS rehearsal](/home/example/coding/example-client-app/docs/postmortem/2026-10-09-graphical-vps-rehearsal.md) (SHA-256 `0371a96f2aee`; reviewed alias in [sources.json](../sources.json)).

## local-recap-same-key-input-replacement

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: Metadata-only Guardian refresh deletes a queued dialogue filename while its hash stays unchanged.; Queued or index-lock-waiting recap becomes unavailable and cannot retry its consumed content key.; Missing old input before UI publication although canonical equal-content replacement exists.
- Applicability: Asynchronous recap workers whose index refresh replaces decoded dialogue filenames even when dialogue content and generation identity are unchanged.
- Diagnostic checks: Re-extract metadata/tool-only source activity into a new dialogue filename with an unchanged hash, remove the old file and update while work is queued or waiting for the index lock.; Release the index lock before publishing the UI update to exercise the missing-input window.; Confirm one generation per UUID/dialogue/model/format key, actual input hash validation and cancellation during lock waits.
- Remedy: Refresh retained queued dictionaries from latest same-key metadata without reordering requests or consuming another attempt. Under the index lock obtain current same-key input; if cleanup preceded the UI update, recover its filename through the validated canonical manifest only for equal UUID/hash and verify actual SHA256. Snapshot before slow preflight, release the lock for inference, keep acquisition cancellable/deadline bounded, and reject delayed old results.
- Verification evidence: All three metadata replacement defining tests observed unavailable != ready before correction, then passed; all 36 recap tests passed, including unchanged-content call caps, lock cancellation and rejection of delayed old writes.
- Limitations: Verified with 36 scoped synthetic recap tests; no live provider or private session payloads. Matching generation identity does not certify that an old input filename still exists. Only validated canonical same-UUID/hash input may replace it; different content needs a new attempt identity.
- Source: [Codex priority refresh](/home/example/linux-config/docs/postmortem/2026-10-09-codex-priority-inspection.md) (SHA-256 `55a2a381970a`; reviewed in [sources.json](../sources.json)).

## local-privacy-reviewed-content-approvals

- Status: verified_fix; confidence: confirmed; scope: runtime.
- Symptoms: reviewed source/fixture blobs and public recovery runbooks blocked;
  an initial public approval incorrectly suppressed explicit private policy.
- Applicability: local staged-content privacy gates with reviewed legacy fixtures.
- Diagnostics: inspect exact indexed bytes privately; test altered approved blobs,
  missing/malformed policy and explicit private literal/path/metadata precedence.
- Remedy: bind category-specific approval to exact path/full-content hashes;
  snapshot validated policy and apply private prohibitions after public approvals.
  Store exact metadata identity approval only in external mode-0600 policy.
- Verification: 84 focused tests pass after defining RED; source, installed status
  and actual hook pass without HEAD/index changes. Independent review verified
  approval hashes/reasons and private-policy precedence.
- Limits: byte edits require fresh review; heuristic/binary/encoding and local-hook
  bypass limits remain. Neutral aliases require private machine-path mapping.
- Source: [privacy gate false positives](../../../../docs/postmortem/2026-10-16-privacy-gate-false-positives.md).

- Publication occurrence: a four-part browser version and synthetic URL userinfo triggered IP/email heuristics. Normalize public evidence to the browser major and construct the URL fixture structurally while retaining its original host/validation semantics. Approve only the confirmed public noreply identity in external mode-0600 policy; leave the scanner, built-in path restrictions and content approvals unchanged. Exact staged gate and whitespace checks passed; 128 unit/integration tests and TypeScript passed after the fixture rewrite. Source: [publication privacy review](/home/kevin/coding/twitch-grid/docs/postmortem/2026-10-22-publication-privacy-review.md).

## ext-content-filter-counter-reconciliation

- Status: **activation_pending**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: new chat stops counting but old chat remains in sent with zero retained
- Applicability: Persisted message counters introducing a content eligibility rule after events have already been recorded.
- Diagnostic checks: Compare qualifying history, retained flags and active event counts.; Reproduce four known chat events already unretained, then repeat recovery and reopen SQLite.
- Remedy: Pass positively identified rejected IDs from complete history into the atomic merge; deactivate active matching events and decrement sent once. Protect reset-inactive, live-protected and deleted IDs. Request Message Content for classification.
- Verification evidence: Exact four-chat and mixed deleted-tweet RED cases passed after correction; 216 tests passed including repeat recovery, reset, database reopen and rollback. Offline previews returned 4 to 0, 6 to 2, and 0 to 0.
- Limitations: Missing/deleted message content cannot be classified. No live restart or Discord verification; activation remains pending.
- Sources: [2026-10-20-pistol-chat-counting.md](/home/kevin/coding/twitter-cap-bot/docs/postmortem/2026-10-20-pistol-chat-counting.md) (SHA-256 `99cdb6d17d12`; aliases retained in [sources.json](../sources.json)).

## local-quota-reset-jitter-anchor

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: Consumption undercounts working time, shows duplicate same-minute reset rows and retires frequent valid quota readings.
- Applicability: Integer allowance deadlines drifting six to ten seconds within one coherent usage progression.
- Diagnostic checks: Inspect exact reset seconds and stale counts; reproduce signed ±6/±8/±10 drift and original-cohort returns. Check ±11 against the original anchor even after an intermediate reading.
- Remedy: Fixed ten-second tolerance from the original cohort anchor, retaining retirement, conflicts and real gaps. Keep matched work distinct from total model work.
- Verification evidence: Six regression cases observed RED; 85 focused tests, mypy and Ruff passed. Installed/source replay gives one row, 2 matched plus 1 genuine gap-excluded point, over three matched hours and one stale reading.
- Limitations: A real reset within ten seconds is indistinguishable; larger drift still splits. Missing observations and individual-model cost uncertainty remain.
- Source: [2026-10-20-consumption-reset-jitter.md](/home/kevin/coding/track-codex-sessions/docs/postmortem/2026-10-20-consumption-reset-jitter.md) (SHA-256 `248455f7bbd2`; registered in sources.json).


## ext-persistent-verification-profile

- Status: **verified_fix**; confidence: **confirmed**; scope: **runtime**.
- Symptoms: unchanged large-image retries repeat full reads after reboot or unrelated source edits.
- Applicability: private completed evidence for immutable-image retries; final seals stay fresh.
- Diagnostics: inspect incidental fingerprint inputs; exercise reboot/code stability, real mutations, partial evidence and cached-return races. Preserve an active old verifier's self-hashed files until its full check ends.
- Remedy: explicit verification semantics profile plus strict file/evidence/verifier identity. Promote only exact known complete legacy receipts with original timestamp; recheck inputs and preserve root/operation-lock boundaries.
- Verification: defining RED/GREEN; safe post-comparison installation; installed suite483 total/two skips/zero failures, helper11/11 and helper mypy pass, independent review clean. Existing controller type warning unchanged; CLI action help passes.
- Operator evidence: live exact completed legacy promotion/reuse succeeded without reread, preserving original UTC timestamp2026-10-21T17:43:11.946823+00:00; running proof and prerequisites pass.
- Limits: no cross-reboot/stopped-start reuse or authenticated acceptance yet. Metadata misses silent bitrot; privileged actors can forge the receipt; shared-library-only upgrades are unbound; USB renumbering may miss. Opaque legacy receipts need exact same-boot promotion.
- Source: [repeated image verification](/home/kevin/coding/triway-nextjs/docs/postmortem/2026-10-21-repeated-image-verification.md) (SHA-256 `d1bc903e7471`; registered in sources.json).


## local-gate-public-metadata-defaults

- Status: verified_fix; confidence: confirmed; scope: runtime.
- Symptoms: harmless home paths, effective Git identity emails and ordinary recovery filenames block an otherwise safe scoped commit.
- Applicability: commit-gate defaults explicitly permitting public metadata; standalone historical audit policy can remain stricter.
- Diagnostics: distinguish indexed source/docs from private archives, and Git metadata from authentication secrets. Compare source versus installed scanner snapshots; check exact candidate and actual hook without changing HEAD/index.
- Remedy: suppress only permitted built-in heuristics, then reapply explicit private literal/path rules at indexed, LFS and metadata boundaries. Keep actual token/key/password and blob-email checks. Ordinary recovery filenames need no hash approval; private archive directories remain blocked. This supersedes the older metadata identity-allowlist requirement for the commit gate.
- Verification: seven worker-observed RED failures preceded the fix; independent 49 gate, 14 history and one checkpoint test passed. Source checks on both real candidates and installed hook/status passed; refresh-config completed after matching-byte permission drift was reconciled only on four exact targets.
- Limits: allowed metadata can disclose local paths and identity by user policy; explicit private rules can still prohibit it. Existing dynamic-import typing diagnostics remain. Installed hooks require snapshot refresh after source changes.
- Source: [Public metadata commit blocking](../../../../docs/postmortem/2026-10-22-privacy-gate-public-metadata.md).


- Hook compatibility follow-up: inspect every active entrypoint before replacing a shared scanner snapshot. Preserve existing pre-push --hook-args protocol and prior-hook ordering; check exact outgoing commit trees (including non-tip commits), stored identities and messages independently of the index. All55 gate/14 history/one checkpoint regressions and the actual unchanged wrapper pass. Installer lifecycle expansion and annotated-tag auditing are outside this repair.

## ext-twitch-persistent-token-rotation

- Status: **activation_pending**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: Twitch extension asks for device consent after Chrome restart or access-token expiry.; API 401 overlapping successful hourly validation clears credentials without issuing refresh.
- Applicability: Public-client Twitch device-flow extensions with session-only credentials or concurrent validation/refresh.
- Diagnostic checks: Inspect token storage area and whether the returned refresh token is discarded.; Reproduce restart/expiry and gate hourly validation against an in-flight API 401; count renewal requests and inspect persistent removal after disconnect.
- Remedy: Persist access/refresh pair and account in TRUSTED_CONTEXTS local storage; keep pending approval session-only. Serialize single-use refreshes, save rotated pair before validation, retry API 401 once only after replacing the rejected token, retain state on transient errors, and guard writes by account generation.
- Verification evidence: Defining restart/expiry and validation/API401 overlap fixtures observed RED before correction. Exact session-only commit candidate passes100 tests, syntax, configured ZIP inspection and isolated Chrome logged-out setup/pages/menu checks. User reports reload/reconnection; actual renewal, restart and next-day acceptance remain unverified.
- Limitations: Local storage is not encrypted. Revoked/expired Public-client refresh tokens can require consent. Logged-out packaged runtime is not real OAuth acceptance; hosted help/privacy have not been republished.
- Source: [2026-10-25-daily-twitch-reconnect.md](/home/kevin/coding/twitch-following-extension/docs/postmortem/2026-10-25-daily-twitch-reconnect.md) (SHA-256 `a2a61ec22d9320a7d18295813bee5b6e050c688c171c3745aff37ee1b1842063`).

## local-backtest-decisions-at-availability

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: A future-available exit cancels an earlier pending entry before becoming actionable.; An exit emitted while flat or entry emitted while held is discarded even though the position changes before its availability time.
- Applicability: Deterministic event simulations where source time, availability time and execution time differ.
- Diagnostic checks: Construct decisions whose source-index order differs from availability order, including an exit sourced before entry but available while held and an entry sourced while held but available after exit.; Check both future truncation and extra 0/1/2-bar delays without replacing source ATR/risk snapshots.
- Remedy: Queue every source decision without deciding from source-time position state. At its first availability-qualified later open plus explicit delay, inspect current position state, consume once and apply documented exit-before-entry ties. Unknown future exits cannot cancel earlier pending entries.
- Verification evidence: Defining availability counterexamples observed RED then passed after the queue correction. Final 29 core and 129 full tests, typecheck, build and shift fixture CLIs passed; independent review reran the availability counterexamples and approved the core gate. A controlled reference-policy mutation failed its guard then causal policy was restored GREEN.
- Limitations: Evidence covers a pure bar simulation with supplied closed, revision-stable inputs. Nominal interval availability is not observed provider arrival, and there is no live broker or profitability evidence.
- Source: [2026-10-29-backtest-core-edge-cases.md](/home/kevin/coding/jay-tradingview/docs/postmortem/2026-10-29-backtest-core-edge-cases.md) (SHA-256 `d7e999a84dccb77f87c23a4dba06bfd6e3f497dcf727385fd45019790cbdc7a7`).

## local-backtest-known-open-before-intrabar

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: A newly entered tight stop sells at a more favorable stop above the raw open.; Scheduled opposite/time exits bypass a standing target on a favorable opening gap, overstating fill price; a later low can incorrectly override a known opening target fill.
- Applicability: OHLC-only long-position simulations with standing stop/target orders, scheduled next-open exits and adverse fees/slippage.
- Diagnostic checks: Exercise an entry whose stop distance is smaller than adverse entry slippage, both scheduled-exit/target-gap conflicts, a known opening target followed by a later low through stop, and an ambiguous intrabar both-hit candle.; Separate known opening facts from unknown intrabar order; assert exact adverse execution price and unchanged source risk snapshots.
- Remedy: For carried positions handle adverse opening stop gap, capped opening target gap, then scheduled market exits inside the levels. For remaining intrabar paths choose stop before target when both touch; apply adverse costs and no favorable target-gap improvement. A newly entered stop above raw open exits at the adverse raw open, not its favorable stop.
- Verification evidence: The tight-stop RED expected 99.95 instead of observed 99.99597699999998. Two scheduled target-gap REDs failed, then both returned capped 103.997975 instead of 119.94; the known-opening/later-low regression also passed. Independent review approved final 29/29 core tests; full suite129, typecheck, build and fixture CLIs passed.
- Limitations: Bar OHLC does not reveal intrabar sequence; stop-first is an explicit conservative assumption only while the position remains active. It is not TradingView Bar Magnifier equivalence. Costs/gaps can exceed ATR target risk, and numerical Pine parity remains unverified.
- Source: [2026-10-29-backtest-core-edge-cases.md](/home/kevin/coding/jay-tradingview/docs/postmortem/2026-10-29-backtest-core-edge-cases.md) (SHA-256 `d7e999a84dccb77f87c23a4dba06bfd6e3f497dcf727385fd45019790cbdc7a7`).

## local-strategy-explicit-causal-context

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: An extra runtime mode=pineParity property reaches the PMO execution adapter through typed-context object spreading.; A numeric higherTimeframe is coerced by a parser intended for resolution strings.
- Applicability: TypeScript execution APIs whose runtime callers may supply extra properties or values outside declared types.
- Diagnostic checks: Inject a display-only mode property at the public strategy boundary and inspect the actual downstream engine options.; Pass numeric versus string timeframe values; do not let a coercing parser substitute for boundary type validation.
- Remedy: Construct downstream execution options from explicit permitted fields and force confirmedOnly. Validate the public higher-timeframe value as string or null before invoking the resolution parser.
- Verification evidence: Independent mode and numeric-timeframe counterexamples defined the regressions. Final 38 strategy/167 full tests, typecheck, build and sealed/open/reject synthetic CLI matrix passed; independent review inspected explicit causal fields and found no remaining must-fix.
- Limitations: Types alone do not establish runtime policy. Evidence covers local pure strategy execution and synthetic fixtures; it does not prove provider arrival, numerical Pine parity or a live trading path.
- Source: [2026-10-29-strategy-input-boundaries.md](/home/kevin/coding/jay-tradingview/docs/postmortem/2026-10-29-strategy-input-boundaries.md) (SHA-256 `c886f914372c59dbd743f868e2994ddaa7da51e073093f79d38496e1ff926040`).

## local-backtest-opening-permission-timeline

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: A source-close entry remains queued across a session/data gap and fills after higher-timeframe permission was already revoked before the next supplied market open.
- Applicability: Bounded historical bar simulations with source-close signals, delayed next-open execution and higher-timeframe permission available independently between supplied chart bars.
- Diagnostic checks: Reproduce a permitted source signal followed by permission revocation at start+1800 and the next supplied open at start+3600; assert no stale-permission entry.; Exercise held-position revocation, unknown/empty required permission, standing stop/target gaps, detached provenance, legacy no-policy behavior and future-truncation stability.; Check strategy and historical paper callers propagate the execution timeline and apply assumed feed delay once.
- Remedy: Preserve causal source decisions, but pass a validated detached execution-permission timeline to the shared accounting core. At each market open consult only the latest point available by that open. A required false or unavailable state consumes queued entries without revival and exits held positions after standing adverse-stop/capped-target gap priority. Absence of a policy preserves legacy behavior; a supplied empty timeline requires permission and blocks entries.
- Verification evidence: The independent pre-patch gap reproducer entered at start+3600 despite revocation at start+1800. Nine defining RED failures preceded the correction. Final104/104 focused and204/204 full tests, typecheck/build and core/strategy/paper CLI matrices passed. Independent review replayed the original case (now blocked), checked legacy behavior and detached policy provenance, and approved14 verified claims with one external parity/performance gap. Two failure-path fixtures moved900 to1800 bars while retaining original failure/attempt/no-retry assertions and minimum-trade rules.
- Limitations: Code and deterministic fixture evidence only. The policy is immutable input for bounded historical replay, not a continuous permission-observation API or retained session journal. The explicitly non-executable signal-shift stress may omit the guard to expose stale-permission risk. No actual market final slice or paper session was used; numerical parity, feed arrival and trading edge remain unverified.
- Source: [2026-10-29-hierarchy-execution-boundary.md](/home/kevin/coding/jay-tradingview/docs/postmortem/2026-10-29-hierarchy-execution-boundary.md) (SHA-256 `6b90a04471240ea04c4d08b12d5deac0b0579f13f89d913c3e67f795877f23f6`).

## local-firstmate-zombie-fleet-lock

- **Activation pending.** Confirmed code fix; live supervision still needs proof.
- A zombie Codex process can keep its name and pass signal-zero despite being unable to supervise.
- Compare the host process state with the lock classification. A sandbox may hide the actual PID.
- Reject a proven Z state in the shared predicate, then let normal startup claim ownership. Do not clear a lock manually or restart unrelated processes.
- A real-zombie test failed before the fix and passed after it. A live owner stayed protected; normal acquisition preserved a queued wake. The patched host classified the actual zombie as stale.
- A stale classification is not a fresh watcher heartbeat or authorization to launch.
- [Current Firstmate incident](/home/kevin/coding/firstmate/docs/postmortem/2026-12-10-firstmate-watcher-stale-primary.md) (SHA-256 `15de8a069a`). The older opt-in retirement remedy is historical.

## local-privacy-contextual-fixture-detection

- Status: verified_fix; confidence: confirmed; scope: runtime.
- Symptoms: Published code and synthetic fixtures trigger email, IP, and credential shape checks.
- Applicability: Shared staged/outgoing Git scanner, local value reporting, and sanitization.
- Diagnostics: Replay the exact immutable tree without temporary approvals. Test private-shaped values near each permitted context.
- Remedy: Share narrow context checks across scanning, review, and sanitizing. Identify fixed public and synthetic values without tying them to a file.
- Verification: Four focused and 14 audit tests passed. The live hook accepts moved public fixtures and denies a private path rule. One residual attribution fixture still fails closed.
- Limits: Unknown credentials, human-style addresses, and unrelated IPs remain subject to detection.
- Source: [2026-12-04-privacy-scanner-context-false-positives.md](/home/kevin/linux-config/docs/postmortem/2026-12-04-privacy-scanner-context-false-positives.md) (SHA-256 `8deb5d26cf9b`).

## local-gitea-lfs-https-credential

- Status: verified_fix; confidence: confirmed; scope: runtime.
- Symptoms: `git push` to a self-hosted Gitea repo prompts `Username for 'https://git.kevin-mok.com':` even though `origin` is an SSH remote; account password is rejected.
- Applicability: SSH git remote whose Git LFS endpoint resolves to HTTPS basic auth, no host-scoped persistent credential helper, and a usable API token available outside the credential store.
- Diagnostics: Compare `git remote -v` with `git lfs env` (Endpoint/auth). Run `git credential fill` for the host and inspect `git config --list --show-origin` for `credential.*.helper`. Test the token against `/api/v1/user` and an LFS batch POST with `-u user:token`. Expect `lfs.url=ssh://...` to be ignored by Git LFS 3.4.1 when it still reports an HTTPS endpoint.
- Remedy: Add a host-scoped `store` helper after the empty `helper =` reset in git config, seed one `https://user:token@host` line in `~/.git-credentials` (mode 600), and keep a verified seeding script for token rotation. Do not rely on the 1-hour credential cache for LFS pushes.
- Verification: Seeding script verified the token against the API and wrote one credential line; `git push --dry-run` with `GIT_TERMINAL_PROMPT=0` uploaded the LFS object with no prompt; the real push moved `main` and a follow-up silent dry run printed `Everything up-to-date`.
- Limits: The token is plaintext in `~/.git-credentials` and duplicated from `~/.config/tea/config.yml`; rotation needs a script rerun. HTTPS basic auth remains required because the SSH LFS path did not work. A preserved `~/.gitconfig` target means the chezmoi template is only the repo record.
- Source: [2026-12-21-gitea-lfs-git-credential-prompt.md](/home/kevin/linux-config/docs/postmortem/2026-12-21-gitea-lfs-git-credential-prompt.md) (SHA-256 `cd727c7c21ec`).
