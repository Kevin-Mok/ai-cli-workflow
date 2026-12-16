# Overnight job review queue

Prepare privately reviewable employer postings using evidence already approved for the posting. Prove recovery and local PDF verification before live discovery. Keep run-specific observations and candidate data outside Git.

- [x] Read mixed legacy queues when optional excerpts are missing or malformed. The plain CLI regression reproduced a missing-array error before the fix and now verifies every held row, its original action and the one valid excerpt.
- [x] Expose local PDF verification through the existing CLI. A synthetic regression first failed for the missing entry point. Local checks cover an unreviewed packet, changed employer and truncated PDF. Six offline tests passed with Poppler.
- [x] Prove interrupted packet recovery and safe reuse on changed inputs. Seven offline cases pass, including a leftover PDF, failed replacement, corrupted bytes and unchanged replay. A separate actual historical render produced one Letter page and its repeat reused the same bytes.
- [x] Build a read-only local queue with requirement quotes, separate HTTP observations and held, duplicate or ready statuses. Each ready role has a locally verified one-page PDF. The opt-in collector-to-real-renderer test checks unchanged replay, zero claims, changed descriptions and preservation of prior bytes through the actual CLI.
- [x] Present the saved queue as a morning inbox with counts, sources, per-role reasons and current ages. A reader regression verifies that an expired ready packet becomes an actionable hold without changing its saved snapshot.
- [x] Bind successful Lever board receipt membership to the stored board response, filter and ingestion time. The CLI rejects omitted IDs and future receipt times, preserves the previous queue, and distinguishes cache-only replay.
- [ ] Surface independent source holds and ambiguous employer identity before preparation.
- [x] Reconcile reported stops with the run ledger and normalized responses before publishing. Offline cases cover successful captures, request and cached not-found responses, a missing targeted posting, a persisted provider stop, an uncorroborated historical budget decision and preservation of the previous queue.
- [ ] Exercise a later fresh board observation separately from a cache replay, subject to existing source controls.

Use a synthetic fixture and an actual private PDF for separate acceptance checks. Record actual runtime behavior and any unverified live or visual steps. Restore a previous version by selecting its verified packet; preserve private evidence and the current delivery journal.
