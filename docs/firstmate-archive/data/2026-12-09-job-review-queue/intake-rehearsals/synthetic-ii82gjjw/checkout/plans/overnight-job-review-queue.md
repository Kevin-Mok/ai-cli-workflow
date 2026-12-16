# Overnight job review queue

Prepare privately reviewable employer postings using evidence already approved for the posting. Prove recovery and local PDF verification before live discovery. Keep run-specific observations and candidate data outside Git.

- [x] Expose local PDF verification through the existing CLI. A synthetic regression first failed for the missing entry point. Local checks cover an unreviewed packet, changed employer and truncated PDF. Six offline tests passed with Poppler.
- [x] Prove interrupted packet recovery and safe reuse on changed inputs. Seven offline cases pass, including a leftover PDF, failed replacement, corrupted bytes and unchanged replay. A separate actual historical render produced one Letter page and its repeat reused the same bytes.
- [x] Build a read-only local queue with requirement quotes, separate HTTP observations and held, duplicate or ready statuses. Each ready role has a locally verified one-page PDF. The opt-in collector-to-real-renderer test checks unchanged replay, zero claims, changed descriptions and preservation of prior bytes through the actual CLI.
- [x] Present the saved queue as a morning inbox with counts, sources, per-role reasons and current ages. A reader regression verifies that an expired ready packet becomes an actionable hold without changing its saved snapshot.
- [ ] Tighten provenance and recovery when an acceptance check identifies a misleading outcome.
- [ ] Exercise a later fresh board observation separately from a cache replay, subject to existing source controls.

Use a synthetic fixture and an actual private PDF for separate acceptance checks. Record actual runtime behavior and any unverified live or visual steps. Restore a previous version by selecting its verified packet; preserve private evidence and the current delivery journal.
