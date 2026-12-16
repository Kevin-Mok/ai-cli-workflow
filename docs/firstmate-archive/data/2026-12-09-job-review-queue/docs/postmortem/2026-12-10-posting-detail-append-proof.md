# Posting-detail release paused on a Markdown append

The file-qualified staged delta differed from its source even though the same six Markdown lines were present. Git placed a blank separator after the new section instead of before it when reconciling independent documentation. The guard stopped before commit, push or PR. Existing files and staged evidence remained available.

The isolated recovery verified every staged file against the original attempted result. For the uniquely titled section appended by the source commit, it preserved all landed documentation bytes and appended the exact original suffix. The unchanged strict comparison then passed. A targeted test reproduced the original problem and now passes. Both constituent commits and their final tree passed all 20 offline checks with no skips. See ../../release-posting-detail.json for exact source, base, head and fingerprints.

The existing postmortem guidance on changed surrounding context applies. No shared rule or private upstream data was added. The installed learning-search helper accepted the normal search form; the documented compact option was unavailable.
