# Beat release clone crossed filesystems

The isolated Bloodstack rebase stopped before push when git clone --local tried to hardlink objects to /tmp. The commit and unrelated edits were intact. Lookup for "invalid cross-device link clone" found local-git-index-same-filesystem-publish. The filesystem boundary applies but no index needs repair. Copy objects instead.

Resolved with git clone --no-hardlinks. The clean rebase matched the source SHA, eight checks passed and the upstream reported bf74a0f.
