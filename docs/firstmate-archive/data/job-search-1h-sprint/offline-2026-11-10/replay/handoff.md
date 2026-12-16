# Concurrent Discord review replay handoff

The suspected race is confirmed through two real Node processes sharing one synthetic SQLite file. Interaction admission now shares the existing state/audit transaction. The coordinator owns integration, documentation, full-suite/build verification and delivery; this worker staged or committed nothing.

## Atomic work and evidence

- [x] Read complete accepted private offline plan and tracked plan; captured initial status (only coordinator plan dirty). Branch remains `fm/job-search-1h-sprint` at `aa2a035101441d9fc41961f3642ba52cb9b161e3`.
- [x] Defining separate-process RED before production edits: both authenticated handlers reached a test-only barrier immediately before their actual `updateLeadReview` call. First process committed approval plus note; second process, already past its old admission check, committed rejection plus note. Distinct child PIDs were asserted. Fresh SQLite persisted four events and rejected state, rather than the expected two events and first approval. This is persisted behavior, not a mocked call-count/source-text test.
- [x] Defining context RED: missing transaction admission allowed replay after a successfully retried rolled-back transaction and across leads after a note-only interaction.
- [x] Minimum GREEN: `updateLeadReview` uses `BEGIN IMMEDIATE`, checks existing audit interaction IDs before state mutation, and retains all state plus audit effects in that transaction. A narrow exported `ReplayedReviewInteractionError` maps only this case to the handler's existing `replayed_interaction` outcome. Existing signature/return type, allowlists, provenance binding and manual-only attestation stay intact. No new schema/types/dependencies/configuration.
- [x] Focused current regression command `pnpm test tests/connection-cli.test.ts tests/review-state.test.ts tests/discord-review-actions.test.ts tests/review-action-context.test.ts`: 43/43 passed across four files, no skips. This includes the actual CLI flow, all handler security/manual-attestation cases, original separate-process reproducer, global note-only IDs, complete rollback on the second audit write and retry, repeated context-free CLI review behavior.
- [x] Actual `node --import tsx src/cli.ts discord-review` against a private copy of GREEN proof returned `replayed_interaction` with expected exit status 2. SHA-256 before/after proves the SQLite file remained byte-for-byte unchanged.
- [x] Owned-path `git diff --check` passed.
- [ ] Coordinator: consolidated full suite with real rendering, TypeScript build, final independent evidence review, README/runbook/smoke plan integration, commit and Firstmate handoff. This worker did not claim those checks, start no-mistakes, stage, commit, push or merge.

## Owned files

- `src/db/store.ts`
- `src/discord/review-actions.ts`
- `tests/discord-review-actions.test.ts`
- `tests/review-action-context.test.ts`
- New `tests/helpers/discord-review-process.ts` (test-only scheduling barrier; it never replaces real SQLite writes).

`source-hashes.json` identifies the exact reviewed worker file versions. Other agents' plan/profile work was preserved.

## Private proof artifacts

- `separate-process-red.log`: intentional expected assertion failure, four audit events instead of two.
- `context-red.log`: intentional expected admission assertion failures (two failed, three passed).
- `focused-green.log`: 41 passed across owned test files.
- `review-regression-green.log`: final 43 passed including actual connection CLI and review-state.
- `persisted-effect-proof.json`, `separate-process-red.sqlite`, `separate-process-green.sqlite`: exact synthetic persisted effects, source temporary DBs and snapshot hashes; RED four/rejected, GREEN two/approved_for_manual_apply.
- `cli-replay.sqlite`, `interaction.json`, `authorization.json`, `cli-replay.log`: actual CLI replay against a copy of the GREEN snapshot, expected denial exit 2, exact database hash unchanged.

## Documentation notes for coordinator

Update the old open cross-process replay caveat to the bounded claim actually proven: concurrent authenticated offline handoffs sharing one SQLite database admit an interaction once together with its state/audit writes; repeated IDs retain `replayed_interaction`. Live Discord signature/socket authentication is still outside this test. Preserve the trusted-handoff disclaimer and manual application confirmation.

A useful manual smoke check reuses the same authenticated interaction JSON through two separate CLI invocations against the same fixture database, then confirms the first review state and audit count remain unchanged on replay. The committed reliable concurrent barrier test catches the original stale-admission interleaving deterministically.

Suggested Conventional Commit subject for this portion: `fix: serialize Discord review replay admission`. Scope can join the coordinator's resumed offline milestone commit with matching plan/docs.

## Review, limitations and operational notes

The transaction's write lock is acquired before the interaction-ID read, so other connections wait before admission; the successful state and both audit rows commit together. Any audit error rolls back prior state/audit writes and leaves the ID retryable. Existing audit rows are the admission ledger; no destructive migration or duplicate cleanup is performed.

No live accounts, network workflow sends, workflow model calls, applications, daemon/global configuration or portfolio writes occurred. TypeScript build and full rendering suite are deliberately left to the coordinator after shared APIs settle. The historical full-suite results are not claimed as rerun here.

Session rollout confirms model `gpt-6.1-sol`, reasoning `xhigh`. The rollout has no explicit `configuredFast` or effective serving-tier field. Loaded global config says `service_tier = "default"` and `fast_default_opt_out = true`; Fast appears disabled by configuration, while effective serving tier remains unverified.

Read-only postmortem search query: `concurrent SQLite replay audit transaction`; inspected `ext-snapshot-consistency-durability` (`verified_fix`). Its transaction-consistent reader principle applies, but the source was not this admission bug and no prior remedy was assumed. The new test failures above were intentional RED cases. Setup encountered a stale missing optional skill path and a missing skill-referenced supporting test-writing file; catalog skills were read, no repository remedy was needed, and the coordinator was notified. No product command unexpectedly failed.
