## Review behavior

Reopening the saved inbox verifies the current PDF. A damaged fixture becomes a hold with a rebuild action and the prior queue stays intact.

## Acceptance

- Exact base `2d67273b65460bfd0384367eb27b09f4ed672a21` and head `785ec9cfd0a7626afec0d0f56bb00243f7cf21cc`. Depends on merged #9.
- With Node 22.15 and the documented offline OpenClaw fixture and local portfolio renderer paths, run `node --test`. All 19 tests passed on the exact head with zero skips or failures.
- The changed lines match the original feature byte-for-byte for each file. Exact-tree privacy and diff checks passed. All test inputs are offline fixtures.

Charlie owns independent review and merge.
