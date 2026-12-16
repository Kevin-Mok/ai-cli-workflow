# Language and experience fit review

Use the exact posting and the approved claim text before signing a posting-specific fit review. Check each hard requirement independently, then record which optional skills remain gaps.

1. Quote every applicable language, tenure and scale requirement from the official posting. Record its actual section and wording. Keep an explicit requirement on HOLD when no approved fact establishes it. Two supported responsibilities do not clear a separate gap.
2. Match the exact language and work performed. JavaScript is distinct from Java. A Java teaching interface implemented in React does not establish that the applicant wrote production Java. If a posting accepts alternatives, record which one the claim establishes.
3. Verify the work context separately. Duration, professional or internship status, production launch and scale each need their own supporting facts where required. Never infer one from adjacent work, a project count or a repository label.
4. Leave optional skills unclaimed when unsupported. A missing preference alone does not stop progression when all hard gates have independently cleared. Preserve exact approval and provenance checks before asking the app to prepare a packet.

## Check cases

| Requirement and evidence | Review decision |
| --- | --- |
| Required Java, approved JavaScript UI only | HOLD. No Java claim. |
| Preferred Java, approved JavaScript UI, all hard gates cleared | Continue review. Leave Java unclaimed. |
| Required Java, approved claim explicitly describing implemented Java service | Language check clears. Assess any production or experience qualification separately. |
| Required year of work in Java, approved Java project with unknown duration | HOLD. Language evidence alone does not establish tenure. |
| Required launch at scale, approved efficient ingestion design with no launch or scale evidence | HOLD. Record the design as adjacent experience. |

Replay the real posting-fit gate probe with `node ../matcher-audit/language-gate-probe.mjs` from the job checkout. It checks the required and preferred variants, rejection without matching approval, and the trust boundary when an explicit synthetic manual approval is semantically wrong. The probe stops before rendering.
