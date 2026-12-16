# Offline forwarded-alert intake

Use the visible title and company from each alert card. A cleaned board link supplies a provider-specific posting ID. A canonical employer URL comes from a separately supplied local employer snapshot with matching company, title, location and, when supplied, requisition. A redirect alone supplies neither a verified destination nor an employer posting ID. Leave the canonical URL empty and hold for a direct employer detail capture.

| Synthetic alert | Provider dedup key | Employer URL or hold | Employer dedup key |
|---|---|---|---|
| Junior Software Developer · Example Orbit | linkedin:10101 | `https://boards.greenhouse.io/exampleorbit/jobs/90001` | greenhouse:exampleorbit:90001 |
| Entry-Level Backend Developer · Example Loom | indeed:aaaaaaaa00000001 | `https://boards.greenhouse.io/exampleloom/jobs/90002` | greenhouse:exampleloom:90002 |
| Junior Software Analyst · Example Orbit | linkedin:10104 | Hold. Matching snapshot supplies only a redirect. | None |
| Junior Web Developer · Example Loom | indeed:bbbbbbbb00000002 | Hold. No matching employer snapshot. | None |

**Existing evidence.** The [previous synthetic rehearsal](../../../intake-rehearsals/synthetic-plnbvsjk/receipt.json) recorded six provider IDs, two manual reviews, two exclusions, two holds and zero additions on replay. These examples use a fixture clock of 2025-06-01 12:00 UTC. They give no current vacancy evidence.

**Coverage gap.** The verified parser skips a tracker-only alert card entirely when there is no recognized board link. For an explicitly labeled job card, preserve its visible title and company as an unresolved observation with a reason and no provider or employer key. Use a digest fingerprint plus card position for exact-input replay only. Keep separate captures distinct until a stable posting ID is available. Never merge by title and company alone.

**Source.** Verified checkout at `465a4ff8908e80d3a764c35acf612f83e367870d`, functions `parse_digest` and `resolve` in `src/forwarded_alerts.py` and `src/forwarded_review.py`, and `test/fixtures/forwarded/`. The [intake architecture](../../../../2026-11-12-job-e2e/job-search-discord-mvp/.worktrees/2026-12-10-morning-verified-main/docs/forwarded-intake.md) defines these rules.

## Fresh fixture results

The [lane proof](proof.py) ran the verified CLI against the four checked-in synthetic alert bodies at the fixture clock. Eight occurrences produced six provider IDs. Two roles qualified for manual review, two were excluded and two were held. Replaying all four bodies added zero IDs and reproduced the saved report byte for byte. All six titles, companies, URLs, keys and decision reasons appear in [proof.json](proof.json).

| Input variation | Observed result | Deduplication consequence |
|---|---|---|
| LinkedIn HTML card and wrapped plain-text reminder | One cleaned board URL, two digest fingerprints | Keep both observations under `linkedin:10101`. The Indeed Markdown and reminder pair behaves the same way. |
| New Indeed card for Example Orbit requisition OR-1 | Separate LinkedIn and Indeed provider rows resolve to `greenhouse:exampleorbit:90001` | Group for employer review using the ATS vendor, tenant and posting ID. Keep the provider IDs as aliases. The verified CLI itself retains both rows. |
| Replayed Indeed ID with a different company | Same provider ID, held with “Forwarded copies disagree on company.” | Revoke the disputed association. Show the discrepancy rather than selecting the newest label. |
| Two visible cards with identical title, company and location, each with only an opaque link | The verified parser emits zero rows. The lane prototype emits two holds, each with an empty canonical URL and a distinct observation key. | An exact replay yields the same two keys. A different digest gets different keys. The key identifies a card occurrence, never a vacancy. |
| Contradictory requisition or duplicate matching snapshots | Hold with no employer URL. | Evidence does not establish a unique employer posting. |
| Closed or stale capture with an unambiguous employer ID | Hold with the known employer URL preserved. | Keep posting identity separate from eligibility or freshness. |

The [additional fixture](tracking-only.md) uses two labeled Markdown job cards and an unsubscribe footer. The fallback recognizes that fixture's explicit opaque-link shape, keeps the visible job fields and discards the link. An unsubscribe footer and sign-in labels produced zero holds. A recognized direct board link stayed on the normal parser path. Arbitrary mail layouts, other tracking hosts and real-world extraction coverage remain untested. The proof runs locally with a Python audit hook that rejects socket operations and subprocess launches. Temporary CLI output stays in this lane.

From this directory, run `python3 -B proof.py` to repeat all assertions. Use `--show all` to regenerate the JSON on stdout. Two independent executions produced SHA-256 `1da94d5e071dd6254b172b06abbe361ceef27edb05da96329a5ff0825723bfbf` for the JSON. This proof measures extraction and identity only. The wave-one [decision pilot](../../pilot/result.md) tracks human decisions separately.
