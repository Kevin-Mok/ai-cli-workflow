# Cross-device handoff verification

After the Codex handoff fix committed, a temporary verification clone stopped before rebase with “Invalid cross-device link”. The original index and working files were unchanged. The local Git object store and temporary directory had different device IDs. The lookup “Invalid cross-device link git clone hardlinks” returned the same-filesystem publish finding. Its filesystem diagnosis applies, but no index replacement is needed. No matching stored repair. Use a fresh copy without hardlinks and verify the commit and focused checks before pushing.

A fresh `git clone --no-hardlinks` succeeded. Rebase onto the fetched branch kept the same commit. Seven focused tests and the targeted memory check passed in the copy. The privacy hook passed and the remote matched ff188567. Use copies when the scratch filesystem differs from the object store.
