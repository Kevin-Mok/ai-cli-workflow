# Isolated owner-path rehearsal

The first credential-free rehearsal stopped during Playwright import, before reading the fixture. The network and mount namespace ran successfully. Node reported `uv_os_homedir returned ENOENT` because the empty process environment and filesystem had neither a home variable nor a local account entry.

The first run is preserved at `owner-rehearsals/offline-kfyk7072/receipt.json` with its full local log and input digest. The observed failure was in the test environment. The product's checkout and the owner’s real home were untouched.

Use a single synthetic account record and disposable profile inside the namespace. Keep the real home, host credential stores, agent sockets and network outside. Verify the whole owner path again.

The synthetic account restored the browser library without mounting a user home. A separate text-reader failure followed: one optional quotes array was absent in held fixture rows. The ready role and other postings all disappeared because the formatter called slice unconditionally. The separate screen-only rehearsal then passed from the unchanged saved fixture, including native PDF viewer and held actions in a credential-free Linux network namespace. Fix and integrated proof are tracked in the private milestone log.

Resolved at 22:09 EST. The optional quote reader now treats missing/non-array values as no excerpts and preserves valid string excerpts without changing the hold or readiness state. Exact independent fix dab266cc616f8270b37ea72958969e54ff980412 passed 15 tests. The combined immutable tree 6c7d06043afff390fee8b5a2d1571175273194b6 passed all 18 and the full clean-room rehearsal. The saved fixture was unchanged. [Verified receipt](../../owner-rehearsals/offline-3mlim1jx/receipt.json)
