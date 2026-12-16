# Firstmate local CI before push

Run affected local checks against the exact candidate and base before outbound pushes from this installation.
Use the canonical lint and changed-test selection in a disposable Linux container while GitHub Actions stays disabled.

## Scope and decisions

- Keep this configuration private and specific to Firstmate on this machine.
- Keep Docker-isolated `act` and the candidate's `.github/workflows/ci.yml` available as an optional diagnostic.
- Check the Git object named by the push input in a clean scratch checkout. Exclude local edits, operational data, host credentials, Docker socket access from jobs, and other workflows.
- Require the canonical changed lint, coverage guard, and affected behavior scripts. Native macOS requires a Mac.
- Keep no-mistakes intent-targeted Test. Require the affected checks on ordinary and no-mistakes publication, and keep its internal run-trigger push fast.
- For a branch synchronization that directly merges fetched origin/main into the previous remote branch head, check the final tree against that exact main commit. Ordinary pushes retain their previous remote comparison base.
- Run the configured privacy scan on the exact tree before spending time in Linux CI.
- Reuse only an exact successful receipt for the same commit, comparison base, and runner identity. Keep failures visible without issuing a pass receipt.

## Work and evidence

- [x] Map 18 hosted jobs and the separate signed PR attestation. Native macOS is the one job unavailable on Linux.
- [x] Provision checksum-pinned `act` 0.2.99 and an isolated Node 24 Linux image. The existing repo-invariants job passed from exact `ed460840`.
- [x] Exercise the affected checks for both final candidates and verify their verdicts and receipts.
- [x] Prove outbound hooks in isolated Git repos, including rejected push, exact SHA selection, pipeline path, and cached success.
- [x] Install the verified hooks in the local Firstmate and pipeline Git paths, then verify both resolve to the same validator.

The installed hook rejected a real push to a disposable local remote after the Linux run exposed a missing GNU time prerequisite.
The destination still had no branch ref.
The local image now includes GNU time, and Docker init reaps orphaned test children.
The affected trial exposed three more environment mismatches. The rebuilt image
uses a UTF-8 locale and checksum-pinned jq 1.7.1 and tmux 3.4. Small probes
verified the fixed expression, invisible marker, and ANSI capture.
The real invariant job and adapter, receipt, installer, and hook regressions passed.
The optional full matrix was not completed and is no longer a push requirement.

The pre-push regression rejects a failed privacy scan before calling the Linux
runner. It verifies exact candidate trees, the two-parent branch update against
main, ordinary updates against their previous remote head, and the preserved
destination ref after a failed gate. Both installed hook links resolve to the
updated validator.

PR #3 head `414d5c8e` passed all 62 affected checks. PR #2 head `e31dba19`
passed all 46 checks against the merged CI repair. Both results had zero
failures and zero gate skips. The exact-receipt hook accepted both pushes.
GitHub and the local checkout agree on final main `5a879390`.

## Risks and rollback

Failed prerequisites or Linux checks must stop the outbound push and point to local logs. GitHub Actions is disabled on the private repository, so no hosted checks are part of delivery. Restore the prior local hook configuration to roll back.

## Five-minute personal push checks

The push hook will use an offline quick check of the exact candidate and base, with changed-file syntax validation and focused smoke tests for the private workflow. Keep the existing affected checks and matrix as manually invoked diagnostics. A single 295-second deadline with a four-second termination grace covers the hook, including privacy and upstream checks. A manual quick run uses the same deadline. A diagnostic holding the artifact-port lock must not delay a quick run.

- [x] Reproduce that the hook still requests the full affected checks and the quick runner is missing.
- [x] Route the hook and manual entry point through the bounded quick check. Keep exact receipts and existing privacy and upstream checks.
- [x] Verify the exact pending candidate, timeout behavior, a broken syntax case, and both hook installation paths.

Verified on `ff25ec48` against `5a879390`. The cold offline stage passed 480 changed-file syntax checks and the watcher-checkpoint, attribution, and CI image smoke tests in 37.52 seconds. The installed privacy and quick hook passed a disposable Git push in 42.74 seconds. A deliberately slow privacy stub exercised GNU timeout and left the destination ref absent. A negative changed-file syntax fixture, guard and receipt routing, and parallel execution while the diagnostic lock was held passed. The checkout and no-mistakes bare repo both resolve to the updated hook. GitHub Actions and GitHub refs were not touched. The prior scripts are available under `rollback-five-minute.A8AI5LJd/` in this private installation.

The old affected diagnostic failed a simulated Herdr app terminal when the runner's global executable pin overrode the test's PATH fixture. The revised optional runner makes the pinned install available only through PATH at the shared entry point. Its provisioning regression passes and exact direct fixture behavior was reproduced. A comprehensive rerun of that diagnostic was not started.

The old full affected run ended at 20:49:07 Toronto time, 3 hours 56 minutes 46 seconds after startup. Its 355 scripts produced 295 passes, 59 gated skips, and one Herdr fixture failure. The separate v8 rerun of the complete backend test passed after the inherited pin was removed. The successful quick receipt was reused in 0.10 seconds. Public main still advertises `c136fa75`, so the integration branch remains behind the upstream freshness check. Private main was not changed.
