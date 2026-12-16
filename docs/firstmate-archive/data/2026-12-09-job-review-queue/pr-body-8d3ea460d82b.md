## Feature

fix(queue): bind capture receipts to ledger evidence

## Acceptance and proof

- Exact base `f0137b4c7aa7f71f1754eef39dd7d22ac075b5cc`, exact head `8d3ea460d82b9f93fd753102a18c0d4c391afa8f`. Verified range contains only this feature.
- Run `node --test` using Node 22.15, Poppler and the documented local OpenClaw fixture/portfolio paths. On this exact isolated head: 14 passed, zero failed or skipped. Test inputs are synthetic.
- Exact-tree privacy and diff checks passed.

Charlie owns review and merge. The subsequent dependent change stays queued until this lands.
