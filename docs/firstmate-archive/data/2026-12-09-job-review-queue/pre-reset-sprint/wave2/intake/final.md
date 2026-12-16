Captain, run these checks from the [intake lane](/home/kevin/coding/firstmate/data/2026-12-09-job-review-queue/pre-reset-sprint/wave2/intake). No sudo required.

python3 -B proof.py

**Expected:**

```text
PASS | 8 occurrences | 6 provider IDs | 0 replay additions | 2 tracker-only cards held
```

jq -r '.rows[] | select(.providerKey == "linkedin:10104") | [.title, .company, (.canonicalEmployerUrl // "held"), .reason] | join(" | ")' proof.json

**Expected:**

```text
Junior Software Analyst | Example Orbit | held | The snapshot lacks a supported direct employer ATS posting route.
```

jq -r '.crossBoardExample | [.employerKey, (.providerAliases | join(", "))] | join(" | ")' proof.json

**Expected:**

```text
greenhouse:exampleorbit:90001 | indeed:aaaaaaaa00000009, linkedin:10101
```

**Verified.** All three checks passed offline. Eight synthetic alert occurrences resolved to six provider IDs. Replay reproduced the report byte for byte. The existing parser dropped two tracker-only cards. The lane prototype retained both titles and companies, left their employer URLs empty and assigned distinct observation keys.

**Use.** Deduplicate repeated alerts by provider ID. Group across providers only when their evidence resolves to the same employer posting ID. A tracker-only card stays on hold until a direct employer capture establishes its destination.

**Implemented.** Saved the [result](/home/kevin/coding/firstmate/data/2026-12-09-job-review-queue/pre-reset-sprint/wave2/intake/result.md), [deterministic proof](/home/kevin/coding/firstmate/data/2026-12-09-job-review-queue/pre-reset-sprint/wave2/intake/proof.py) and [observed output](/home/kevin/coding/firstmate/data/2026-12-09-job-review-queue/pre-reset-sprint/wave2/intake/proof.json) in this lane. The fallback covers the tested labeled Markdown layout. Real-mail coverage remains unverified.