# Verifying a scoped commit across filesystems

The incident record commit `0c79bc62` passed the privacy gate. A disposable local clone used to verify the rebase without touching concurrent changes stopped before push. Git could not hard-link its objects into the temporary directory.

Lookup for `git clone invalid cross-device link` encountered existing reference and reciprocal-link issues. The previous index reconciliation guidance applies to identifying device boundaries. No index replacement is involved here. The Git objects and system temporary directory reported different device IDs. Keep the original commit and verify in a disposable checkout with hard links disabled.

The same clone with `--no-hardlinks` completed across the device boundary. Fetch, rebase and the diff check passed with the same commit ID. The push passed privacy checks and preserved the other local edits. This verifies a delivery workaround for this checkout, without changing Git configuration.
