# Isolated rebase check crossed filesystems

An isolated copy of committed files lets a rebase run while unrelated edits stay in the delivery checkout. The first local clone failed before rebase or push. No working files or branch refs changed.

The cleanup policy rejected a shell command containing forced recursive removal before execution. A managed temporary directory then exposed a separate issue. Git reported “Invalid cross-device link” while creating a loose object. The checkout and temporary directory had different device IDs. A lookup for “git clone cross-device link hardlinks” found local-git-index-same-filesystem-publish. The filesystem constraint applies, while the index publication procedure does not apply to cloning.

Use a managed temporary directory on the same filesystem and avoid hardlink dependencies. Verify the rebased ID matches the delivery checkout before pushing and leave unrelated changes alone.

## Verification

Resolved. A managed temporary clone on the checkout filesystem with shared Git objects completed the rebase against the freshly fetched main. Its tip matched the delivery commit, the focused postmortem check and privacy checks passed, and the remote main ref matched 52c080fe after the push. The original unrelated edits remained in place. Shared objects are suitable only while the source repository remains available.
