<!-- fm-reviewer rev=11 -->
**Recruiter · Revision 11 · 6/10 · Solid student profile, but the React proof is two months deep and there's no REST endpoint anywhere**

10-second scan: the target role (full-stack, React/Django) is clear, and paid work is clearly separate from projects. But the only paid role is a two-month *frontend* contract that's boxed to two bullets. The best Django work is a personal project. The page also never shows one API endpoint built, though "Build new REST API endpoints" is the first duty in the posting. Every claim maps to the bank. My problems are the selection and the framing.

1. **Experience is thin and contradicts the headline.** The header says "Full-Stack Developer", but the only job says "Freelance Frontend Developer" and has two bullets. Add a third bullet from the bank for the same client, such as R079-B02 (centralized typed config, about 65% less content-update time). Add one clause naming what the client product is. Without that, Jan.–Feb. 2026 reads like filler.
2. **Two back-to-back "about 85%" import bullets.** Both bullets cover CSV ingestion, and both end in the same number. They read as the same accomplishment twice. Keep the watermark bullet. Swap the management-command bullet for a request/endpoint bullet from R096 (the `api/views.py` or `login/views.py` entries) so Django shows HTTP API work, not just batch jobs.
3. **"Cutting cross-module coupling by about 65%" is not believable.** Nobody measures coupling as a percentage. A recruiter reads this as invented, and it discounts the real numbers above it. Cut it, or reframe it around something concrete, like separate `login`, `api`, `graphs` apps.
4. **No bullet says "API endpoint".** This is the closest one, and it hides it as "contact requests". Rewrite it as an API endpoint, e.g. "Built a Next.js contact API endpoint validated with Zod…". Overall the page needs at least one bullet a recruiter can match to "REST API endpoints" on sight.
5. **Stack line buries React.** "Next.js" is React, but a keyword scan for React finds it only in the two-month job. Write `React (Next.js), TypeScript, Directus`.
6. **"Keeping about 90% of entries in sync" reads as a defect.** It says 1 in 10 RSS items is wrong. It's also irrelevant to this posting. Cut it. That frees the line for finding 1 or 4.
7. **The Twitch extension doesn't help for this posting.** It's a JavaScript browser extension with no React, Django or relational DB. That's 2 of 11 bullets spent off-target. Replace it with a bank project that shows what the posting asks for and the page currently lacks: tests/QA, CI/CD, Docker/deploy, or logging/monitoring. If nothing qualifies, give the space to findings 1 and 2.
8. **Skills miss what the bullets and posting use.** Tailwind is in bullet 1 but not in Skills. Prisma and Zod appear in bullets. The posting calls out CI/CD, cloud and logging/monitoring. Add only what the bank supports (the Zoo project lists Docker, Prisma, Zod). Don't pad.

Still true and not blocking: no dates on projects (a reader can't tell what's recent), and every bullet uses the same "…, cutting X by about N%" pattern. Vary the shape on at least a few bullets.

![Recruiter review, revision 11](marked.png)

[Open the full-resolution preview](marked.png)

VERDICT: CHANGES
