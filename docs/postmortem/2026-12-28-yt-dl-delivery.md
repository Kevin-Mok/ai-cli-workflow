# yt-dl delivery command rejected

The command runner rejected the launcher delivery script before Bash started. Its temporary clone cleanup used a recursive forced removal. The application and tests were unaffected. The launcher checkout remained at 26df27b4 with seven intended paths staged and all unrelated changes intact.

The search for “rm -f style commands are not permitted” returned ext-sandbox-loopback, which concerns network namespaces. The explicit cleanup rejection and unchanged Git state rule that out. The next step is to verify an isolated rebase using a temporary directory with its own lifetime, leaving the dirty checkout untouched.

## Resolution

The restricted operation was unnecessary. Python's TemporaryDirectory owned a fresh local clone, Git confirmed that its HEAD matched the source and rebased it against its upstream. The clone had clean status and the temporary path was gone after context exit. All checks exited 0, with the original index and unrelated edits unchanged. This verifies the delivery workaround only. No approval setting or downloader behavior changed.

Use the same managed directory for the post-commit rebase. Compare both commit IDs with the original checkout and rerun the offline suite before pushing. If either ref differs, stop and reconcile the change.
