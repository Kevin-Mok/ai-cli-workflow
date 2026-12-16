## Owner-visible change

Opening a saved inbox keeps each posting and its next action visible when an older held row lacks a usable excerpt list. Valid excerpts still display.

## Acceptance evidence

The only commit above the current main base `f0137b4c7aa7f71f1754eef39dd7d22ac075b5cc` is `dab266cc616f8270b37ea72958969e54ff980412`. Its prerequisite is the landed morning inbox from PR #4.

- With Node 22.15 and the documented local fixture dependencies, `node --test` passed all 15 tests with zero skips. A fresh independent archive run produced the same result.
- `node --test test/legacy-inbox.test.mjs` exercises the regular text CLI with missing, malformed and mixed excerpt values. Every held row keeps its existing next action.
- The exact candidate tree passed the privacy gate and combined cleanly with current main. A separate offline rehearsal on the combined review-screen and fix tree exercised a ready sample, its one-page PDF, and three held samples.

This fix can land independently of the search-provenance releases. Charlie owns review and merge.
