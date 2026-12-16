## Hold conflicting posting records

When two stored leads share an employer posting ID, the queue now shows one held entry. It identifies the records to reconcile and preserves the previously verified packet.

## Acceptance and proof

- Base `e26f68d423f42df940e55e6edf97d0aa244cd66b`, head `6e3366a00cb3137b80885f8b780cf06599b23295`. The four files have exactly the same changed lines as the previously tested standalone feature.
- With the documented offline OpenClaw fixture and portfolio renderer configured, run `node --test` using Node 22.15. All 19 tests passed on the exact head with zero skips.
- Before the fix, the CLI returned two rows for the same product posting. Afterward the fixture returns one hold with both internal IDs and a null PDF. The original file hash is preserved.
- The staged and immutable tree privacy checks passed. No live capture was involved.

Depends on the source-hold change in #8, now merged. Charlie owns independent review and merge.
