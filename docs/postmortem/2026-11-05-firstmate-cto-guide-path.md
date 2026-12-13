# Firstmate CTO guide path assumed before discovery

A read-only follow-up tried to open a private CTO guide before its actual name
was established. Discover the artifact or obtain its reported path before reading
it; no session recovery or product change is required.

## Symptom and impact

On November 5, 2026, `cat` of the private control directory's `README.md` exited
1 with “No such file or directory.” The master had said it was writing a guide,
but had not reported that filename. No files or live workers changed.

## Evidence, status, and next steps

The failure identifies an unverified path assumption, not a failed guide write.
Read-only inventory found only `fleet-status.md` at the control directory's top
level; the guide had not been published there. Continue through the existing
native thread and wait for an actual artifact path before reading it.

## Learning and verification

Lookup `guessed artifact path file not found` matched
`local-discover-paths-before-reads` (verified workaround). Its advice to inventory
paths and wait for delegated artifact completion directly applies. The inventory
resolved the uncertainty without a retry or product change. No new rule is needed;
record this report as a no-new-learning review in the canonical ledger.
