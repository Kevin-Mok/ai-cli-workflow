## Review behavior

Open a private offline posting review screen with the approved evidence for each requirement.

## Acceptance

Depends on merged #14. Exact main `c0616a899449ff740ae5e38307acf6a72fd8d91a` and head `7a11252fc01f003e835f37b180b09453a89a86b9`.

Run `node --test` under Node 22.15 with the documented offline renderer and OpenClaw fixtures. 21/21 passed on the immutable head, zero skipped. Each constituent commit reproduces its regression and preserves its original file-qualified changes. Staged and exact-tree privacy passed.

Charlie owns independent review and merge.
