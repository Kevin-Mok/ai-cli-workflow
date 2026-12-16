# Final-head proof metadata path assumption

The proof setup attempted to hash dist/cli.js and failed before running the product. Record the observed output path before resuming the fixture verification.

- Symptom: Python FileNotFoundError for dist/cli.js; setup exit1 before any fixture CLI phase, PDF render or attachment.
- Impact: final proof setup interrupted. Build and277-test suite remain passed; no product failure or source edit.
- Evidence: rg --files dist lists dist/src/cli.js; build emits source under dist/src. Empty private final-7192d8d0b3a0-profile-demo directory was created, no inputs written.
- Status: resolved verification-setup error. Used discovered dist/src/cli.js; reused confirmed empty private directory. Metadata capture and all product phases exit0, both exact PDF attachment/replay checks pass.
- Next: complete helper lookup, rerun setup with actual built path, then inspect exact PNGs before fixture attachment.
- Scope: active pipeline prohibits root tracked edits/commits. Incident kept in authorized task-private storage; tracked docs/postmortem and central learning registration require owner follow-up, not an installed-copy write.

- Lookup: query `dist cli.js FileNotFoundError build output path`; matching ext-optional-path-discovery (verified_workaround) applies to discovering actual project entrypoints. Diagnostic inventory confirmed dist/src/cli.js. Other CLI/packaging matches do not establish this issue. No new product defect; existing discovery guidance covers correction.

- Resolution evidence: final-proof-context.json records actual source/build hashes on7192d8d0; final-pushed-head-restart-proof.json proves all5 separate-process replay exits0, stable identity/journal/artifact bytes. No source change needed. No-new-learning reason: existing ext-optional-path-discovery covers actual build inventory. Central reviewed hash/alias linkage and any tracked report adoption remain Firstmate-owned under025.
