## Feature

feat(queue): show actionable morning inbox with capture ages

## Acceptance and proof

- Exact base `12dca7d2e82c74a5056139a618ad5f03644697e1`, exact head `bb3c3df2cb6157c7d2d1eeec83638ecb0b0a98e8`. Verified range contains only this feature.
- Run `node --test` using Node 22.15, Poppler and the documented local OpenClaw fixture/portfolio paths. On this exact isolated head: 14 passed, zero failed or skipped. Test inputs are synthetic.
- Exact-tree privacy and diff checks passed.

Charlie owns review and merge. The subsequent dependent change stays queued until this lands.
