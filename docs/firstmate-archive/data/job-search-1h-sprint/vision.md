# Job-search integration sprint

Run one hour of implementation in the OpenClaw Job Ops POC, guided by the completed Grok and GPT reports and the synthesis package. Preserve the existing runtime, canonical SQLite store, and portfolio PDF renderer.

- Requested runtime: Ultra reasoning + Fast service.
- Target: /home/kevin/coding/openclaw in an isolated ship worktree.
- Delivery: no-mistakes, merge approval required, no new remote.
- Inputs: immutable snapshots in inputs/ with SHA-256 manifest.
- Priority: verified email/discovery-to-Discord-to-resume vertical slice; widen sources only after that works.
- Boundaries: manual applications; no authenticated LinkedIn scraping; fixtures before live accounts; no production messages or secrets in artifacts.
- Current status: running. The actual OpenClaw worker is confirmed processing at GPT-6.1-Sol ultra Fast in its isolated slot. Entry point uses a tested local-only launcher repair; no primary merge or upstream Firstmate publication occurred.
- Clock: confirmed 2026-11-06T17:32:29.143148-05:00; implementation deadline 2026-11-06T18:32:29.143148-05:00.

Priority clarification: first complete the LinkedIn alert-email -> Discord route, with replay/dedupe/retry behavior. Scoring, resumes and added discovery sources are follow-on work after that path works.

Latest steering: full intake -> Discord -> fit scoring -> tailored resume/PDF -> manual review workflow is active now. Previous scoring/resume deferral is superseded. Hard implementation cutoff is 18:15 America/Toronto (23:15 UTC); freeze new scope at 18:05 and persist the reset/week handoff by 18:10. Preserve all partial work and truthful verification status.
