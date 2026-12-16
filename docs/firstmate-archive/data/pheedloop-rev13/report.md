# PheedLoop 49014 · Resume revision 13 — Neon findings addressed

**Task:** address Neon's 8 findings on revision 12 (https://github.com/Kevin-Mok/job-search-discord-mvp/pull/26, Software Engineer, Entry Level, Toronto, requisition 49014) while preserving every owner-confirmed percentage.
**Working dir:** `/home/kevin/coding/firstmate/data/pheedloop-rev13/rev-13/` (built from `/home/kevin/coding/firstmate/data/pheedloop-loop-author/rev-12/resume.tex`).
**Result:** all 8 findings fixed or partially fixed; 10/10 owner-confirmed numbers preserved byte-for-byte in meaning and value; 1 new bank-confirmed claim added; one page; layout check passes; anonymized review copy passes the PII gate.

## Deliverables

All in `/home/kevin/coding/firstmate/data/pheedloop-rev13/rev-13/`:

| File | Purpose | SHA-256 (prefix) |
|---|---|---|
| `resume.tex` | revision 13 source | `93e80611…` |
| `resume.pdf` | one-page render | `6e87b640…` |
| `resume-preview.png` | 200 DPI preview (1700×2200) | `53c3b727…` |
| `resume-text.txt` | `pdftotext -layout` extraction | `7939c9d5…` |
| `review.tex` / `review.pdf` / `review.png` | anonymized review copy | `dae866eb…` / `d5589df0…` / `6af149cd…` |
| `claim-metrics.json` | 11-claim provenance map (v13) | `e4b9ae7a…` |
| `build-claim-metrics.py` | generator that recomputes every bank digest | — |
| `layout-check.txt`, `resume-pass1.txt`, `resume-pass2.txt`, `SHA256SUMS` | run evidence | — |

Full hashes in `SHA256SUMS`.

## Verification evidence (final files, run in this order)

1. **Build:** `pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error resume.tex` twice → `PASS1/2 OK`, no overfull/underfull boxes (`grep -c 'Overfull' resume.log` → `0`).
2. **Page count:** `pdfinfo resume.pdf` → `Pages: 1`, `Page size: 612 x 792 pts (letter)`.
3. **Layout check:**
   `python3 -B /home/kevin/coding/firstmate/data/2026-12-11-resume-recruiter-night/job-search-night/scripts/check-resume-layout.py --portfolio-root /home/kevin/coding/portfolio-site resume.pdf`
   → `MS layout: top 48.95 pt; bottom 30.55 pt (3.86%); Web Dev target 33.72 pt, acceptable 21.79 to 51.72 pt.` → exit 0.
   (Baseline rev-12 re-rendered unchanged first: top 48.95 pt; bottom 43.26 pt — the rev-13 additions consumed the slack via reflow, not font shrinking: font size and `linespread` are untouched; `parskip` 7.0→5.0 pt and `\head` pre-vspace 8→6 pt only.)
4. **Anonymization gate:** `review.tex` = `resume.tex` with the name line replaced by `{\LARGE\bfseries Candidate \textperiodcentered{} Toronto, ON}\par` and the contact line deleted (rev-12 convention). Built with pdflatex ×2 → `Pages: 1`; `pdftoppm -r 200 -png -singlefile review.pdf review` → `review.png`; `tesseract review.png - | grep -i -E 'mok|kevin|@|github|linkedin'` → **prints nothing** (grep exit 1). Tesseract does read the page: first line OCRs as `Candidate - Toronto, ON`.
5. **Same-path refresh gate:** bank SHA-256 `926decf059aec089e27ecc6fc039861ad65684c1d3bcbd79aac4da8831f4c566` — byte-identical to the v12 pin (no drift, documented no-op). Frozen posting `0f32b9fe…` and bankSource `b0bb5f31…` also match the v12 pins.
6. **Claim map integrity:** every `entrySha256`, `metricLineSha256`, and `trackedIdentity.bodySha256` in the new `claim-metrics.json` was recomputed from the bank files with the same extraction rules as v12 and verified (`all new-claim SHAs verified: True`). All 11 `layoutYRangePt` values were measured from the final `resume.pdf` via `pdftotext -bbox`.
7. **Metric continuity:** v12's ten metrics `~70/~65/~60/~90/~75/~65/~85/~60-new/~75/~85/~55` → v13 carries all ten unchanged (`v12 metrics all present in v13: True`); the only new number is the bank-confirmed `~60%` postmortem claim (R031-B04).

