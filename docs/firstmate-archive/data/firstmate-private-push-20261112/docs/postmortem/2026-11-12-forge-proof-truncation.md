# Forge proof output truncation

An offline base64 decode of a gh-axi API projection failed before writing normalized check evidence.
The CLI default truncates long scalar values, so a base64 scalar needs its supported --full flag.
Source API data and pipeline state were not changed; no check outcome was inferred from the incomplete artifact.
Lookup before remedy: postmortem-memory search "gh-axi truncated base64 Invalid base64"; generic matches recorded privately, no exact remedy assumed.
Next step: use the already documented --full flag, decode complete projections, verify exact head and array coverage before any CI readiness claim.
Canonical ledger/guidance updates remain outside worker write scope; firstmate owns any required reviewed hash/no-new-learning update.
Status: proof extraction correction pending; pipeline still active.

## Resolution

The supported gh-axi --full flag preserved complete base64 projections; offline JSON decoding passed.
The complete check envelope bound every returned check to the pushed head, with array length equal to total_count.
Full API snapshots retain exact job/run names, event types and outcomes without relying on truncated PR views.
Status: proof-extraction issue resolved; no product or pipeline state was modified.
