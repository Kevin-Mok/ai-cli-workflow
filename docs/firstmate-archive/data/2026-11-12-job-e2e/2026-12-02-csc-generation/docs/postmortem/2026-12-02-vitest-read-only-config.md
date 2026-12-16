# Vitest cache write refused in the read-only checkout

The first focused job-search test run stopped before collecting tests. Vite tried to bundle its config to `node_modules/.vite-temp` in a read-only project checkout and exited 1 with EROFS.

The postmortem-memory lookup for `EROFS read-only Vite .vite-temp Vitest` found `local-worktree-writable-vite-cache`, a verified workaround for isolated writable dependency caches. The current checkout itself is external and read-only, so use a private writable snapshot of code, tests and installed dependencies under /tmp. The first lookup command supplied an unsupported limit flag. The same lookup without that flag succeeded.

The sandbox also denied the unauthenticated Lever DNS lookup. A scoped public GET outside the shell sandbox returned an exact posting match. The employer record is saved in this run's source.json.

The first snapshot launcher was refused by the Firstmate pre-tool hook because it contained a top-level directory change. The snapshot run below scopes the directory change to a subshell. The first résumé preparation also stopped before producing a PDF while cross-checking the selected evidence against the approval record. Inspect the approval schema and keep the cross-check.

## Resolution and verification

A writable temporary copy let Vitest collect the suite. The shell sandbox then blocked Chromium and Node subprocess IPC. The renderer and test suite succeeded under scoped host execution with fixture-only Discord activity. The original focused run collected 81 tests and encountered 6 environment failures. The fresh host run passed 81/81. The stand-alone offline sender test hit the same subprocess limit inside the shell sandbox, including a direct EPERM from spawnSync pdfinfo, and passed 5/5 with scoped host execution.

The initial approval lookup used claim text where the stored approval has claimSha256. The corrected validation checks every exact approved claim hash and the original portfolio source hash. The one-page résumé and externally downloaded bytes were verified. The successful delivery and readback are in the adjacent Discord receipts. No change to the project or sandbox was necessary. The existing reviewed Vite cache finding covers the isolated snapshot workaround.
