# Firstmate local CI before push

This installation runs quick Firstmate checks before regular and no-mistakes outbound pushes.
It checks the exact candidate against the previous remote commit, or the local merge base with `main` for a new branch.
When a branch update directly merges fetched `origin/main` into its previous remote head, it checks the final tree against that exact main commit. This includes the conflict resolution.
The installed hook runs the exact-tree privacy check before starting the Linux checks.
The routine gate validates changed Bash, Python, and JavaScript syntax and runs focused smoke tests for changed Discord, watcher, attribution, and CI image code in a fresh offline Linux container.
One five-minute deadline covers the complete local pre-push hook. If it expires, Git stops the push.
GitHub Actions is disabled for the private Firstmate repository.
The native macOS job and GitHub-hosted PR attestation are outside the Linux gate.

## Keep private main current with public upstream

For this checkout's direct pushes to private `origin/main`, the installed hook reads the advertised public `github/main` and requires that exact commit in the candidate's history.
It rejects stale candidates and unavailable upstream checks before validation. Feature-branch and internal evidence pushes keep their existing path.
If upstream moved, run `git fetch github` and integrate `github/main` in a branch based on private `main`. Resolve conflicts there and use the same local preflight on the combined tree before publishing.
For a merge performed through GitHub, run the upstream check before landing because local hooks run only on local pushes.

## Run the checks early

To install the Linux prerequisites, run `bin/fm-build-local-ci-image.sh` from the Firstmate integration checkout.
The builder installs the compiler and verifies the pinned jq on the restricted fixture PATH inside `firstmate-local-ci:node24-v8`.
The quick runner uses the installed image without downloading an image or packages. The comprehensive diagnostics can install candidate-specific tools.
The image uses dedicated non-root UID 61000 for the fixture's process-limit checks.
Affected preflight mounts the exact checkout and helper read-only and copies them into writable storage inside the container.

From a Firstmate checkout, run the same quick Linux checks before starting publication.
Substitute the checkout, full candidate SHA, and full base SHA.

```bash
/home/kevin/coding/firstmate/data/local-ci-preflight/run.sh --repo /path/to/checkout --commit FULL_COMMIT_SHA --quick-from FULL_BASE_SHA
```

Use `--changed-from FULL_BASE_SHA` for comprehensive affected lint and behavior tests.
Omit the comparison mode for the full local Linux matrix, or use `--job invariants` for a single diagnostic job.
Those diagnostics can take hours. Quick checks do not wait for their artifact-port lock.
The push gate uses the separate quick-check receipt. Syntax coverage does not include TypeScript type checking, workflow lint, or the full portable behavior suite.
The runner prints its log directory and updates progress while it runs.
It saves the raw workflow log and timing artifacts under `runs/`.

The local runner keeps successful receipts for the same candidate, base, image, and validator.
The optional matrix derives its expected job count from the candidate workflow and supplies a synthetic owner PR event to `act`.
The current upstream workflow has 31 Linux job instances and one native macOS job. The local matrix records macOS as unavailable.
The adapter fills in the matrix `strategy.job-total` value that act 0.2.99 omits.
The local image runs Linux with Node 24, a UTF-8 locale, jq 1.7.1, and tmux 3.4.
These pins keep the Devin JSON fixture, Herdr input marker, and Pi terminal color checks comparable to the hosted Linux environment.
Local proof covers this Linux image and local artifact storage.

Start new Firstmate no-mistakes runs with `--skip ci` after providing the task intent and other normal options.
That option omits hosted monitoring. The pre-push hook still requires the quick local checks.

## Restore the hook links

Run `bash /home/kevin/coding/firstmate/data/local-ci-preflight/install-hooks.sh` to restore either missing link.
The installer preserves unrelated existing hooks.
The local no-mistakes trigger and the evidence-only branch are exempt. Outbound code pushes use the same exact-commit checks.
The local `privacy-gate` link points to linux-config's `scripts/executable_privacy-gate`. Restore it from that checkout if you relocate the scanner.