## Finding-by-finding resolution

**1. "Every bullet repeats the same 'about XX%' formula; Zod rejects 100% of schema-failing inputs; '85% of volatile diagnostic evidence' cannot be measured."**
Fixed without deleting any confirmed number (the brief and `.local/resumes/MEASURED-BULLETS.md` forbid removing owner-confirmed values, and the measured-bullets rule requires a number on every bullet):
- Verb/frame monotony broken: openers now `Implemented, Centralized, Created, Built, Mapped, Paired, Built, Authored, Filtered, Paginated` (was 5×`Built` + 7×"cutting…by about"). Only 2 of 11 bullets open with "Built" (resume.tex:25–39).
- Zod logic complaint: the ~90% claim is reframed to the bank's own Backend / API Engineering variant — "cutting invalid PostgreSQL write attempts by about 90%" (bank line 2248: `* Separated request schema validation and database persistence into a clean API route, cutting invalid PostgreSQL write attempts by \~90%.`). Same owner-confirmed ~90%, now logically coherent (a decrease in invalid write attempts, not a rejection rate). resume.tex:30; claim `R127-B03` metricLine moved 2244→2248, type "fraction blocked"→"relative decrease".
- Gitea artifacts concretized: "preserving about 85% of volatile **process, socket and log** evidence" — the artifact list is the bank entry's own mechanism ("Snapshotting processes, sockets, and logs prior to restarts", bank line 346). resume.tex:34.

**2. "Only Python/Django proof is eight years old; bullets out of order; watermark contradicts itself; 75% has no baseline."**
- No current Django work exists in the bank: every R096 (spotify-library-intelligence-dashboard) entry is dated 2018-06-29 to 2019-06-07 (bank lines 1238–1360); the project range extends to 2026-02-20 but no bank bullet postdates 2019-06-07. So the finding's fallback was applied: the Spotify block moved **below both 2026 project blocks** (resume.tex:36) and its bullets reordered **endpoints → deduplication → pagination** (resume.tex:37–39).
- Exact dedupe rule now stated: "Filtered CSV imports against each user's latest stored play timestamp" (bank line 1294: "incremental watermark deduplication … against each user's latest stored timestamp"; justification line 1296: "Filtering rows against `MAX(played_at)`"). ~85% and the "on overlapping uploads" scope unchanged.
- Baseline now stated for ~75%: "versus the prior manual process" (bank justification line 1282: "Automating CSV validation and PostgreSQL persistence cuts manual import time by ~75%").
- **Bank cannot support:** row counts or payload-size reductions in KB — no such numbers exist anywhere in the bank; inventing them is forbidden. This is why the three percentages remain (owner-confirmed) with rules/baselines added instead.

