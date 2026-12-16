# PR1 repository rename: no supported live reconciliation

Read-only diagnosis is complete. Product code is not the remaining blocker. No
respond/fix round, configuration change, DB write, upgrade, daemon restart,
abort, new run or branch edit was performed.

## Verified same immutable repository

Both authenticated GET endpoints `/repos/Kevin-Mok/openclaw` and
`/repos/Kevin-Mok/job-search-ops` return:
- id:1180208719
- node_id:R_kgDORliOTw
- full_name:Kevin-Mok/job-search-ops
- html_url:https://github.com/Kevin-Mok/job-search-ops

Raw bounded receipts: identity-old-diagnosis.txt and identity-canonical-diagnosis.txt.
This verifies a rename/legacy alias to the same GitHub repository, not a new target.

## Current gate and preserved product repair

Run01M77A2SYVNG357PXD42K11PD6, ci/fix_review; findings ci-1..ci-4; PR
https://github.com/Kevin-Mok/job-search-ops/pull/4 remains open/unmerged.
Published/registered head and actual remote branch are
7a9e17b9c39b81108d4155c4486427048f0a61e2. Local caller stays a6fc605d.
Product repair4224836419ac0d64f10f9273b6bab2420657a15d is committed and
preserved at detached managed checkout HEAD (no branch ref is asserted):
/home/kevin/.no-mistakes/worktrees/77ebc690db79/01M77A2SYVNG357PXD42K11PD6
It passed focused2/2 and full renderer test:ci462/31/zero skips plus build.
It was NOT published: pre-push attestation cannot resolve the renamed PR.
An additional read-only Git bundle preserves the exact repair commit at
ci-repair-4224836.bundle (HEAD4224836, prerequisite7a9e17b9); bundle verification
passed. This writes only task proof, not refs/run records/source. It prevents
reliance solely on the active detached worktree for later authorized recovery.
Daemon is healthy/running; this is not socket refusal. Gate remains intact.

## Version-matched source and exact ownership

Installed binary buildinfo is v1.84.0, commit
4822244e763fd4c3d7f48be6433f92df10bb5b33, unmodified build. Public source
was retrieved read-only at that exact commit via gh-axi; source-* files retain it.

1. `internal/scm/github/github.go:199-224` parsePullRequestURL compares returned
   URL owner/repo to the expected slug; :239-284 FindPR applies that validator.
   The live error is expected `Kevin-Mok/openclaw`, returned `Kevin-Mok/job-search-ops`.
2. `internal/pipeline/steps/host.go:46-75` buildHost builds GitHub's explicit
   --repo from sctx.Repo.UpstreamURL. It falls back to PR URL only when that
   upstream slug is empty; the registered old URL is nonempty.
3. `internal/pipeline/steps/ci_fix.go:798-829` attestHeadBeforePush constructs
   that host, calls FindPR, and refuses before publication when discovery fails.
4. Registered configuration owner is gate registration: repos.id77ebc690db79,
   working_path/home/kevin/coding/openclaw, upstream_url
   git@github.com:Kevin-Mok/openclaw.git, fork_urlNULL. Own-row read-only query
   receipt is identity-own-run-metadata-readonly.json; no SQL mutation occurred.
5. `internal/gate/refresh.go:45-76` reads the registered working clone's origin;
   manager.go:1333 calls this before NEW run construction. CLI `init` delegates
   to InitWithFork; gate.go:150-160 updates registration for an existing gate,
   after provisioning/repairing gate infrastructure. These are registration/
   future-executor operations, not a live-executor hot refresh.
6. `internal/daemon/manager.go:1574,1622,1695` constructs the forge context and
   executor, then starts Execute with the captured repo object.
   executor.go:1033-1041 puts that captured repo and immutable forge context
   into StepContext. The slug specifically comes from captured Repo.UpstreamURL;
   immutable ForgeContext separately pins provider/host/auth environment.
7. manager.go:1915-1925 HandleRespondWithOverrides finds the EXISTING executor
   and forwards the response. executor.go:167-215/waitForApprovalOrReconcile
   sends/receives the response channel without reloading repo registration.

## Consequence and smallest later recovery boundary

Changing the local origin alone is NOT consumed by this already-running
executor. Re-init may update registered URLs but does not replace its captured
repo/context; it also touches shared gate infrastructure. No current public
command exposes an active-run repository/forge-context refresh. Repeating the
known-fixed product-code repair would hit the same attestation error.

No supported live-run remedy exists under current authority. Configuration is
owned by the project/Firstmate repository registration and shared no-mistakes
lifecycle, not the application code or this crewmate. The smallest conceptual
later recovery requires explicit owner authority to canonicalize the SAME
repository registration and construct/recover a fresh executor under that
identity, with the preserved4224836 repair retained through supported custody
before any lifecycle transition. That would require relaxing the current
no-abort/no-new-run/no-restart boundary or a supported tool-level live migration.
No specific cancellation/recovery sequence is claimed validated here; do not
abort or hand-edit records to force one. Current `init` alone is not a live fix.

All evidence/approvals/source/index and both local commits remain preserved.
No source/hash-approval refresh, hook/scanner change, merge or PR2 started.
The missing-compiled-CLI CI defect is fixed locally; hosted green/repair
attestation/publication/final privacy verification remain outstanding.
