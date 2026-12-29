# Brightwick release ledger clone

A verification clone for the release ledger stopped before push because Git could not hard-link objects across filesystems. The game was already live. The Invalid cross-device link lookup returned local-git-index-same-filesystem-publish, which covers filesystem boundaries for index moves. Here the failing operation was a local clone. Use independent object copies and compare commit IDs before pushing.

A local clone using --no-hardlinks passed. The rebased commit matched the delivery checkout, the targeted ledger check passed and the remote main ref matched the pushed commit.