**3. "REST APIs headline not backed; zero testing/QA, code review, CI/CD, monitoring evidence."**
- REST evidence concentrated: "contact API endpoint enforcing Zod validation before Prisma persistence" (resume.tex:30), "server-side listening-history CSV upload and parsing endpoints in Django" (resume.tex:37), "Mapped Directus payloads through a typed adapter" (third-party CMS integration, resume.tex:31).
- Monitoring/post-deployment troubleshooting added: new bullet from bank `R031-B04` — "Authored an evidence-backed Gitea latency incident postmortem with root-cause logs and remediation steps, cutting repeat incident triage time by about 60%" (bank line 354), directly serving posting line 17 ("Own post-deployment testing, fixes, and troubleshooting… Use logging and monitoring tools") = requirement `PL16`, which had zero mapped claims in the v2 approved-claims registry.
- **Bank cannot support:** HTTP methods (no bank line names GET/POST), and automated testing (Pytest/Jest) exists only in projects not on the page: `R082-B10` (openclaw, fixture-based sync regression suite, ~75% CI flakiness, bank line ~950), `R055-B06` (java-lesson-4 Vitest, ~85%), `R057-B03` (maxfield-academy unittest fixtures, ~85%), `R049-B02` (leetcode assertion runner, ~55%). Adding a fifth project block does not fit the one-page budget; peer code review and team Git PR workflow have no bank entries at all (`PL07`/`PL15` remain unmapped). Raised as a captain call below.

**4. "Five of ten bullets open with 'Built'; unscoped percentages on a two-month gig."**
Fixed: verbs varied (above); scope qualifiers added only where the bank supports them — "for a client membership site", "on overlapping uploads", "on large histories" (pre-existing), plus the new "versus the prior manual process" and the process/socket/log artifact list. **Bank cannot support:** viewport sizes, page counts, or DevTools profiler numbers — none exist in the bank, so no such qualifiers were invented.

**5. "Zoo blog split across two blocks pads one small site into two thin entries."**
Fixed by the finding's first option: the Docker/Nginx deployment bullet (R031-B02, ~65% unchanged) moved into the Toronto Zoo Field Notes block (resume.tex:32), and `Self-Hosted VPS Operations` now holds only non-overlapping multi-service work — the Gitea audit/incident scripts (~85%) and the new Gitea postmortem (~60%). The Zoo stack line gained `Docker, Nginx` accordingly (resume.tex:29). Bank metric line 330 names the site domain; on-page wording stays sanitized per `PROJECT-SHARING.md` ("the blog's deployment").

**6. "CS degree buried; include graduation month; unexplained 2024–2025 gap."**
- Education moved directly below the header (resume.tex:20–21), the finding's first allowed position, so the degree for this BSc-required entry-level role is the first thing after the contact line.
- Date upgraded from bare `2024` to the master's `2019 – 2024` attendance range — the owner-established form used by the other master-derived case resumes (e.g. `/home/kevin/coding/firstmate/data/2026-12-11-resume-recruiter-night/cases/citi-261007699/v1-frontend-offline/resume.tex:42`; master variants at `/home/kevin/coding/firstmate/data/2026-11-12-job-e2e/resume-master-variants.mjs:46`).
- **Bank/master cannot support the graduation month:** no owner source contains one — every master variant and case resume says only "2019 - 2024" or "2024". Adding a month would invent a date. Captain call below.
- **Gap:** the bank has no 2024-dated owner-confirmed entry and exactly one 2025-dated project — `R081` (online-ping-cog, Python/discord.py, 2025-11-01→06, bank line 804). The AWS/Terraform practice project (May–Jun 2024, master variants line 150) exists in the bank only as "Retained reference · confirm before use" rows (`SRC-AWS-01/02`, bank lines 2460–2482), not owner-retested results, so `MEASURED-BULLETS.md` bars them without captain confirmation. Captain call below.

**7. "Dates buried in parentheses; stacks on the right; reverse-chronology disguised."**
Fixed: dates right-aligned in every section — Education `2019 – 2024` (resume.tex:21), Experience `Jan.–Feb. 2026` (resume.tex:24), projects `2026 / 2026 / 2018` right-aligned via the new `\pentry` command with tech stacks inline after a `|` separator on the left (resume.tex:29, 33, 36). Projects ordered newest-first: both 2026-03 blocks (Zoo entries 2026-03-01→13, VPS entries 2026-03-18→19) precede the 2018 block. Spotify's `(2018)` parenthesis-date is gone.

