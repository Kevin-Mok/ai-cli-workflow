## Feature

feat(queue): prepare verified local reviews from employer snapshots

## Acceptance and proof

- Exact base `da14e593220afbd7756343bb49098bf31795a6e7`, exact head `c79f69b38b20870e9039092b3b126c942f04a7c2`. Verified range contains only this feature.
- Run `node --test` using Node 22.15, Poppler and the documented local OpenClaw fixture/portfolio paths. On this exact isolated head: 12 passed, zero failed or skipped. Test inputs are synthetic.
- Exact-tree privacy and diff checks passed.

Charlie owns review and merge. The subsequent dependent change stays queued until this lands.
