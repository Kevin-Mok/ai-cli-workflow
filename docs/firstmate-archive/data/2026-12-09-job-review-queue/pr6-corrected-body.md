## Feature

fix(queue): bind capture receipts to ledger evidence

## Acceptance and proof

- Exact base `f0137b4c7aa7f71f1754eef39dd7d22ac075b5cc`, exact head `8d3ea460d82b9f93fd753102a18c0d4c391afa8f`. Verified range contains only this feature.
- Run `node --test` using Node 22.15, Poppler and the documented local OpenClaw fixture/portfolio paths. On this exact isolated head: 14 passed, zero failed or skipped. Test inputs are synthetic.
- Exact-tree privacy and diff checks passed.

Charlie owns review and merge. The subsequent dependent change stays queued until this lands.

## Corrected stop-state proof

The reader now verifies the receipt against the stored run before updating the published queue. A missing historical budget decision leaves the previous queue available. Captured and cached not-found responses and persisted provider stops have offline positive controls.

Verified main `63e745aa0da29b927f44ae85941b1099977fd0dd`, head `cb68a09d6eb4182be4ce5c97f4c803bd2a160558`, combined tree `ea8b59c2174bfd7e6633128c744eb790aef11361`. With the documented local Node 22 renderer dependencies, `node --test` passed 19/19 on that combined tree. Charlie's independent CLI regression also passed. The head alone passed 15/15. Inputs are synthetic. No source or deployment changes.
