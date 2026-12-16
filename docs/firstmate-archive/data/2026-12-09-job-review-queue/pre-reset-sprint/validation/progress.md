# Source identity checkpoint

16:40 UTC — Work started in the validation lane. Compare retired Affirm posting 8181185003 with an exact posting drawn from Affirm's public board. Save response evidence, an offline identity check, and its actual output here. Stop before 16:49 UTC.

16:42 UTC — Captured original response bodies and transport evidence. Retired ID returned 302 to the generic board and 404 from its API. Live Canadian ID 8222698003 and its US sibling 8222697003 share a requisition code. Affirm's careers JavaScript names the Greenhouse board token. Next, implement and test deterministic offline replay with identity and integrity checks.

16:44 UTC — Verified all 18 body and receipt hashes, all 12 offline tests and the three public-posting replays. CLI outputs and exit codes are in proof/replay-output.txt. Initial sandbox DNS failure was resolved with permitted read-only GETs. Fixed a test-helper argument collision before the passing run. Result and evidence saved in this lane.
