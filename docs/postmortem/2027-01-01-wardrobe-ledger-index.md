# Concurrent staging during the wardrobe incident update

Only the nine added ledger lines were staged and reviewed before committing. A second staging operation added seven skill-admission files while the commit ran. The resulting local commit 7663d7d7 includes those files. Its parent ccf3d60e was still the remote tip at the first inspection. The delivery clone also failed because Git attempted to hard-link across devices. No push ran here.

Keep the original checkout and all file contents intact. Recheck local and remote ancestry before any correction. Avoid hard links across devices. Isolate staging for each writer and verify the committed tree against the exact reviewed tree before publishing. The ledger helper reported pre-existing missing reference and reciprocal links during the incident lookup.

A later origin check showed the mixed commit already published. Its seven unrelated paths match the working copies exactly. No published history was rewritten and no skill files were edited during recovery. Use an isolated index for scoped writes. A clean clone with shared Git objects avoids cross-device hard links when validating a rebase with a dirty primary checkout.
