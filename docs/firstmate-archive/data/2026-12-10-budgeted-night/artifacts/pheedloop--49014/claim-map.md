# PheedLoop evidence map

Collage requisition 49014. Exact approved bullet-bank text in résumé order. Identity and degree match the verified prior layout control. No unlisted eligibility claim appears in the résumé.

- **R079-Y03** (Freelance Frontend Developer | NT Charts, bullet-bank.md line 1289) supports Frontend implementation and responsive React. Built responsive header navigation with a React mobile-menu toggle and scroll-aware presentation, preserving access to pricing and section links across screen sizes.
  - - Evidence: `nomar-stocks@b634d59a46ee:components/Header.tsx` (2026-01-23) · Previously public-reviewed · Frontend Engineering.
- **R079-Y02** (Freelance Frontend Developer | NT Charts, bullet-bank.md line 1287) supports Typed UI configuration. Centralized community navigation, membership tiers and legal-page links in typed site configuration, keeping repeated landing-page content consistent across the corresponding React components.
  - - Evidence: `nomar-stocks@77a4e576c8bc:lib/site.ts` (2026-01-25) · Previously public-reviewed · Web Development.
- **R002-Y01** (Triway Ads Prototype, bullet-bank.md line 77) supports Build and maintain REST-style endpoints. Built a Next.js ad attribution endpoint that normalizes campaign identifiers and stores them in a signed, HTTP-only, thirty-day cookie.
  - - Evidence: `ads-prototype@b9fca0be056d:app/api/ads/attribution/route.ts` (2026-07-28) · Local review · Backend / API Engineering.
- **R002-Y03** (Triway Ads Prototype, bullet-bank.md line 81) supports Backend input validation. Implemented server-side lead validation with a Zod schema for contact fields, course choice, message length, and required privacy acceptance.
  - - Evidence: `ads-prototype@b9fca0be056d:lib/leads.ts` (2026-07-28) · Local review · Backend / API Engineering.
- **R002-Y05** (Triway Ads Prototype, bullet-bank.md line 85) supports Relational data modelling. Modeled ad events and lead submissions in PostgreSQL with typed columns, event constraints, and row-level security enabled on both tables.
  - - Evidence: `ads-prototype@b9fca0be056d:supabase/schema.sql` (2026-07-28) · Local review.
- **R002-Y10** (Triway Ads Prototype, bullet-bank.md line 95) supports Automated regression testing. Authored cookie serialization tests for the campaign attribution payload, providing regression coverage for how signed attribution data is encoded and decoded.
  - - Evidence: `ads-prototype@b9fca0be056d:tests/cookies.test.ts` (2026-07-28) · Local review.
- **R050-Y01** (LessonOps, bullet-bank.md line 415) supports Python backend framework and validated REST responses. Implemented read-only student API endpoints with FastAPI response models and validated status filters, exposing approved lessons and source-linked question-bank content locally.
  - - Evidence: `lesson-ops@8392b332e632:apps/api/fastapi_server.py` (2026-05-10) · Local review · Backend / API Engineering.
- **R047-Y04** (Knowledge Graph, bullet-bank.md line 369) supports SQL persistence and identity protection. Protected reference updates with PostgreSQL advisory transaction locks and URL-based upserts, retaining asset identity when an existing reference receives revised metadata.
  - - Evidence: `knowledge-graph@ca47c5b4f46e:src/kg/store.py` (2026-10-22) · Local review · Backend / API Engineering.
- **R047-Y07** (Knowledge Graph, bullet-bank.md line 375) supports Database validation and restore diagnostics. Added database schema checks for the expected vector dimension, producing actionable restore guidance when a persisted reference database has incompatible structure.
  - - Evidence: `knowledge-graph@ca47c5b4f46e:src/kg/store.py` (2026-10-22) · Local review · Backend / API Engineering.
- **R029-Y03** (Firstmate, bullet-bank.md line 315) supports Reproducible local validation. Built a Docker-based Linux validation environment for Firstmate without sending repository contents as build context, making runner prerequisites reproducible locally.
  - - Evidence: `firstmate@fd916b6b2dd2:bin/fm-build-local-ci-image.sh` (2026-12-04) · Local review.
- **R029-Y04** (Firstmate, bullet-bank.md line 317) supports Continuous integration and type checks. Provisioned pinned TypeScript and Pi tooling in GitHub Actions so missing dependencies fail CI rather than silently skipping extension type checks.
  - - Evidence: `firstmate@4b0d8032d233:.github/workflows/ci.yml` (2026-12-03) · Local review.
- **R029-Y06** (Firstmate, bullet-bank.md line 321) supports end-to-end test reliability. Stabilized terminal-agent lifecycle tests by waiting for a visible readiness signal and confirming the quit command before submission.
  - - Evidence: `firstmate@414d5c8eb458:tests/fm-backend-herdr-agent-exit-shell-e2e.test.sh` (2026-12-03) · Local review.
