# Capture stop consistency

A queue rebuild could publish an observation that disagreed with the stored outcome of a completed capture. The read path used a receipt field to decide whether to verify the retained jobs.

The offline CLI regression first failed because the rebuild succeeded. The reader now derives the stop from the run ledger or the normalized employer response and checks a supplied outcome against it before constructing the queue. A budget setting can change after collection. When the run did not persist the budget decision, the reader cannot corroborate that reason and preserves the last published queue.

The offline collector tests cover unchanged success, conflicting stop states in both directions, persisted operator stops, HTTP and cached not-found results, and an absent targeted posting. The CLI test verifies the previous queue bytes after each disagreement.
