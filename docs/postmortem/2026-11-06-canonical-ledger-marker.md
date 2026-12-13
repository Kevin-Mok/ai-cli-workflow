# Canonical ledger selector matched nested finding fields

A guarded C14 metadata update stopped before writing canonical files because a
substring selector also matched nested report fields. Anchor the top-level JSON
field at its line boundary, then verify the scoped update and source coverage.

## Symptom and impact

The update raised AssertionError at the uniqueness guard for the findings-array
marker. Its two-space substring can occur inside more deeply indented report
objects. Reference and ledger edits were buffered until after this guard; the
temporary finding definition was the only file created before failure.

## Resolution and verification

Readback confirmed both earlier source hashes remained registered and the new
finding was absent. The substring matched 329 places; adding a leading newline
matched exactly one top-level field. The corrected guarded update exited 0,
registered all three exact C14 sources and the normalization finding, and left
product/report files and live agents outside its scope. This establishes this
specific buffered update's behavior, not general filesystem transactionality.

## Learning

Lookup `generated edit exact marker nested JSON structural replacement` returned
language-literal, browser-transfer and console-evidence findings. Those causes
do not diagnose this nested-field selector; no unrelated remedy was applied.
The existing scoped-edit/inspect-generated-output requirements cover this case.
Record an explicit no-new-learning review and run targeted source coverage.
