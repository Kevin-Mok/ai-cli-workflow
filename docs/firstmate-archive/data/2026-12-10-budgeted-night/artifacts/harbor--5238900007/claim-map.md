# Harbor evidence map

Greenhouse 5238900007. All résumé bullets match the approved bank. Education and contact fields use the verified prior layout control. Travel, authorization, C#/.NET, XML and Elite 3E are not asserted.

- **R079-Y02** (Freelance Frontend Developer | NT Charts, bullet-bank.md line 1287) supports Typed configuration and maintainability. Centralized community navigation, membership tiers and legal-page links in typed site configuration, keeping repeated landing-page content consistent across the corresponding React components.
  - - Evidence: `nomar-stocks@77a4e576c8bc:lib/site.ts` (2026-01-25) · Previously public-reviewed · Web Development.
- **R079-Y03** (Freelance Frontend Developer | NT Charts, bullet-bank.md line 1289) supports Client-facing interface implementation. Built responsive header navigation with a React mobile-menu toggle and scroll-aware presentation, preserving access to pricing and section links across screen sizes.
  - - Evidence: `nomar-stocks@b634d59a46ee:components/Header.tsx` (2026-01-23) · Previously public-reviewed · Frontend Engineering.
- **R002-Y01** (Triway Ads Prototype, bullet-bank.md line 77) supports Integrate software through HTTP endpoints. Built a Next.js ad attribution endpoint that normalizes campaign identifiers and stores them in a signed, HTTP-only, thirty-day cookie.
  - - Evidence: `ads-prototype@b9fca0be056d:app/api/ads/attribution/route.ts` (2026-07-28) · Local review · Backend / API Engineering.
- **R002-Y05** (Triway Ads Prototype, bullet-bank.md line 85) supports Develop relational data models. Modeled ad events and lead submissions in PostgreSQL with typed columns, event constraints, and row-level security enabled on both tables.
  - - Evidence: `ads-prototype@b9fca0be056d:supabase/schema.sql` (2026-07-28) · Local review.
- **R002-Y06** (Triway Ads Prototype, bullet-bank.md line 87) supports Write SQL reporting queries. Created a PostgreSQL reporting view that groups campaign traffic, CTA clicks, and leads, calculating conversion rates with a zero-denominator guard.
  - - Evidence: `ads-prototype@b9fca0be056d:supabase/schema.sql` (2026-07-28) · Local review.
- **R002-Y10** (Triway Ads Prototype, bullet-bank.md line 95) supports Create regression tests for integrations. Authored cookie serialization tests for the campaign attribution payload, providing regression coverage for how signed attribution data is encoded and decoded.
  - - Evidence: `ads-prototype@b9fca0be056d:tests/cookies.test.ts` (2026-07-28) · Local review.
- **R047-Y04** (Knowledge Graph, bullet-bank.md line 369) supports Preserve relational data integrity. Protected reference updates with PostgreSQL advisory transaction locks and URL-based upserts, retaining asset identity when an existing reference receives revised metadata.
  - - Evidence: `knowledge-graph@ca47c5b4f46e:src/kg/store.py` (2026-10-22) · Local review · Backend / API Engineering.
- **R047-Y07** (Knowledge Graph, bullet-bank.md line 375) supports Detect database schema incompatibilities. Added database schema checks for the expected vector dimension, producing actionable restore guidance when a persisted reference database has incompatible structure.
  - - Evidence: `knowledge-graph@ca47c5b4f46e:src/kg/store.py` (2026-10-22) · Local review · Backend / API Engineering.
- **R111-Y02** (Session Analytics, bullet-bank.md line 807) supports Process incremental structured records. Added incremental JSONL ingestion with per-file checkpoints and boundary verification, resuming appended session records without reparsing every historical rollout during each scan.
  - - Evidence: `track-codex-sessions@33ce9ed0f8f2:src/codex_time/ingest.py` (2026-10-14) · Previously public-reviewed · Developer Tools / Platform Engineering.
- **R111-Y04** (Session Analytics, bullet-bank.md line 811) supports Select data fields safely during integration. Built a content-selecting JSON parser that retains accounting metadata while skipping conversation bodies, allowing usage ingestion without storing full prompt and response text.
  - - Evidence: `track-codex-sessions@33ce9ed0f8f2:src/codex_time/ingest.py` (2026-10-14) · Previously public-reviewed · Developer Tools / Platform Engineering.
- **R082-Y04** (Job Review Tools, bullet-bank.md line 577) supports Normalize ingested source text. Normalized HTML entities and typographic whitespace in saved job descriptions so quoted requirements remain readable and truncation signals survive text conversion.
  - - Evidence: `openclaw@409400ac6e96:src/core/job-description.ts` (2026-11-12) · Local review.
- **R082-Y05** (Job Review Tools, bullet-bank.md line 579) supports Run reproducible integration tests. Fixed a clean-checkout test dependency by building the TypeScript CLI before invoking compiled output, making job-description integration tests independent of stale artifacts.
  - - Evidence: `openclaw@4224836419ac:tests/job-description-cli.test.ts` (2026-11-12) · Local review.
