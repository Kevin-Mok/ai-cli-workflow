# CLI demo test setup

The initial synthetic demo used .phase-live/demo inside the checkout. The product correctly refused private workflow output outside gitignored data/ storage. No source failure was observed. Evidence: prepare.log and .phase-live/demo/cli-receipts.jsonl. Retry will use a fresh data/phase-live-demo directory and keep the same pinned assets. External postmortem-memory ledger changes are outside this test phase workspace boundary and are not made.

Resolved: fresh data/phase-live-demo prepare, visual review, verify and restart state all succeeded. A legacy CLI regression likewise passed after TMPDIR moved under ignored data/. Lookup attempt used the installed helper with --compact, which this helper does not support; no further memory tooling was needed for the explicit path guard. No product changes were required.
