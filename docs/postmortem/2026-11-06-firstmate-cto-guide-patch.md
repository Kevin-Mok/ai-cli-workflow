# CTO guide patch rejected a malformed hunk

The first operator-guide patch failed validation before its edits were applied.
Use a corrected patch with complete diff-line prefixes, then read back the guide.

## Symptom, impact, and evidence

On November 6, 2026 UTC, apply_patch rejected the documentation update with
`invalid hunk at line 143, Expected update hunk to start with a @@ context marker`.
One removed prose line lacked its leading minus sign. This is malformed patch
syntax, not a missing source line or a filesystem permission error. The rejected
call targeted only the CTO guide; no live session operation was attempted.

## Resolution and verification

Readback confirmed the guide still contained its original opening after the
rejection. Two smaller valid Update patches applied successfully, followed by
the practical examples and smoke-check changes. Fresh source readback shows the
new screen legend and verified Ctrl+Space shortcuts. No live worker was steered.

## Learning

Lookup `apply_patch invalid hunk patch operation contract` matched
`ext-patch-operation-contract` and `ext-patch-delimiter-validation`; their patch
framing guidance applies. A new reusable rule is unnecessary. Register this
report's final hash with an explicit no-new-learning decision; keep verification
limited to the documentation edit rather than general tool atomicity.
