# Bullet verification clone on 2026-12-28

Commit 84598eeb succeeded. The clean verification clone stopped before rebase and push with “Invalid cross-device link” when Git tried to hard-link an object. The shared checkout and public game were unaffected.

The query “git clone failed to create link Invalid cross-device link” found local-git-index-same-filesystem-publish. Its filesystem diagnosis applies. Its index replacement procedure is unnecessary here. The checkout and temporary directory live on different mounts. Retry the disposable verification clone with --no-hardlinks, rebase, and compare the commit and reviewed reports before pushing.

Resolved. With --no-hardlinks, the clean clone completed, rebase preserved 84598eeb, and both Bullet report checks passed. The protected push succeeded and the remote branch matched the original commit. Future isolated checks across mounts can use the same Git option.
