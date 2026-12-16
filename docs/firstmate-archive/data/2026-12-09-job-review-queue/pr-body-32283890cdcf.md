## Review behavior

Read the employer capture and eligibility decision recorded for this version of the posting.

## Acceptance

Depends on merged #15. Exact main `b0bc9e2725b9bca7de18b1405f603670b7955f38` and head `32283890cdcfe7b424cb4e4a517e33d33cc34b39`.

Run `node --test` under Node 22.15 with the documented offline renderer and OpenClaw fixtures. 21/21 passed on the immutable head, zero skipped. Each constituent commit reproduces its regression and preserves its original file-qualified changes. Staged and exact-tree privacy passed.

Charlie owns independent review and merge.
