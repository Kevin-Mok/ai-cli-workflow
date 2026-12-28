# Sidebar ledger delivery

The temporary local clone stopped before push because Git could not hard-link
objects across devices. The source checkout retained its unrelated edits.
Lookup for “Invalid cross-device link git clone” found local-git-index-same-filesystem-publish.
The filesystem boundary applies to clone objects here. Use a shared local
object store for the short-lived verification checkout and check commit identity.

The shared clone succeeded. Rebase preserved the commit, the ledger check
passed, and the remote main ref matched e41d921f. Keep the original object
store available until verification ends.
