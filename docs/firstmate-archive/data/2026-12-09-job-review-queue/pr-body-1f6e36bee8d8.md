## Review behavior

A truncated saved input is preserved and rebuilt atomically. The unchanged verified PDF is reusable after the interruption.

## Acceptance

- Exact base `63b89e9af46be2c2e7bb7404721ed6eff47c826e` and head `1f6e36bee8d8df011e7ecd2d423262ca9a819ee0`. Depends on merged #10.
- With Node 22.15 and the documented offline OpenClaw fixture and local portfolio renderer paths, run `node --test`. All 19 tests passed on the exact head with zero skips or failures.
- The changed lines match the original feature byte-for-byte for each file. Exact-tree privacy and diff checks passed. All test inputs are offline fixtures.

Charlie owns independent review and merge.
