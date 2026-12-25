# bmoi preflight checks

These results cover the existing installation and the public program at `0b9ba17`.

| Claim | Verdict | Evidence |
| --- | --- | --- |
| A fresh clone builds and passes tests | Verified | Installed in a temporary folder with `BMOI_DEST`. Blood ran 98 tests and pytest ran 31. Both exited 0. |
| The former build script is recoverable | Verified | `git show bb477d36^:scripts/executable_build-bchez` reads its tracked contents. Any local-only edits remain unknown. |
| Managed file templates match live files | Verified | All eight entries from the files and symlinks catalog matched both render methods and live bytes. Scoped `refresh-config --dry-run --plain` checked eight files and exited 0. |
| The sample differences are active sync conflicts | Rejected | All three belong to the 417 exclusions. Scoped dry runs returned 1 for unmanaged targets. |
| A plain catalog and watcher can safely replace this installation | Open | Catalog equivalence, protection of private targets and watcher checks remain outstanding. |
