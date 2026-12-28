# Local clone across filesystems

A clean delivery clone for the terminal paste fix stopped before rebase.
Git with --local tried to hard-link an object to /tmp on another filesystem.
The source commit and unrelated edits remain intact. Verify a clone with
--no-hardlinks and compare its rebased tip with the original before pushing.

The memory search for git clone invalid cross-device link found an index
rename case. Its filesystem limitation applies, but the index was untouched.
Cloning with --no-hardlinks succeeded. Rebase left the tip unchanged,
the focused mouse test passed and the remote matched b007b8f1.
