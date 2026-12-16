# Queued LinkedIn public Toronto proof of concept

Integrate the standalone capture approach into OpenClaw only after PR1 has actual green hosted CI. Keep the MVP read-only and preserve the active PR1 validation run. This is the next approved route after PR1; the previously approved ATS-adapter follow-up remains later work, not silently cancelled or started in parallel.

## Delivery and dependency

- State: in flight; local Sol-medium worker dispatched after verified PR1 CI green. Source review/test planning started; no live capture yet.
- Dependency: job-description-pr1-20261111 reaches verified checks-green/pre-merge. A task dependency is recorded conservatively; firstmate must clear that scheduling dependency at verified green CI, without requiring PR1 merge. No automatic dispatch on elapsed time or a local test pass.
- Project: existing OpenClaw /home/kevin/coding/openclaw; canonical GitHub Kevin-Mok/job-search-ops. New isolated branch/PR, no merge. Base and stacking must be resolved against actual green PR1 head at dispatch.
- Delivery: no-mistakes; yolo off; all workers, delegates and pipeline agents GPT-6.1-Sol MEDIUM. Normal intake/dispatch checks apply later.
- PR1 remains at CI fix_review with repository-identity blocker; this queued request grants no abort, restart, fresh executor, validator record change or pipeline supersession authority.

## Accepted scope

1. New linkedin_public source through PR1 persisted global/per-source gates and kill switch, explicit enable/configuration. Existing Indeed automation stays disabled with zero budget. No signed-in LinkedIn automation or browser-profile access.
2. Signed out; no login, cookies, proxies, credential import, cookie export, fingerprint/TLS evasion, rotating identity or CAPTCHA bypass. Honest user agent; one request at a time, at least15 seconds between starts; at most25 total HTTP requests/run including search, details, redirects and errors. Persist pacing/budget state so restart cannot evade limits.
3. Immediate whole-run stop on429/999/auth wall or challenge; carry forward any stricter MVP stop rule, retain already completed records, persist cooldown across restarts. Only Kevin explicitly clears cooldown; no automatic timer, retry, new process, config toggle or new run may clear it. No fallback scraping or alternate identity.
4. Search: software engineer, Toronto, Ontario, Canada, last24h, approximately10 results. URL/ID: public LinkedIn IDs/URLs already provided or extracted from locally available Gmail alerts; this grants no live Gmail connection/send. Parse genuine posting-date metadata/relative dates with captured-at provenance rather than substituting the capture date; no invented posting date. Cover URL mode null-date regression offline first.
5. Route canonical identity/title/company/location/full description/date/URL/captured-at through PR1 immutable description storage and strict completeness gate. MVP full/text-length heuristic alone is insufficient. Held partial/layout_unknown/needs_login/blocked/expired content cannot feed fit/tailoring; no automatic promotion of historical holds.
6. Reuse existing fit scoring and approved evidence, tailored CMU one-page resume generation and geometry checks. One Discord thread per posting, containing posting summary, fit notes, URL and matching tailored PDF. New explicit config flag governs PDF delivery for THIS flow and stays off by default; prior blanket PDF ban is superseded only within this approved flow, not globally. Respect thread/posting identity and exact PDF association.
7. Real captured descriptions, profile data and resume outputs remain private/local/gitignored. No real pages/descriptions/PDFs in commits, fixtures, PR artifacts or logs. Standalone MVP path is read-only; port/integrate into new OpenClaw worktree rather than editing it in place.

## Verification and live boundaries

- First write defining synthetic offline tests and observe RED before implementation. Fake clock/request transport for pacing/caps/redirects, both modes/date parsing, cookie refusal, status/auth/challenge stop, persisted Kevin-only cooldown, source kill/budget checks and zero Indeed requests. Import/dry-run must make zero HTTP requests.
- Test canonical description ingestion and all completeness holds, fit-to-resume association, geometry, one posting/one thread and exact PDF bytes with synthetic profiles and MOCKED Discord only. Include disabled config flag, global/source kill, stale version and restart behavior. All default automated tests stay offline.
- Only allowed live product network: one small bounded LinkedIn capture validation, at most10 postings TOTAL across modes, still at most25 HTTP requests/run and15s pacing, only after offline proof and PR1 green. Stop on any block/challenge; never retry around it. Save real outputs privately, with safe aggregate count/status evidence. No live Discord or Gmail sends tonight; M5 remains unchanged. Package/forge operations through the normal validation path are distinct from product live-account testing.
- At readiness: normal no-mistakes PR and actual hosted CI on Sol medium, no merge. Report exact live request count, timing, block/cooldown state and actual completeness/date coverage; no claim of live delivery.

## Source observations and precedence

Read /home/kevin/coding/jd-capture-mvp/README.md and TASK.md only. README describes python-jobspy1.4.1, run-scoped process-wide scraper patching, >=15s pacing, cap25, explicit redirect gating and conservative completeness heuristics. Do not assume process-wide patches are safe for concurrent integrated calls.

Captain reports standalone2:40AM live10/10 full descriptions/no blocks. The read README still says live access unverified and task brief originally prohibited live requests; report the10/10 as captain-provided evidence, not an independently repeated live test. Current captain approval governs the later bounded integration test.

MVP README preserves server-issued anonymous cookies, while latest captain instruction says no cookies. Latest instruction wins: integration must reject cookie storage/sending rather than silently copying anonymous-cookie behavior or clearing cookies as evasion. No MVP edit or live request is needed to queue this task.

## Checklist

- [x] Preserve exact captain request.
- [x] Read MVP README/TASK without edits.
- [x] Record permission change and gating plan in NIGHT_NOTE/backlog.
- [x] PR1 actual green hosted CI and pre-merge checkpoint: cd98039338ccc42da05f7830610ae09afb813c54, 2passed/0failed, open/non-draft/unmerged.
- [x] Dispatch isolated OpenClaw ship with Sol medium/no-mistakes/yolo off and written launch brief. Worktree /home/kevin/coding/chartclutch/.worktrees/drawing-night-pool/.treehouse/openclaw-77206b/1/openclaw, basecd980393, endpoint firstmate:fm-linkedin-public-toronto-poc-20261112.
- [ ] Offline RED/GREEN, integration, geometry and mocked delivery proof.
- [ ] Bounded allowed LinkedIn capture proof, if source remains clear.
- [ ] Pipeline/PR/CI; no merge.

Dispatch resolution: explicit captain Sol-medium/no-mistakes/yolo-off override governs; configured big-feature xhigh rule was read and is overridden, not silently applied. Native Codex model catalog supports gpt-6.1-sol/medium; current PR1 agents independently prove support. Registry lacks openclaw; existing explicit project/remote and per-task instructions suffice, default fm/ prefix resolved; no registry/config/pin edits. Local default backend, no cloud agents.