**8. "Skills line crowds categories, omits Directus/Nginx/Bash/systemd, lists Git/SQL without evidence."**
Fixed: four grouped lines (resume.tex:41–44) — `Languages | Python, TypeScript, JavaScript`; `Frameworks & Libraries | React, Next.js, Django, Tailwind CSS, Zod, Prisma`; `Databases | PostgreSQL`; `Infrastructure & Tools | Directus, Docker, Nginx, Bash, systemd, Git`. Every entry is evidenced by an on-page bullet (Docker and Nginx by the merged deploy bullet, Bash by the Gitea scripts, Directus by the adapter bullet). Two removals with reasons: `SQL` dropped (no raw SQL appears on the page — ORM/Django work only; PostgreSQL under Databases covers the posting's relational-DB line), and `REST APIs` dropped as a skills-list concept (it stays in the headline, now backed by endpoint bullets per finding 3). `Git` is retained under Infrastructure & Tools with its only on-page evidence being the Gitea (self-hosted Git service) work; team Git collaboration remains unverified — honest limitation, not claimed.

## Claim continuity and corrections

- All ten v12 claims carry over with identical `metricLine`, `entrySha256`, and `trackedIdentity` (verified programmatically), except: `R127-B03` metricLine 2244→2248 (the reframing above, same bank entry and tracked identity), and `R031-B02` `displayedUnder` moved to "Toronto Zoo Field Notes" (the merge).
- One new claim: `R031-B04` (~60%, bank line 354, PL16).
- **v12 data bug found and corrected:** the v12 `claim-metrics.json` recorded a `metricLineSha256` for `R079-B02` that is 65 hex characters (invalid; stray character inside `…a8230e1…` → `…a82330e1…`). Rev-13 records the true SHA-256 of bank line 728. Pure transcription error in the map — the rendered v12 resume and its metric were unaffected.
- `changeFromV12` in `claim-metrics.json` records the full delta, including the reflow numbers.

## Captain calls (registered as a held task, origin `pheedloop-rev13`)

The review left three genuine questions only the captain can settle; they gate any rev-14, not this delivery:

1. **Graduation month:** no source has it. If Kevin supplies the month, it is a one-line edit to the Education date.
2. **2024–2025 gap:** options — (a) leave as-is (education range + 2026 work reads as job search after graduation); (b) confirm the retained-reference `SRC-AWS-01/02` rows so the May–Jun 2024 AWS/Terraform project can join the page (also serves the posting's "cloud platforms" line); (c) add `R081` (Nov 2025 Python) at the cost of page space.
3. **Testing/CI evidence:** the bank's testing bullets all live in projects not on the page (openclaw, java-lesson-4, maxfield-academy, leetcode). Options — (a) accept the postmortem bullet as the operations/monitoring evidence; (b) swap an on-page bullet for one testing claim in rev-14.

## Recommendation

Rev-13 is ready for Firstmate to review and post: every Neon finding is fixed or has a documented, bank-grounded reason for the residual part; all owner-confirmed numbers survive; the layout and PII gates pass on the final bytes. Nothing here should ship directly — out of scope per the brief (no commit, push, PR comment or review; Firstmate reviews and posts).

## Reproduction

```bash
cd /home/kevin/coding/firstmate/data/pheedloop-rev13/rev-13
pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error resume.tex   # ×2
pdfinfo resume.pdf | grep Pages                                              # Pages: 1
python3 -B /home/kevin/coding/firstmate/data/2026-12-11-resume-recruiter-night/job-search-night/scripts/check-resume-layout.py --portfolio-root /home/kevin/coding/portfolio-site resume.pdf
pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error review.tex  # ×2
pdftoppm -r 200 -png -singlefile review.pdf review
tesseract review.png - | grep -i -E 'mok|kevin|@|github|linkedin'              # must print nothing
python3 -B build-claim-metrics.py                                            # regenerates claim-metrics.json (rebuild resume-preview.png / resume-text.txt first if the PDF is re-rendered)
```
