# Brightwick preview rule admission

An assertion rejected the proposed JSON before writing. The admission test remained red and the ledger stayed intact. The last array in the file holds retired entries. An end-of-file insertion would have put the new rule in that array.

The lookup for “skill admissions JSON ledger entries assertion” returned local-ai-instruction-routing-drift, which covers plan routing. The 2026-12-18 admission incident already covers validating the JSON and file size before a write. Update the named entries array and check that all older entries and retired records survive.

Resolved by inserting into entries and comparing the entire parsed result against the original with one appended record. The previous entries and retired records matched. All seven admission tests passed, including both size checks. No general repair script needed.
