# Artifact verification and measurement

Use these reviewed findings to compare a failure with prior evidence. Check applicability and diagnostics before choosing a remedy; keep its verification scope and limits explicit.

## ext-preexisting-truncated-suite

- Status: **unresolved**; root-cause confidence: **confirmed**; verification scope: **none**.
- Symptoms: Vitest esbuild Unexpected end of file; tracked ad-redirect test ends at line 32; full verification blocked despite partial passing suites
- Applicability: Repositories with an already-truncated required regression file.
- Diagnostic checks: Inspect the complete file and baseline status before assigning ownership.; Separate a transform/collection defect from application failures.; Do not treat the remaining passing suites as a full-suite pass.
- Remedy: Repair only within authorized scope or report the baseline failure with exact partial results. If restored assertions inspect URLSearchParams, compare actual entries rather than object properties.
- Verification evidence: The later gate report records 46 tests in 20 suites passing before one failed suite; another infrastructure report describes fixes underway but no completed aggregate result for those corrections.
- Limitations: No successful final full application suite is established by these records alone; intentional RED is a separate category.
- Sources:
  - [2026-09-22-readme-gate-missing.md](/home/example/coding/example-client-app/docs/postmortem/2026-09-22-readme-gate-missing.md) (SHA-256 `f48da0e0a70d`; 1 alias(es), all retained in [sources.json](../sources.json)).
  - [2026-09-23-infrastructure-patch-failure.md](/home/example/coding/example-client-app/docs/postmortem/2026-09-23-infrastructure-patch-failure.md) (SHA-256 `bc27ed7ce2b0`; 1 alias(es), all retained in [sources.json](../sources.json)).

## ext-process-memory-accounting

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: ru_maxrss reports over 1 GiB for bounded import; fresh idle Python has high inherited RSS peak; /proc/self/status VmHWM differs sharply
- Applicability: Linux benchmark processes launched through runners that retain pre-exec high-water accounting.
- Diagnostic checks: Compare ru_maxrss with /proc/self/status VmHWM in a fresh no-work interpreter.; Measure startup, import and query stages before rewriting the collector.
- Remedy: Measure the current executable's VmHWM and label the measurement source in benchmark output.
- Verification evidence: An idle interpreter reported about 1.2 GiB ru_maxrss versus about 11 MiB VmHWM; corrected 260,000-message benchmark exited 0 with 26.33 MiB peak RSS.
- Limitations: VmHWM is Linux-specific and measures current-process peak, not child/whole-system memory. Retain the measurement label.
- Sources:
  - [2026-10-04-benchmark-memory.md](/home/example/coding/discord-backup/docs/postmortem/2026-10-04-benchmark-memory.md) (SHA-256 `f238bb056b66`; 1 alias(es), all retained in [sources.json](../sources.json)).

## ext-xlsx-export-view-loss

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: freezeAtPosition succeeds but XLSX has no pane element; hidden Calc document loses frozen headers; in-memory view differs from exported artifact
- Applicability: Headless/hidden LibreOffice XLSX export requiring persistent frozen headers and gridline preferences.
- Diagnostic checks: Inspect worksheet sheetViews in the ZIP independently of the builder.; Reload the exported workbook in a real office runtime and inspect frozen-pane and gridline state.
- Remedy: Add standard frozen-pane and active-cell metadata after export while preserving all other archive members, formulas, styles and validation.
- Verification evidence: The missing-pane regression first failed then passed; reload confirmed hasFrozenPanes and hidden gridlines; 17 workbook checks passed.
- Limitations: Archive modification must preserve unrelated entries and be verified by real reload; passing formula checks alone does not prove view preferences.
- Sources:
  - [2026-10-05-freeze-panes-export-loss.md](/home/example/coding/codex-usage/docs/postmortem/2026-10-05-freeze-panes-export-loss.md) (SHA-256 `68398b788f3d`; 1 alias(es), all retained in [sources.json](../sources.json)).

## ext-xml-boolean-semantics

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: AssertionError requiring showGridLines="0"; export uses showGridLines="false"
- Applicability: Semantic verification of exported XML booleans.
- Diagnostic checks: Parse or normalize valid XML boolean forms rather than matching only one string.; Verify frozen row counts independently of gridline serialization.
- Remedy: Accept both valid false spellings and validate intended pane counts; change the verifier when the export is semantically correct.
- Verification evidence: Corrected archive, frozen-header, gridline, session-validation and original-hash checks passed; 20 workbook tests had passed.
- Limitations: A verifier correction is justified by XML semantics and independent state evidence, not by weakening an assertion to match any output.
- Sources:
  - [2026-10-05-final-view-check-assumption.md](/home/example/coding/codex-usage/docs/postmortem/2026-10-05-final-view-check-assumption.md) (SHA-256 `d7ff5e5b6613`; 1 alias(es), all retained in [sources.json](../sources.json)).

## local-authored-markdown-whitespace

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: git diff --cached --check rejects postmortem trailing spaces or EOF residue
- Applicability: Locally authored Markdown incident and documentation changes.
- Diagnostic checks: Check working and staged diffs for whitespace before delivery.
- Remedy: Remove only accidental authored trailing spaces and extra final blank lines; rerun the staged check.
- Verification evidence: Both incidents record staged whitespace checks passing after whitespace-only cleanup.
- Limitations: Do not normalize immutable pinned upstream files merely to clear this check; that separate exception requires integrity evidence.
- Sources:
  - [2026-08-24-design-skills-doc-whitespace.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-08-24-design-skills-doc-whitespace.md) (SHA-256 `e0d83035b6bc`; 2 alias(es), all retained in [sources.json](../sources.json)).
  - [2026-08-24-refresh-config-postmortem-whitespace.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-08-24-refresh-config-postmortem-whitespace.md) (SHA-256 `3aad855d8fd0`; 2 alias(es), all retained in [sources.json](../sources.json)).

## local-deployable-file-set-verification

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: installed byte comparison reports missing __pycache__ file; source/live ledger changes during verification
- Applicability: Package verification with intentionally excluded generated caches and concurrent knowledge writers
- Diagnostic checks: Inspect cache exclusions and exact deployable file sets; Compare the deployment snapshot and current source; preserve concurrent learning entries
- Remedy: Compare deployable artifacts, preserve concurrent reviewed entries, then apply the latest validated knowledge through exact owned targets.
- Verification evidence: Initial generated-cache comparison failed, and later checks identified legitimate concurrent ledger/config changes. Corrected exact verification passed all 13 deployable files, Claude directory link and installed-layout retrieval from /tmp; preserve current unrelated state and verify fresh mutation-boundary hashes.
- Limitations: Established cache exclusions cannot hide real mismatches. Concurrent source revisions require their own review; installed identity does not prove an agent loaded guidance. Do not restore stale protected snapshots.
- Sources:
  - [2026-10-05-postmortem-memory-installed-cache-check.md](/home/example/linux-config/docs/postmortem/2026-10-05-postmortem-memory-installed-cache-check.md) (SHA-256 `9147933e5e04`; 1 alias(es), all retained in [sources.json](../sources.json)).

## local-doctor-provenance-baseline

- Status: **unresolved**; root-cause confidence: **supported**; verification scope: **none**.
- Symptoms: doctor invalid_source_provenance for metaprompt SOURCE.md; doctor duplicate_active_skill_slug warning
- Applicability: Existing workflow doctor audit while adding unrelated incident memory.
- Diagnostic checks: Run workflow/doctor tests and the doctor audit before implementation.; Compare exact diagnostic identities after changes and distinguish errors from warnings.
- Remedy: Preserve the unrelated skill policy/provenance; require no additional objective failures and reconcile the doctor schema/text in a separately authorized provenance task.
- Verification evidence: Baseline workflow suite passed 11 of 12, doctor unit suite passed 19, and doctor audit exited 1 with one provenance error plus one duplicate warning.
- Limitations: No provenance remedy is implemented; a green doctor test suite does not make the repository audit green. Fresh postimplementation comparison remains required.
- Sources:
  - [2026-10-05-postmortem-memory-baseline-checks.md](/home/example/linux-config/docs/postmortem/2026-10-05-postmortem-memory-baseline-checks.md) (SHA-256 `0fd87f6f7b04`; 1 alias(es), all retained in [sources.json](../sources.json)).

## local-frozen-measurement-defects

- Status: **unresolved**; root-cause confidence: **confirmed**; verification scope: **none**.
- Symptoms: frozen allocation summary differs from schedule; native matcher rejects FINAL heading suffix; hard failure labels mix format and authorization; held-out compiler handoff has no solver outcome
- Applicability: Already frozen benchmark artifacts with later-discovered adapter, metadata or labeling defects.
- Diagnostic checks: Use actual frozen schedule and durable ledgers for counts.; Separate observed task outcomes from unmeasured downstream stages.; Compare independent derivative aggregation without mutating frozen bytes.
- Remedy: Preserve primary scores, charges and frozen inputs; disclose each specific defect and its measurement limit. Repair schema/parser categories only in a future authorized version.
- Verification evidence: Final independent aggregates reconciled 100 attempts and 754 requests; frozen files matched; adapter limitations and zero observed eligibility effects were disclosed.
- Limitations: No held-out regrading, parser recovery or invented downstream result occurred. Reported native flags may undercount valid human-readable packages.
- Sources:
  - [2026-10-03-metaprompt-selection-validation.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-10-03-metaprompt-selection-validation.md) (SHA-256 `21607fa9f53f`; 2 alias(es), all retained in [sources.json](../sources.json)).

## local-genuine-template-incident

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: dated template-substitution failure missing from discovery; check incorrectly succeeds with skipped report
- Applicability: Incident scanners that exclude actual template artifacts
- Diagnostic checks: Compare physical report names with discovered hashes; Reproduce using a dated report about template failure
- Remedy: Classify actual template artifact names and template directories instead of excluding every filename containing template.
- Verification evidence: Each defining temporary-fixture regression failed for the expected gap, then all 24 helper tests passed after minimal fixes; corrected discovery found no additional old reports.
- Limitations: Filename heuristics still require human review of narrative candidates; exclusion is not a finding.
- Sources:
  - [2026-10-05-postmortem-memory-coverage-review.md](/home/example/linux-config/docs/postmortem/2026-10-05-postmortem-memory-coverage-review.md) (SHA-256 `65b00c1d9bc4`; 1 alias(es), all retained in [sources.json](../sources.json)).

## local-immutable-upstream-whitespace-exception

- Status: **verified_workaround**; root-cause confidence: **confirmed**; verification scope: **workaround**.
- Symptoms: staged whitespace fails on exact pinned upstream LICENSE
- Applicability: Frozen imported evidence with intentional retained upstream bytes.
- Diagnostic checks: Verify pin inventory/hash before classifying whitespace.; Run the same check excluding only the proven immutable file.
- Remedy: Preserve exact pinned bytes and document the narrow whitespace exception instead of trimming frozen input.
- Verification evidence: The report identifies the pinned license residue and corrected snapshot/docs link verification; original frozen evidence remained preserved. The immutable Pine incident later passed an attribute-scoped whitespace check with all three staged blobs equal to unchanged working-tree source bytes.
- Limitations: This exception is not permission to skip general whitespace checks or excuse authored whitespace; pin integrity must be established.
- Sources:
  - [2026-10-04-metaprompt-session-scope.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-10-04-metaprompt-session-scope.md) (SHA-256 `ac02deccdb08`; 2 alias(es), all retained in [sources.json](../sources.json)).
  - [2026-10-29-immutable-pine-git-check.md](/home/kevin/coding/jay-tradingview/docs/postmortem/2026-10-29-immutable-pine-git-check.md) (SHA-256 `5798a54c9f06`; registered in [sources.json](../sources.json)).

## local-known-unrelated-vault-baseline

- Status: **unresolved**; root-cause confidence: **confirmed**; verification scope: **none**.
- Symptoms: broad suite fails exact sanitized vault inventory; focused feature tests pass but daily note allowlist disagrees
- Applicability: Repository-wide suites with independently existing vault fixture drift.
- Diagnostic checks: Name the failure and compare actual fixture tree with expected allowlist.; Confirm neither path nor assertion was changed by current task.; Run focused tests separately and retain full suite output.
- Remedy: Preserve unrelated note/expectation during other tasks; reconcile fixture ownership in a separately authorized maintenance change.
- Verification evidence: Multiple full runs reproduce the same inventory failure with otherwise passing task-focused suites.
- Limitations: The broad suite remains red. Do not delete a note merely to clear an unrelated test or report a full green suite from focused checks.
- Sources:
  - [2026-08-17-pytest-module-path.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-08-17-pytest-module-path.md) (SHA-256 `d27a59d19b24`; 2 alias(es), all retained in [sources.json](../sources.json)).
  - [2026-09-27-daily-size-broad-suite-vault-failure.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-09-27-daily-size-broad-suite-vault-failure.md) (SHA-256 `22bb6bcbef55`; 2 alias(es), all retained in [sources.json](../sources.json)).
  - [2026-09-28-concat-regression-vault-inventory-failure.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-09-28-concat-regression-vault-inventory-failure.md) (SHA-256 `53e4b0037eb4`; 2 alias(es), all retained in [sources.json](../sources.json)).
  - [2026-10-03-metaprompt-selection-validation.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-10-03-metaprompt-selection-validation.md) (SHA-256 `21607fa9f53f`; 2 alias(es), all retained in [sources.json](../sources.json)).
  - [2026-10-04-metaprompt-replacement-validation.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-10-04-metaprompt-replacement-validation.md) (SHA-256 `0e80df68a1dd`; 2 alias(es), all retained in [sources.json](../sources.json)).

## local-ledger-missing-source

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: full source coverage succeeds after a registered source is deleted; zero discovered documents but findings remain
- Applicability: Bidirectional source coverage in selected discovery roots
- Diagnostic checks: Remove a registered fixture source and rerun full check; Compare every selected-root ledger alias with discovery
- Remedy: Report missing registered aliases within selected roots; keep targeted checks scoped and read-only search available without originals.
- Verification evidence: Each defining temporary-fixture regression failed for the expected gap, then all 24 helper tests passed after minimal fixes; corrected discovery found no additional old reports.
- Limitations: A targeted check proves only one report. Root overrides intentionally do not check evidence outside those roots.
- Sources:
  - [2026-10-05-postmortem-memory-coverage-review.md](/home/example/linux-config/docs/postmortem/2026-10-05-postmortem-memory-coverage-review.md) (SHA-256 `65b00c1d9bc4`; 1 alias(es), all retained in [sources.json](../sources.json)).

## local-legacy-integrity-baseline

- Status: **unresolved**; root-cause confidence: **confirmed**; verification scope: **none**.
- Symptoms: four legacy SHA256 assertions fail while behavior passes; git status clean and current files match HEAD
- Applicability: Frozen provenance assertions disagreeing with committed package bytes.
- Diagnostic checks: Compare current files and assertions with HEAD.; Run the committed baseline test independently.; Distinguish behavioral preservation from provenance integrity.
- Remedy: Preserve the disputed historical hashes/package during unrelated work; conduct a separate source provenance review before reconciling either side.
- Verification evidence: Committed baseline independently reproduced identical four subtest failures; 12 behavioral tests passed.
- Limitations: Integrity remains unresolved. Matching current files to HEAD does not establish historical lineage.
- Sources:
  - [2026-10-04-metaprompt-run-legacy-integrity-check.md](/home/example/linux-config/docs/postmortem/2026-10-04-metaprompt-run-legacy-integrity-check.md) (SHA-256 `a4e22afc5d3e`; 1 alias(es), all retained in [sources.json](../sources.json)).

## local-media-sample-metadata-preservation

- Status: **verified_workaround**; root-cause confidence: **confirmed**; verification scope: **workaround**.
- Symptoms: trimmed iPhone MOV probe has empty creation_time; source metadata exists but stream-copy sample loses it
- Applicability: Short real-media probes feeding capture-order logic.
- Diagnostic checks: Compare source versus temporary sample container metadata.
- Remedy: Carry the required creation timestamp explicitly when extracting the temporary sample; retain rejection of recognized camera clips without usable capture metadata.
- Verification evidence: Timestamped extraction, short join and full decode all exited 0 with no decode errors.
- Limitations: A sample extraction succeeding does not prove metadata retention. The workaround repairs the probe, not missing real-source evidence.
- Sources:
  - [2026-09-28-concat-sample-metadata-loss.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-09-28-concat-sample-metadata-loss.md) (SHA-256 `8f044d83e65a`; 2 alias(es), all retained in [sources.json](../sources.json)).

## local-push-policy-baseline-contract

- Status: **unresolved**; root-cause confidence: **confirmed**; verification scope: **none**.
- Symptoms: test_push_policy_is_consistent_in_active_workflows fails; commit-dirty lacks exact expected policy sentence
- Applicability: Workflow-wide policy contract tested while implementing unrelated prompt features.
- Diagnostic checks: Read the named failing assertion and committed skill wording.; Confirm current task does not modify that workflow.
- Remedy: Report the exact existing failure and repair policy/test alignment only with separately authorized scope.
- Verification evidence: Two successive benchmark/migration suites attribute the same push-policy failure while all relevant prompt-focused tests pass.
- Limitations: No remedy was implemented in these reports; the finding is an unresolved baseline diagnosis, not a proven wording fix.
- Sources:
  - [2026-10-03-metaprompt-selection-validation.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-10-03-metaprompt-selection-validation.md) (SHA-256 `21607fa9f53f`; 2 alias(es), all retained in [sources.json](../sources.json)).
  - [2026-10-04-metaprompt-replacement-validation.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-10-04-metaprompt-replacement-validation.md) (SHA-256 `0e80df68a1dd`; 2 alias(es), all retained in [sources.json](../sources.json)).
  - [2026-10-05-postmortem-memory-baseline-checks.md](/home/example/linux-config/docs/postmortem/2026-10-05-postmortem-memory-baseline-checks.md) (SHA-256 `0fd87f6f7b04`; 1 alias(es), all retained in [sources.json](../sources.json)).

## local-relative-fps-measurement

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: nominal 30 fps rejects retained average 29.808 fps; fixed 0.1 fps tolerance rejects close timing variation
- Applicability: Comparing nominal source FPS to measured average FPS after download.
- Diagnostic checks: Read actual rational stream rate and relative error.; Keep resolution and materially lower rate regressions.
- Remedy: Allow the demonstrated bounded 1% relative FPS variation while preserving resolution requirements and actual-rate output.
- Verification evidence: Exact case was RED then all 27 tests passed; installed command verified the retained 29.808-fps artifact with audio.
- Limitations: This is a metadata quality comparison, not full artifact integrity proof; materially lower rates remain failures.
- Sources:
  - [2026-09-19-yt-dl-fps-tolerance.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-09-19-yt-dl-fps-tolerance.md) (SHA-256 `4a1cb1922a22`; 2 alias(es), all retained in [sources.json](../sources.json)).

## local-rendered-template-copy-boundaries

- Status: **unresolved**; root-cause confidence: **confirmed**; verification scope: **none**.
- Symptoms: exact-copy result includes appended punctuation or instructions; multiline template variable merges last fact with following instructions
- Applicability: Line-exact benchmark copy rules and reusable multiline templates.
- Diagnostic checks: Render adversarial multiline bindings before freezing.; Use explicit quoted/bracketed boundaries for copied spans.
- Remedy: For future fixtures delimit input spans before exact-match scoring. For the frozen run preserve results and disclose a clearly labeled equal-arm omission sensitivity only.
- Verification evidence: The derivative analyzer implemented the disclosed omission without changing primary results, charges or recommendation.
- Limitations: Primary ambiguity remains frozen; sensitivity is not a corrected observed outcome or evidence that a control lacked task ability.
- Sources:
  - [2026-10-03-metaprompt-selection-validation.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-10-03-metaprompt-selection-validation.md) (SHA-256 `21607fa9f53f`; 2 alias(es), all retained in [sources.json](../sources.json)).

## local-renderer-full-short-contract

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: i3blocks hides artist despite helper full label; screenshot shows short_text selected
- Applicability: Status renderers with distinct full and constrained-width text.
- Diagnostic checks: Inspect helper output and live structured renderer JSON, not only one output line.
- Remedy: Emit the required artist-title label in both full and short fields.
- Verification evidence: Focused RED/GREEN and 37 tests passed; fresh live JSON showed artist-title in both fields with source/installed match.
- Limitations: This preserves content in constrained text; it does not guarantee that arbitrarily long labels fit the bar.
- Sources:
  - [2026-09-24-i3blocks-spotify-artist-hidden.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-09-24-i3blocks-spotify-artist-hidden.md) (SHA-256 `06d36fb8c5c3`; 2 alias(es), all retained in [sources.json](../sources.json)).

## local-stale-preservation-baseline

- Status: **verified_workaround**; root-cause confidence: **confirmed**; verification scope: **workaround**.
- Symptoms: post-push protected-file hash assertion fails after approval wait; config changed by an unidentified intervening writer
- Applicability: Preservation checks across long pauses or concurrent sessions.
- Diagnostic checks: Compare modification timing, current source/live bytes and actual commit path/blob scope.; Refresh baselines immediately before a delivery mutation after a pause.
- Remedy: Preserve current protected content, avoid restoring stale snapshots, and separately verify committed scope and current local state; do not infer writer from changed hashes.
- Verification evidence: Protected configs excluded from commit and unchanged between HEAD and parent; current source/live matched; local/upstream/remote refs matched with zero ahead/behind.
- Limitations: The exact writer was not established. A stale hash warning is not evidence that the delivered commit changed a protected file.
- Sources:
  - [2026-10-04-metaprompt-post-push-verification.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-10-04-metaprompt-post-push-verification.md) (SHA-256 `2cdff05044ae`; 2 alias(es), all retained in [sources.json](../sources.json)).

## local-stream-copy-compatibility-boundary

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: joined video freezes while second audio continues; audio duration exceeds video duration; video packet duration collapses at concat boundary; HEVC decode errors after time-base-only remux
- Applicability: FFmpeg concat demuxer stream copy across mismatched time bases, codec profiles, bit depth, color or rotation.
- Diagnostic checks: Compare all stream properties before copy.; Inspect audio/video durations and boundary packet timestamps.; Decode boundary/end windows and inspect representative frames.
- Remedy: Decode separate inputs, normalize rotation/frame geometry/color, tone-map HDR when needed and encode a consistent output; preserve originals and failed output until accepted.
- Verification evidence: Short boundary sample fully decoded and was visually checked; full replacement duration matched expected within milliseconds; boundary/end windows decoded and frames confirmed the segment switch.
- Limitations: Time-base remux alone still produced codec errors. Re-encoding loses HDR/Dolby Vision metadata; subjective audio cut acceptance remained manual. Window decode is not a full replacement decode.
- Sources:
  - [2026-09-28-logic-1377-stream-copy-freeze.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-09-28-logic-1377-stream-copy-freeze.md) (SHA-256 `d42e44190bf1`; 2 alias(es), all retained in [sources.json](../sources.json)).

## local-ods-view-namespace-preservation

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: generated ODS calculates correctly but real reload reports missing frozen headings; headless conversion discards view metadata; hidden controller cannot establish freeze state; oversized inherited page header/footer clips sheet exports.
- Applicability: Generated ODS edited with ElementTree and recalculated through headless LibreOffice, requiring persistent sheet views and readable PDF previews.
- Diagnostic checks: Compare `settings.xml` with Calc-saved view IDs, positions and short-typed split modes. Retain declarations referenced only inside formula/configuration-name strings. Reload with a real controller and assert freezes before manual freeze calls. Inspect exported pages and header/footer dimensions separately from formula checks.
- Remedy: Explicitly retain `of`/`ooo` prefix declarations used in strings; preserve the valid per-workbook view map after calculation; verify `Hidden=False` in an isolated headless process; define disabled bounded page headers/footers for complete exports.
- Verification evidence: `/usr/bin/python3 scripts/verify_tracker.py --render-dir /tmp/finance-tracker-preview` exited 0: all six controllers reported freezes before manual calls, no formula errors, fixed-expense edits changed runway, and all six complete PDF/PNG previews were visually inspected. Original workbook SHA-256 remained unchanged.
- Limitations: `Hidden=True` behavior was observed in the inspected LibreOffice runtime; do not assume every UNO build behaves identically. ODS settings differ from XLSX pane XML. Preserve unrelated ZIP entries, current user view choices and calculated caches; use an isolated profile without changing global settings.
- Sources:
  - [2026-10-05-tracker-frozen-headings.md](/home/example/Documents/expenses/docs/postmortem/2026-10-05-tracker-frozen-headings.md) (SHA-256 `6a91398f4b50`; 1 alias, retained in [sources.json](../sources.json)).

## ext-xlsx-row-offset-scalar-array

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: inserted rows select the wrong latest balance; scalar array formula assignment becomes text; a missing After reading has a misleading range warning.
- Applicability: XLSX ROW-helper/INDEX lookups and Google-exported scalar array formulas edited through UNO.
- Diagnostic checks: compare actual range start with the helper index; inspect UNO's outer `{=...}` wrapper; compare typed inputs before edits and after fresh reload.
- Remedy: use `latestRow-ROW(firstReferencedCell)+1`; strip only the scalar-array wrapper before Formula assignment; name missing fields explicitly. Preserve original views and input data.
- Verification: expected RED tests became GREEN;25 real-spreadsheet tests passed, separate repaired export had no formula errors, original SHA-256 was unchanged, and all five sheetViews fragments matched. Timestamp export rounding was confined to<4microseconds; other inputs matched exactly.
- Limitations: live Google Sheets reimport remains unverified. The requested chronological-row copy is current-week only. Original strict pacing is historical and superseded for the repaired copy by ext-independent-personal-pacing.
- Source: [2026-10-06-google-sheets-budget-withheld.md](/home/example/coding/codex-usage/docs/postmortem/2026-10-06-google-sheets-budget-withheld.md); reviewed hash/alias in sources.json.

## ext-independent-personal-pacing

- Status: **verified_fix**; confidence: **confirmed**; scope: **code**.
- Symptoms: another person's overage or valid unfinished session hides all personal suggestions.
- Applicability: shared allowance spreadsheets with per-person budgets.
- Diagnostic checks: trace personal pacing to the shared readiness guard; test missing After separately from invalid Before with missing After.
- Remedy: retain strict status separately, calculate personal estimates from valid completed data, cap by nonnegative personal entitlement and actual pool, and label unfinished usage as excluded. Unknown attribution, accounting gaps and invalid values still withhold pacing.
- Verification: RED/GREEN regression and25 tests passed; zero exported formula errors; rendered Today shows positive Pistol suggestions and Dom0.
- Limitations: live import remains unverified; current-week repaired copy only. Actual After must update ongoing usage.
- Source: [2026-10-06-personal-suggestions-blocked-by-other-overage.md](/home/example/coding/codex-usage/docs/postmortem/2026-10-06-personal-suggestions-blocked-by-other-overage.md); reviewed hash in sources.json.

## local-duration-microsecond-conservation

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: Float sums change when a counted interval is partitioned by model.
- Applicability: Working-time reports and display projections using UTC datetime spans.
- Diagnostic checks: Reproduce 0.3 seconds split at 0.1; compare split and unsplit totals and exact exported units.
- Remedy: Aggregate integer elapsed microseconds before converting seconds; expose additive integer fields and keep picker totals on original intervals.
- Verification evidence: Fractional RED→GREEN regressions, native record-byte invariance, full 86-test suite and strict typing passed.
- Limitations: Decimal seconds remain convenience fields; binary float row sums can differ. Human waiting accuracy still depends on evidence.
- Sources: [2026-10-06-model-report-subsecond-conservation.md](/home/example/coding/track-codex-sessions/docs/postmortem/2026-10-06-model-report-subsecond-conservation.md) (SHA-256 `2335855b28b3`).

## local-pending-context-metadata-join

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: Model evidence remains queued when SQLite creates historical timing after rollout scan.
- Applicability: Incremental adapters joining rollout contexts to stable turns supplied by another read-only timing source.
- Diagnostic checks: Fixture rollout context without lifecycle start plus SQLite thread_turns creates a turn with no attached model evidence.
- Remedy: Reconcile pending contexts after metadata refresh and on every scan, using stable session/turn IDs and idempotent timestamp evidence.
- Verification evidence: Actual SQLite fixture import/reimport passed; database bytes unchanged; full 86-test suite passed.
- Limitations: Missing or unresolvable source IDs remain Unknown; never use SQLite current settings to infer history.
- Sources: [2026-10-06-model-report-subsecond-conservation.md](/home/example/coding/track-codex-sessions/docs/postmortem/2026-10-06-model-report-subsecond-conservation.md) (SHA-256 `2335855b28b3`).

## local-uv-source-tool-reinstall

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: uv tool install --force reinstalls a cached local wheel after source-only edits under the same package version.
- Applicability: Updating a uv-installed local tool whose metadata/version stays unchanged.
- Diagnostic checks: Compare installed source/module behavior against local files; inspect uv reinstall/refresh flags.
- Remedy: Use --reinstall-package for the local tool, then verify the installed entry point and exact deployable source set.
- Verification evidence: Isolated real-uv repeated setup test RED→GREEN; real setup rebuilt package, models help and v2 schema passed, 14 installed source modules matched.
- Limitations: Cache behavior is uv-version dependent; successful package installation does not prove service backfill or live heartbeat health.
- Sources: [2026-10-06-model-report-install-cache.md](/home/example/coding/track-codex-sessions/docs/postmortem/2026-10-06-model-report-install-cache.md) (SHA-256 `fd015e631db0`).

## local-history-journal-observer-hot-path

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: Embedding 268k quota snapshots grows timing ledger to 84.6 MB and burdens observer cadence.; Timing ledger read takes 4.01 seconds with stale-heartbeat and sampling-gap risk.
- Applicability: Observers repeatedly loading/saving timing state while accumulating large append-only historical telemetry.
- Diagnostic checks: Measure real history count and ledger bytes plus read, incremental scan and serialization latency.; Verify installed cadence with multiple heartbeat samples after source tests; audit migration loss and duplicates.
- Remedy: Separate validated append-only history into a journal with cached deduplication and keep history off the hot timing-ledger path. Validate legacy migration, restart, corruption refusal and cached restore behavior.
- Verification evidence: 114 tests, mypy 16 modules, Ruff/build and 60 smoke checks passed. Installed 16 modules matched; journal retained 268,207 old observations plus 6 new, 0 lost/duplicates. Steady scan .691886s and serialization .580391s; 10 heartbeat samples showed 5 distinct, maximum age 2.129663s, no live diagnostic.
- Limitations: Runtime evidence covers the measured installed workload; it does not guarantee all future load. Timing ledger remains 37.7 MB; quota is account-wide and burn comparisons remain uncertain.
- Sources:
  - [2026-10-06-burn-ledger-observation-latency.md](/home/example/coding/track-codex-sessions/docs/postmortem/2026-10-06-burn-ledger-observation-latency.md) (SHA-256 `5ff8ecec867b`; 1 alias retained in [sources.json](../sources.json)).

## local-terminal-report-readable-projection

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: Burn report prints dense unaligned rows, raw epoch resets and quality flags; model mix is hard to scan.
- Applicability: Human terminal reports backed by structured accounting or diagnostic exports.
- Diagnostic checks: Inspect actual rendered output at normal and narrow widths. Distinguish display hierarchy defects from accounting defects; inspect color-free and piped output.
- Remedy: Project the same report data into a responsive summary with aligned model rows, human dates/durations, visible exclusions and progressive technical details. Keep monochrome distinction and an ASCII fallback; separate parallel streams from reset runs.
- Verification evidence: 126 tests, mypy across 16 modules, Ruff/build and 72 smoke checks passed; actual 80-column PTY inspected; installed 40-column ASCII and NO_COLOR checks passed, installed 16 modules matched source and service health was fresh.
- Limitations: Emoji width depends on terminal/font support. Runtime checks prove presentation behavior, not user aesthetic acceptance or quota-rate accuracy.
- Sources:
  - [2026-10-06-burn-terminal-readability.md](/home/example/coding/track-codex-sessions/docs/postmortem/2026-10-06-burn-terminal-readability.md) (SHA-256 `74fdcb77a95a`; 1 alias, retained in [sources.json](../sources.json)).

## local-backup-best-effort-vanished

- Symptoms: Live home backup exhausts rsync code-24 retries during LevelDB rotation
- Applicability: Opt-in live filesystem backups whose users accept disappearing source files.
- Diagnostic checks: Distinguish rsync vanished-source exit 24 from partial-transfer exit 23. Exercise both progress and direct-copy paths and verify final publication.
- Remedy: Accept live rsync exit 24 after one pass; preserve warning diagnostics and verify the copied inventory before publication. Retain fatal errors and offline strictness.
- Verification evidence: Two defining tests observed RED; all 58 backup tests passed, including fixture publication with injected code 24, warning checksums and tamper rejection. refresh-config succeeded and installed script bytes matched.
- Limitations: Runtime evidence covers installation; no complete machine backup or restored boot was performed. Live application data remains nonatomic.
- Sources:
  - [2026-10-07-backup-vanished-files.md](/home/example/linux-config/docs/postmortem/2026-10-07-backup-vanished-files.md) (SHA-256 `bef0db3a9152`; 1 alias).

## local-xlsx-owned-inputs-and-expiry

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: preservation checks count newly authored helper formulas as altered user input; exported exact deadline creates a tiny positive duration and enormous pacing; an opening-row AND evaluates an invalid prior-row INDEX.
- Applicability: formula-driven XLSX migrations preserving saved raw values and user formulas, with datetime-based pacing.
- Diagnostic checks: compare declared input ownership against expanded used-area snapshots; exercise opening-row and exact-deadline behavior after XLSX export/reload; verify consistent numerator/denominator final-day durations.
- Remedy: snapshot declared input columns, retain their formulas, reject helper collisions, and restrict export tolerance to timestamps. Guard INDEX with IF before eager logical evaluation. Treat positive residue under1e-9 days as expired, while keeping raw positive duration elsewhere for consistent proration.
- Verification evidence: all47 local unittest checks passed; builder export/reload found zero formula errors and preserved saved session inputs/formulas and original workbook hashes.
- Limitations: local LibreOffice evidence does not establish Google Sheets import. The sub0.1ms cutoff is conservative for the inspected serial rounding; it does not change stored observations. Host sandbox startup remains unresolved.
- Source: [History migration input-preservation guard](/home/example/coding/codex-usage/docs/postmortem/2026-10-07-history-input-preservation-guard.md) (SHA-256 `366444a5cf50`; reviewed alias in [sources.json](../sources.json)).

## local-sheets-scalar-latest-observation

- Status: **verified_fix**; confidence: **confirmed**; verification scope: **runtime** (local repaired export/reload).
- Symptoms: Google import selects the first completed row or zero, leaving personal shares correct but shared balances wrong and pacing withheld; a snapshot guard can reject its own normalized clock reference.
- Applicability: spreadsheet history with numeric completed-row helpers and cycle-based latest-reading selection.
- Diagnostic checks: inspect actual imported cached results before another engine recalculates; compare selected rows, shared balance and reconciliation separately from personal shares; check effective clock and normalized formula spelling independently.
- Remedy: use native scalar MAXIFS rather than implicit array arithmetic inside LOOKUP; retain explicit reconciliation on formula failure. Repair a separate snapshot and verify owned inputs, Events, reset evidence, allocation snapshots, Setup and source hash. Refuse custom display content, allowing only equivalent known simple clock references. Show effective clock and exact future-Finished warning while retaining validation.
- Verification: actual Google export cached rows7/0 and shared84/100; repaired local export/reload restored10/11 and51/91, preserved owned inputs/source hash and had zero formula errors. All51 local tests passed; normal/future warning renders were inspected.
- Limitations: native repaired Google reimport/shared editing remain pending; local checks do not establish live activation. Account timezone text does not set application clock. A downloaded snapshot excludes later online edits. No live sheet was written.
- Source: [Imported history pacing incident](/home/example/coding/codex-usage/docs/postmortem/2026-10-07-imported-history-pacing-blank.md) (SHA-256 `4edb2f5d8d82`; reviewed alias in [sources.json](../sources.json)).

## local-workbook-owned-row-formula-loss

- Status: **verified_fix**; confidence: **confirmed**; verification scope: **runtime** (local repair/export/reload).
- Symptoms: completed row shows Used3 but blank Check, counted0/blocking1 and unchanged allowance; older pasted row formulas differ from prepared calculations; migration tests depend on a mutable Drive download.
- Applicability: history workbooks where owned Check formulas govern counted usage; authoritative row order applies only under an explicit user instruction.
- Diagnostics: inspect native cached Check, counted-row/points and blocker values separately from displayed Used; compare owned formulas with prepared rows; establish chronology contract without changing dates or legacy cutoffs; use immutable test sources.
- Remedy: share Used/Check formula generators between fresh builds and snapshot repairs, restore only owned columns, and verify entered formulas/values, Events, reset evidence, allocations, Setup and source hash. Fill declared input columns rather than whole-row pastes. Under explicit row-order authority, remove cross-row time blockers while retaining same-row, future-clock, balance and reset validation. Pin migration fixtures independently of user downloads.
- Verification: actual six-session Google cache reproduced missingJ12/olderG12 exclusion; defining tests failed then passed. Separate repaired export/reload preserved inputs/source, latest10/12 and shared51/88, remaining63.67/24.33 and zero formula errors. All53 local tests passed.
- Limitations: native repaired Google reimport/shared editing remain pending. Explicit row-order authority is task-specific, not a general workaround for ambiguous overlap. Future-clock validation remains; repair is not automatic live restoration. No live sheet or source download was edited.
- Source: [New session formula-loss incident](/home/example/coding/codex-usage/docs/postmortem/2026-10-07-new-session-check-formula-missing.md) (SHA-256 `35b84027c35f`; reviewed alias in [sources.json](../sources.json)).

## local-native-sheet-clock-vs-import-engine

- Status: verified_fix
- Confidence: confirmed
- Verification scope: runtime
- Symptoms: Native sheet has reconciled balances but blank pacing and a clock hours behind the account timezone; LibreOffice reload turns valid Google cached MAXIFS results into unknown-function error525
- Applicability: Cross-application spreadsheet diagnosis with time-dependent eligibility and native exported formula caches.
- Diagnostics: Read native cached row checks, shared balance, reconciliation, effective clock and future-time count before another engine recalculates.; Compare the sheet clock with the account timezone and confirm any as-of override is blank.; Distinguish native application behavior from imported function parsing failures in the verification engine.
- Remedy: Correct application timezone/recalculation settings; a timezone text label cannot set the clock. For a local probe of Google bare MAXIFS imports, reparse the same function name through Calc with every argument unchanged before comparing clocks. Preserve source hash, inputs and accounting guards; do not create another formula repair when native cached accounting is valid.
- Verification: Native caches showed shared86, remaining61.67/24.33, Reconciled and two future finishes at09:42. After local function-name reparsing, the09:42:38 guard reproduced; changing only effective clock to12:42:38 restored daily9.50/3.75 and rest-of-today4.47/1.76 with balances/input values/source hash unchanged and zero formula errors.
- Limitations: The configured Google timezone was inferred from a three-hour clock difference, not read directly. Actual shared-sheet setting activation remains pending. Local Calc function reparsing is a verification adapter and does not prove an import defect in Google.
- Source: [Sheet clock incident](/home/example/coding/codex-usage/docs/postmortem/2026-10-07-sheet-clock-behind-toronto.md) (SHA-256 `ac8154fdd3d4`; reviewed alias in [sources.json](../sources.json)).

## local-dust-directory-apparent-accounting

- Status: **verified_workaround**; confidence **confirmed**; scope **runtime**.
- Symptom/applicability: Dust v1.2.6 logical totals exceed GNU du 9.4 apparent totals on Linux fixtures.
- Diagnostics: Compare allocated separately; inspect fixture directory st_size and hardlinks.
- Remedy: Document backend semantics. Dust includes directory st_size and logical hardlink names; GNU du --apparent-size --count-links omits directory metadata.
- Verification: Three 4096-byte fixture directories exactly explain a 12,288-byte logical delta; allocated totals match.
- Limits: Fixture evidence only; no atomic snapshot or upgrade guarantee.
- Source: [accounting investigation](../../../../docs/postmortem/2026-10-08-directory-sizes-accounting.md).

## local-backup-vm-stage-sidecars

- Status: **verified_fix**; confidence: **confirmed**; verification scope: **code**.
- Symptoms: disposable VM tools disk stages the backup entrypoint without its required adjacent helpers.
- Applicability: recovery launchers packaging scripts with sidecar dependencies.
- Diagnostics: inspect actual staging output against runtime imports before guest launch.
- Remedy: copy both progress and home-sync helpers beside the entrypoint; exercise real staging while mocking only external image creation.
- Verification: missing-sidecar regression observed RED, then 4 VM tests and all 67 backup tests passed.
- Limitations: guest boot and Secure Boot remain unverified.
- Source: [VM sidecar staging gap](../../../../docs/postmortem/2026-10-08-backup-vm-sidecar-staging.md).

## local-offline-apt-signed-optional-indexes

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: Native APT update requests include optional binary-all indexes absent from signed Ubuntu Release metadata; strict offline import refuses them.
- Applicability: Offline package request/bundle workflows using actual APT serialization and authenticated official repository metadata.
- Diagnostic checks: Serialize native update requests rather than only handwritten fixtures. Verify same-suite InRelease with gpgv, then compare every index with its signed SHA256 inventory.
- Remedy: Normalize requests before fetching against authenticated metadata; remove only specifically optional unpublished binary-all Packages variants. Refuse every other unadvertised index and preserve package/hash verification.
- Verification evidence: Defining RED followed by20 package tests; independent native18-row plucky/security request becomes10 authenticated rows after current gpgv verification.
- Limitations: This establishes request normalization with real metadata and synthetic package/media flows, not a complete restored guest GNOME install. Repository availability must be checked freshly without changing releases or weakening authentication.
- Source: [Graphical VPS rehearsal](/home/example/coding/example-client-app/docs/postmortem/2026-10-09-graphical-vps-rehearsal.md) (SHA-256 `0371a96f2aee`; reviewed alias in [sources.json](../sources.json)).

## local-audio-fixture-marker-ordering

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: A child logs synthesis end before clip end despite waiting for the clip-ended marker; notification ordering assertions intermittently fail.
- Applicability: Concurrent subprocess fixtures publishing a completion marker before its observable log event.
- Diagnostic checks: Inspect marker/log order; inject a bounded scheduling gap after marker publication and reproduce the exact assertion.
- Remedy: Log completion before publishing the marker; preserve the behavior assertions.
- Verification evidence: A 50ms injected gap failed the existing assertion before correction and passed afterward; all 67 focused notification/speech tests passed.
- Limitations: Fixture code evidence does not prove hardware timing or live Codex activation. The separately reviewed default-sandbox workaround remains necessary.
- Source: [queued-question task verification incident](/home/example/linux-config/docs/postmortem/2026-10-09-queued-question-sandbox-startup.md).

## local-tmux-history-mouse-ownership

- Status: verified_workaround
- Confidence: confirmed
- Verification scope: runtime
- Symptoms: Dragging in tmux highlights text without moving history like a Kitty scrollbar; Application mouse ownership prevents ordinary wheel from entering tmux history; Early pane output discarded at the default 2000-row history limit
- Applicability: tmux3.4 in Kitty; pane-owned history versus terminal-native scrollbar and mouse-aware applications.
- Diagnostics: Inspect installed version, effective mouse bindings, pane mouse_any_flag and history-limit.; Use a real attached PTY or isolated graphical display and numbered history; distinguish text drag, edge drag, ordinary wheel and modified wheel.; Confirm newly rendered earlier record numbers rather than matching text already visible before the event.
- Remedy: Preserve ordinary application wheel/selection; explicitly bind Alt+wheel to copy-mode history up/down and retain 50000 rows for new panes. tmux3.4 has no native pane scrollbar; native support first appears in3.6.
- Verification: Confirmed RED for absent app Alt-wheel override and lost earliest record, then six emacs/vi PTY tests passed. Installed Kitty on isolated Xvfb showed earlier numbered history, downward exit and INPUT hello in both shell and mouse-aware fixtures; text and edge dragging selected at scroll position0.
- Limitations: This is supported history browsing, not draggable scrollbar parity. Existing pane limits and discarded history remain; app document history is separate. Isolated graphical evidence does not prove physical shared-desktop/imwheel routing. External xclip unchanged/not retested.
- Source: [tmux scrolling diagnosis](../../../../docs/postmortem/2026-10-13-tmux-scrolling.md) (SHA-256 `8a1c8ba042b176a7612ebe0b94a68c6e1c912130bd3a9b11d10b1ae660574484`).

## local-tmux-released-selection-copy-ux

- Status: verified_fix
- Confidence: confirmed
- Verification scope: runtime
- Symptoms: Shift-wheel does not browse tmux history; Mouse release cancels the blue selection before keyboard copying; Ctrl-Shift-C copies no tmux text or repeat copy leaves another app clipboard value unchanged
- Applicability: Kitty0.49.2/tmux3.4 local terminal scroll/select/copy, including tmux under fish.
- Diagnostics: Use Shift SGR68/69 events and observe release-persistent selection in both key modes.; Verify real X11 clipboard text after release, then replace clipboard data and repeat copy. A buffer or unchanged clipboard alone is insufficient.; Compare the replacement Kitty key mapping fallback flags with the default; inspect actual terminal foreground group if process list is empty.; A transient copy message can suppress subsequent clipboard output even while new tmux buffers are created.
- Remedy: Bind Shift-wheel to pane history, MouseDragEnd to stop-selection, an explicit copy key to copy-selection-no-clear and Escape to cancel. Route Ctrl-Shift-C through a no-UI Kitty adapter that prefers native selection, otherwise resolves the tty foreground group and forwards a dedicated tmux key. Preserve shifted/ASCII fallback and use nonblocking pane status feedback.
- Verification: Defining RED covered Shift/release/OSC52 gaps. Fourteen PTY tests pass including second clipboard output and no-selection input. Actual Kitty/XTest copies exact released shell/app selections, restores selected text after clipboard reseeding, preserves viewport and returns via Escape. Native raw fish Kitty and fish-launched tmux copy checks pass. Independent review finds no important issue.
- Limitations: Isolated graphical display evidence, not physical desktop/imwheel acceptance. tmux3.4 native scrollbar remains absent; prior discarded history remains. Adapter detects local foreground tmux, not arbitrary remote SSH applications.
- Source: [tmux scroll/copy UX](../../../../docs/postmortem/2026-10-13-tmux-scroll-copy-ux.md) (SHA-256 `07ca32cdf9a4f8d1d57f456abe187a2e66f5b8d87640ac592d39fd2354cc88c6`).

## local-tmux-foreground-group-members

- Status: verified_fix
- Confidence: confirmed
- Verification scope: runtime
- Symptoms: Ctrl+Shift+C does not copy released tmux selection when launched with fish -c tmux-attach, despite active mapping and clipboard permission.
- Applicability: Kitty0.49.2 local tmux3.4 sharing a tty foreground process group with a noninteractive fish launcher.
- Diagnostics: Inspect live tty foreground group leader and all group members; a fish leader does not exclude tmux ownership.; Reproduce matching launch nesting and verify actual clipboard after release and after replacing clipboard contents.; Relative custom kitten names resolve via Kitty config directory, even when another kitty.conf is loaded; use an explicit source path for predeployment tests.
- Remedy: Keep direct tcgetpgrp/cmdline lookup for empty process-map cases and also inspect Kitty foreground_processes member commands for tmux. Preserve native-selection priority and shifted/ASCII key fallback.
- Verification: Fish-wrapper GUI and routing test fail before correction; 26 final focused tests pass. Installed emacs shell and vi app GUI checks restore exact multi-screen wrapped selection after clipboard reseeding. Live fake-target routing detects tmux in both original fish-owned groups without sending production keys.
- Limitations: Local foreground tmux only; arbitrary SSH nesting is outside this adapter. Native Kitty selection deliberately takes priority. Isolated Xvfb evidence does not establish physical desktop acceptance.
- Source: [tmux drag/copy investigation](../../../../docs/postmortem/2026-10-19-tmux-drag-scroll-copy.md) (SHA-256 `43c89ef5553cf9396553b3430993099a6cf10cd3e7725cfdd563e01554417949`).

## local-tmux-edge-release-timer

- Status: verified_workaround
- Confidence: confirmed
- Verification scope: runtime
- Symptoms: Held top-edge selection scrolls multiple screens but viewport continues scrolling after mouse release even when selection_active is0.
- Applicability: tmux3.4 release callback validity ordering; normal text panes in emacs and vi copy modes.
- Diagnostics: Hold first text-row drag stationary, release, sample scroll_position for several 50ms ticks; short selections or wheel-only tests miss the defect.; Version-matched source: server-client invokes drag release before m.valid1; cmd_mouse_pane rejects invalid event so timer cancellation is skipped.; Test tiny panes separately: with one or two text rows there is no interior position for cursor parking.
- Remedy: In existing MouseDragEnd bindings freeze selection first, then move copy cursor one row inward only when at an edge and pane_height>2. The next timer tick stops rearming without changing frozen selected text. Preserve original tiny-pane behavior; require at least three rows for workaround.
- Verification: All four pre-fix top/bottom edge tests fail for post-release drift; tiny guard tests fail before guard. Final26 focused tests pass. Actual installed Kitty/Xvfb held drag grows60/65rows; viewport stable after release and repeated copy; exact logical wrapped clipboard text, reseeding, app forwarding, native copy and Escape/live input verified.
- Limitations: Supported-command workaround, not upstream binary repair. Tiny-pane timer limitation remains; requires at least three text rows. No physical shared-desktop acceptance from isolated XTest.
- Source: [tmux drag/copy investigation](../../../../docs/postmortem/2026-10-19-tmux-drag-scroll-copy.md) (SHA-256 `43c89ef5553cf9396553b3430993099a6cf10cd3e7725cfdd563e01554417949`).

## local-gtk3-settled-layout-redraw

- Status: verified_fix
- Confidence: confirmed
- Verification scope: runtime
- Symptoms: A GTK3/X11 video widget draws infrequently even when video sink counters advance.
- Applicability: A frame-clock callback calls Gtk.Layout.move with unchanged positions for visible cards.
- Diagnostics: Count settled child moves and video widget draw callbacks separately from sink buffers. Compare the same clip and layout at equivalent elapsed intervals.
- Remedy: Apply card geometry during the slide and once at its final position. Leave settled geometry alone until the next change.
- Verification: A defining Xvfb test observed excess moves before and passed after. A paired mixed workload went from 120 to zero settled moves and from 79 to 163 widget draws in seven seconds. Installed desktop playback reached the first transition and released all pipelines.
- Limitations: Widget draws can reuse buffers. The measurements do not prove unique displayed frames or smoke acceptance for the originally reported clip.
- Source: [screensaver settled layout investigation](../../../../docs/postmortem/2026-11-17-screensaver-settled-layout-stutter.md).

## local-gtk3-mixed-card-presentation

- Status: verified_workaround
- Confidence: confirmed
- Verification scope: runtime
- Symptoms: GTK3/X11 gtksink video appears black beside photo widgets while playback timestamps advance.
- Applicability: The media screensaver's Gtk.Layout with gtksink and Gtk.DrawingArea siblings on the inspected X11 desktop.
- Diagnostics: Reproduce with distinct solid-color photos/video; synchronize GDK and sample the actual screen through a separate Xlib connection before any GDK screenshot. GDK parent/child captures can omit native children or change presentation. Check pixels after movement/resizing and check neighboring photos too.
- Remedy: Disable GTK double buffering only on the video widget before mapping. Native-window forcing alone was insufficient. Retain a direct-screen regression; re-evaluate this legacy setter during a renderer upgrade.
- Verification: Direct screen video was black before the workaround; afterward red video and green neighbors remained visible before/after resizing and movement. All57 screensaver tests passed. Source and installed synthetic checks passed on the actual three-output desktop and released all playback pipelines.
- Limitations: Deprecated GTK3 API with potential flicker, stacking and performance costs; X11-specific workaround, not an upstream repair. The exact partial mask in the user's photograph and prolonged full-resolution smoothness remain unconfirmed.
- Source: [screensaver launch investigation](../../../../docs/postmortem/2026-10-20-screensaver-launch-black-box.md).

## local-tmux-38-edge-drag-compatibility

- Status: unresolved
- Confidence: supported
- Verification scope: runtime
- Symptoms: Existing stationary top-edge and bottom-edge selection checks time out on tmux 3.8 in both emacs and vi modes.
- Applicability: This repository's tmux selection configuration and PTY regression fixtures when preparing a versioned tmux 3.8 upgrade from 3.4.
- Diagnostics: Run combined preview and scrolling suite on each version using PATH; use unique disposable sockets. Separately exercise native scrollbar SGR drag in shell and mouse-aware application fixtures; compare production session identities.
- Remedy: Keep the production 3.4 server and clients unchanged; use the versioned 3.8 binary only for isolated scrollbar previews until edge-selection compatibility is investigated.
- Verification: Combined suite passes 24/24 on 3.4 and 20/24 on 3.8. Native scrollbar drag passes independently in both shell and app fixtures; six original session identities/window counts and server PID remain unchanged.
- Limitations: Root cause of edge-selection differences unresolved; no physical desktop acceptance or production migration. Successful scrollbar drag is not full selection-workflow compatibility.
- Source: [school-2 scrollbar preparation](../../../../docs/postmortem/2026-10-22-school-2-scrollbar-preparation.md) (SHA-256 `da97cda60650610bed5f0eff10cf92242e2d05ff708d246ad217f2bc1c0f5a23`).

## local-kitty-preview-inherited-path

- Status: verified_fix
- Confidence: confirmed
- Verification scope: runtime
- Symptoms: Kitty rejects map --allow-fallback=shifted,ascii and ignores scrollbar config keys; isolated tmux preview shows TPM returned 1.
- Applicability: Host with modern ~/.local/bin/kitty 0.49.2 plus legacy /usr/bin/kitty 0.32.2; versioned tmux 3.8 preview with inherited system PATH.
- Diagnostics: Compare exact Kitty binaries and parse the same live config with accumulate_bad_lines. Run the real graphical helper under PATH=/usr/bin:/bin; inspect visible history and exact live input, not only PTY tests.
- Remedy: Prefer the installed user-local Kitty executable and prepend the selected versioned tmux directory to preview child PATH so plugins use matching clients. Preserve required modern mappings.
- Verification: Legacy parser reproduced line-30 error; modern parser reported zero bad lines. Both defining launcher assertions failed before fixes and passed afterward. Actual isolated GUI under system PATH displayed history, scrollbar and INPUT hello; helper exited 0 and installed bytes matched source.
- Limitations: User-local Kitty fallback elsewhere still requires a compatible PATH binary. Isolated GUI checks do not establish physical desktop acceptance or resolve four pre-existing 3.8 edge-selection failures.
- Source: [school-2 scrollbar preparation](../../../../docs/postmortem/2026-10-22-school-2-scrollbar-preparation.md) (SHA-256 `da97cda60650610bed5f0eff10cf92242e2d05ff708d246ad217f2bc1c0f5a23`).

## local-work-scope-reconciliation

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: Matched allowance hours differ slightly from model totals; reasoning rows can differ by a displayed second from their model.
- Applicability: Reports combining observation-matched consumption and full recorded model work.
- Diagnostic checks: Compare exact integer microseconds in one frozen report. Combine reset cohorts only within one plan/bucket stream; parallel streams can overlap. Inspect per-row whole-second truncation. Sanitize absolute machine-home paths in public evidence documents before staging.
- Remedy: Quantify matched versus all work and outside-window time for one stream; warn against adding parallel streams. Explain fractional seconds without replacing the consumption denominator or changing exact exports. Repeat the full total in bold cyan beside model rows and bold the combined matched summary.
- Verification evidence: Five intentional RED assertions; 183 focused tests, mypy and Ruff passed. Actual source and installed normal, 32-column ASCII and details reports exited 0, with installed/source renderer byte equality. Frozen unmatched work: 6.937s. Full run incomplete after 207 passes and an executor warning; bounded FX diagnostic reproduced teardown stall; fresh final overview 26 passed. Follow-up emphasis passed 55 tests, mypy/Ruff and installed ANSI/plain/details checks.
- Limitations: Live durations grow, displayed sums can differ through truncation, full suite incomplete from async teardown stall; account-wide rates do not establish individual-model quota cost.
- Source: [2026-10-22-consumption-hours-reconciliation.md](/home/kevin/coding/track-codex-sessions/docs/postmortem/2026-10-22-consumption-hours-reconciliation.md) (SHA-256 `c0279cb6c07d`; registered in sources.json).

## local-concat-preview-display-timing

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: A 60fps segment preview shows the previous clip because joined video timestamps start after zero; anamorphic footage is squeezed after fitting coded dimensions and discarding SAR.
- Applicability: FFmpeg normalized-segment joins with output start-frame previews and square-pixel landscape output.
- Diagnostic checks: Probe output video start_time and frame timestamps. Use distinct colors per segment at 60fps and non-square-SAR source pixel assertions. Dimensions alone do not prove preview identity or correct display aspect.
- Remedy: Seek at cumulative normalized-segment durations plus actual output video start_time in absolute timestamp mode; normalize source display aspect before final square-pixel fitting.
- Verification evidence: Both defining cases failed RED, then all 14 focused checks passed; short actual MOV/MP4 output decoded and yielded distinct upright start previews.
- Limitations: Only segment starts are sampled. Black/blurred frames and later rotations remain inconclusive. Audio/remux changes require rerunning timing regressions.
- Source: [concat preview timing/aspect report](../../../../docs/postmortem/2026-10-28-concat-preview-timing-aspect.md); exact reviewed hash and alias are in [sources.json](../sources.json).

## local-concat-resume-publication-intent

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: A resumable job refuses its own valid cache clip after interruption following rename, or its own review folder after interruption following mkdir.
- Applicability: Local resumable media jobs with manifest-bound identity and ownership.
- Diagnostic checks: Inject interruption immediately after each filesystem publication, then rerun the actual CLI and assert reuse, unchanged completed media, and foreign-data refusal.
- Remedy: Persist validated completed-clip identity and generated-directory ownership intent before publication/mkdir. Hold an exclusive job lock.
- Verification evidence: Both exact fault cases failed RED before the ordering fixes; all19focusedtests passed afterward and independent review verified the source ordering.
- Limitations: This does not prove power-loss/fsync durability or fullrender completion. Source/settings/cache mismatches remain refusals.
- Source: [concat preview/recovery report](../../../../docs/postmortem/2026-10-28-concat-preview-timing-aspect.md); reviewed hash/alias retained in [sources.json](../sources.json).

## local-immutable-input-index-renormalization

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: Staged whitespace checks reject retained source whitespace and Git warns CRLF inputs will be normalized. Ordinary restaging after -text still leaves normalized index bytes different from immutable working files.
- Applicability: Immutable imported inputs whose Git index was already normalized before path-specific text attributes were disabled.
- Diagnostic checks: Inspect git check-attr text whitespace and git ls-files --eol for the exact immutable paths. Compare each staged blob byte-for-byte with the established unchanged source baseline; a passing whitespace check alone does not prove byte preservation.
- Remedy: Set -text and -whitespace only for established immutable input paths; after changing attributes, explicitly git add --renormalize those paths. Verify exact staged/source bytes and rerun the staged whitespace check.
- Verification evidence: The initial staged check exited 2 on three immutable Pine inputs. Ordinary restaging failed the byte assertion; EOL inspection exposed stale normalized index entries. Explicit renormalization then passed exact staged/source equality for all three files and staged whitespace check exit 0 without editing source bytes.
- Limitations: Keep whitespace checks on authored code. Renormalization changes index entries, so scope it to intended immutable paths and verify the baseline. Evidence covers Git representation, not application behavior or upstream provenance.
- Source: [2026-10-29-immutable-pine-git-check.md](/home/kevin/coding/jay-tradingview/docs/postmortem/2026-10-29-immutable-pine-git-check.md) (SHA-256 `5798a54c9f06b6f2a3342987fd53cd0897ddf1966eb9fedfa0e7b9185c13b077`; registered in [sources.json](../sources.json)).

## local-market-quote-unit-formatting

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: A shared USD currency formatter mislabels USDT-quoted crypto fills, account balances, costs and trade P&L
- Applicability: Financial research interfaces displaying instruments with different quote units through shared monetary components.
- Diagnostic checks: Determine the actual supported instrument quote unit from source identity and saved accounting metadata before formatting.; Test crypto and stock cases across fills, costs, equity, open positions and P&L; inspect the active rendered workspace.; Keep saved numerical values and immutable experiment artifacts unchanged while checking label corrections.
- Remedy: Pass instrument identity or its explicit quote unit through shared monetary views. Use symbol-aware formatting that labels USDT amounts explicitly and retains USD formatting for USD instruments; never imply conversion or a dollar peg.
- Verification evidence: Five crypto formatter assertions failed while two USD assertions passed before the correction; all7 then passed. The full372-test suite, typecheck and build passed. Active BTCUSDT and SPY research views at390px showed correct USDT/USD prices, costs and equity without horizontal overflow; the244-attempt/training144/final0 audit stayed unchanged.
- Limitations: Verified for the four declared research symbols only. This is a display-unit repair; it does not change financial math, establish currency conversion or guarantee a stablecoin peg.
- Source: [2026-10-30-research-quote-units.md](/home/kevin/coding/jay-tradingview/docs/postmortem/2026-10-30-research-quote-units.md) (SHA-256 `517003f748db48794ae2f47b5e78a65a1bf7c8deb0ee9657855a1bf0f85852b6`).

## local-pmo-utc-calendar-labels

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: UTC-selected chart day ticks show the preceding calendar date when formatted in Toronto browser time.
- Applicability: Price/PMO Lightweight Charts using UTC time weighting with browser-local tick formatters.
- Diagnostic checks: Exercise actual chart option formatters and caption with a non-UTC Intl default at UTC midnight, month/year boundaries and DST dates. Verify candle and annotation epochs remain unchanged.
- Remedy: Use UTC consistently for price/PMO tick, crosshair and selected-bar caption formatting and label UTC explicitly; do not shift input epochs to repair a display mismatch.
- Verification evidence: Actual formatter regression first received Oct 28 instead of Oct 29, then passed after UTC formatting. Full 44-file/441-test suite and typecheck/build passed; independent reviewer reran defining tests and typecheck/compilation.
- Limitations: Browser pixels, reference chart timezone, sparse Pine connectors and numerical TradingView parity remain unverified. Separate equity chart formatting is outside scope.
- Source: [PMO display parity](/home/kevin/coding/jay-tradingview/docs/postmortem/2026-10-30-pmo-display-parity.md) (SHA-256 `8d8cf4b411fbe4c1040c148ef6cbbd30126c2240fabb59edb61d54b9fbf7a0cd`; registered in [sources.json](../sources.json)).

## local-pine-color-alpha-precedence

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: A Pine secondary divergence color at 40% opacity is dimmed to 34% by an additional canvas alpha multiplier.
- Applicability: Pine v4-derived marker rendering with explicit eight-digit RGBA colors and an additional default plot opacity.
- Diagnostic checks: Check official Pine color transparency precedence instead of assuming transp multiplies explicit alpha. Generate actual engine markers and inspect canvas fill color plus globalAlpha in the real primitive draw path.
- Remedy: Let explicit marker color alpha override the canvas default alpha; preserve 85% primary-dot and 50% buy/sell opacity.
- Verification evidence: Real calculatePmo-to-PmoOverlay regression observed alpha 0.85 instead of 1 on #3fff0066 before the change, then passed. Full 441 tests and typecheck/build passed; independent evidence review confirmed official Pine v4 color semantics.
- Limitations: This fixes opacity only, not marker size, saved colors, missing events or Pine sparse-line geometry; no numerical/export or browser-pixel parity is established.
- Source: [PMO display parity](/home/kevin/coding/jay-tradingview/docs/postmortem/2026-10-30-pmo-display-parity.md) (SHA-256 `8d8cf4b411fbe4c1040c148ef6cbbd30126c2240fabb59edb61d54b9fbf7a0cd`; registered in [sources.json](../sources.json)).

## local-i3-keybinding-execution-path

- Status: **verified_fix**; confidence: **supported**; scope: **runtime**.
- Symptoms: An inline i3 screenshot binding launches maim without its filename, although IPC invocation succeeds.
- Applicability: i3 bindings containing nested shell quoting and clipboard commands.
- Diagnostics: Trigger actual key press/release; inspect launched arguments, the saved file and clipboard bytes. Compare with IPC and direct shell execution.
- Remedy: Move capture/copy logic into a shared executable and bind i3 to a simple helper invocation. Verify after refresh and reload.
- Verification: Injected Print and raw keycode107 after refresh/reload produced the original timestamped PNG with byte-identical clipboard data. Escape preserved the previous clipboard. Helper regression checks passed.
- Limits: Injected X11 keys do not prove hardware behavior, receiving-app paste or absence of visible flashing. The earlier picom/backend explanation remains unproven.
- Source: [maim investigation](/home/kevin/linux-config/docs/postmortem/2026-11-03-maim-display-probe.md), SHA-256 `971b179f0548885a55c314b2d7e203471b9522359542edf86d245a342359f7cb`.

## local-maim-dim-selection

- Status: **verified_fix**; confidence: **confirmed**; scope: **runtime**.
- Symptoms: Maim selection does not dim its surroundings; translucent border experiments produce no measured dimming. Shader loading fails in the directory advertised by maim help.
- Applicability: Installed maim5.7.4/libslopy7.6 with OpenGL and picom.
- Diagnostics: Read the runtime shader lookup path. Sample actual compositor pixels inside/outside the selection and compare saved brightness and clipboard bytes.
- Remedy: Install GLSL120 shaders in ~/.config/slop. Render the frozen desktop at60% outside a white selection mask and100% inside; invoke --highlight --color=1,1,1,1 --shader=i3-dim.
- Verification: Shader ran successfully; compositor brightness ratios were1.0 inside and0.593 outside. Raw107 after refresh/reload saved an undimmed PNG with the original name/directory and matching clipboard. Escape retained clipboard contents.
- Limits: Preview freezes during selection; OpenGL is required. Hardware-key and receiving-app acceptance remain untested. Other driver/compositor versions need runtime verification.
- Source: [maim shading investigation](/home/kevin/linux-config/docs/postmortem/2026-11-03-maim-display-probe.md), SHA-256 `971b179f0548885a55c314b2d7e203471b9522359542edf86d245a342359f7cb`.

## ext-pdf-toolbar-color-measurement

- Status: verified_fix
- Confidence: confirmed
- Verification scope: runtime
- Symptoms: PDF screenshot color assertion reads the outline at pixel zero instead of paper; Toolbar buttons do not overlap but its resume title wraps to one character per line at tablet width
- Applicability: Canvas PDF previews with outlined pages and flex-wrapped toolbars gaining additional controls.
- Diagnostics: Inspect the actual screenshot before changing a pixel transform; compare sampled RGB with the outline color.; Measure heading height and inspect screenshots just above mobile breakpoints, in addition to button bounds.
- Remedy: Sample a known blank paper interior rather than the fractional screenshot edge. Give the toolbar title/navigation group a nonzero flex basis so it wraps before shrinking its heading to near zero width. Assert both title height and control separation at intermediate widths; verify transformed paper and ink pixels against the requested sRGB palette.
- Verification: The heading test failed at 436.5px height at a 650px viewport before a 300px flex basis fixed it. Final dev and production browser suites passed 8/8, including exact background RGB (13,17,23) and text RGB (240,246,252), original-color restoration and all 25 PDFs. Typecheck, lint, build, calibration, layout verification and PDF validation passed.
- Limitations: Chrome desktop and emulated tablet/phone viewports only; physical devices and other browser engines were not tested. Environment prerequisites and source-snapshot drift are documented in the report without separate new findings.
- Sources: [Resume gallery dark-mode verification](/home/kevin/coding/portfolio-site/docs/postmortem/2026-11-05-resume-gallery-dark-tool-discovery.md) (SHA-256 `afe15ee6116e`).

## local-mp4-tail-packet-verification

- Status: verified_fix
- Confidence: confirmed
- Verification scope: code
- Symptoms: A truncated faststart MP4 reports the expected source duration even though its final video packets are missing.
- Applicability: Archive promotion or retry of locally saved MP4 files that may have been interrupted.
- Diagnostics: Compare declared duration to readable video packet timestamps near the expected end. Reproduce with a copy of a faststart MP4 truncated after its header.
- Remedy: Require readable tail packets in addition to the ffprobe duration and video stream checks. Treat decode errors as conversion failures.
- Verification: The synthetic truncated MP4 passed the previous duration check and failed the new tail check. An intact offline fixture passed both verification and Chrome playback.
- Limitations: Packet checks cover the file tail. Whole-file decoding and completion of real Twitch archives remain unverified.
- Source: [Paused MP4 verification](/home/kevin/coding/twitch-vod-downloader/docs/postmortem/2026-11-27-partial-mp4-reports-full-duration.md) (SHA-256 `d176cb322ff82a1ae43256bec01a64cf29b0de0f75aaf1db0b630c97b8cfcb36`).

## catalog-upscale-source-grid

A 1080-pixel WebP passes dimension and MIME checks but still looks pixelated at card size and 100% zoom. Compare against the simple-resize result, then measure whether most adjacent premultiplied RGBA change occurs on aligned block boundaries in both axes. Compare identical eye and diagonal crops at display size and 100%.

For aligned inputs, remove replicated pixels before contour reconstruction. Preserve source shading and alpha. Verify recognizable features in the delivered art and compare deployed bytes with the reviewed release. Sharper inferred contours do not establish the correctness of unknown fine features. The three visually reviewed samples do not substitute for human review of every character.

[Catalog image quality incident](/home/kevin/coding/rotfinder-reverse-engineer/docs/postmortem/2026-12-01-soft-catalog-art.md) · SHA-256 `1c3798fcfa90414bcf93a8e7b460dad84b2604fdd41b9019dca78e1d498fb044`

## local-llm-author-invented-claim-qualifiers

- Status: verified_workaround
- Confidence: confirmed
- Verification scope: code
- Symptoms: A model editing a résumé or other claim document adds baselines, comparisons or scope wording that the evidence source does not state, while structural gates still pass.
- Applicability: LLM author steps that revise evidence-bound prose in response to a reviewer asking for more context.
- Diagnostics: Search the evidence source for each newly added qualifier; treat suggested or unmeasured entries as not evidence.
- Remedy: Name baselines and scope qualifiers as claims in the author prompt, exclude suggestions as evidence, and require a 'baseline not in bank' answer; review the diff before use.
- Verification: One replay of the same review and source added no unsupported baseline, kept every percentage and passed the one-page gate.
- Limitations: Prompt guard only; no deterministic claim-grounding gate, one model and one replay.
- Source: [Résumé loop invented baselines](/home/kevin/linux-config/docs/postmortem/2026-12-16-resume-loop-invented-baselines.md) (SHA-256 `1ae35c17342aebce760469927662c8171e4be76975f5e1a05b35f428fd18d827`).

## local-static-export-stale-on-content-save

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: A markdown/message edit saved in the editor never appears on a running local preview; the served HTML still shows the previous wording while the source file is correct.
- Applicability: Next.js `output: 'export'` (or any prerendered artifact) whose page reads content from disk at build time and whose preview server streams the built snapshot from `out/`.
- Diagnostic checks: Compare `out/index.html` mtime with the edited source mtime, and grep the export for a distinctive new phrase (`grep -c "<new phrase>" out/index.html`). A count of `0` while the source contains it proves a stale snapshot, not a browser cache; the preview already sends `Cache-Control: no-cache`.
- Remedy: Rebuild the export (`pnpm build`) to confirm, then make the preview own the rebuild: on start compare newest watched-source mtime with the export, and watch the content directories to rebuild after each debounced save. Ignore editor temp files (`4913`, `*.swp`, `*.swx`, `*~`), hold one build at a time across all preview processes with a lock file, and retry while a save lands mid-build. Keep a `--no-watch` escape hatch and use `next dev` where per-request rendering exists.
- Verification: Watcher unit tests (staleness detection, rebuild-on-save, rebuild-on-start, `--no-watch`) plus a live probe: an inserted temp paragraph appeared on the preview after one auto-rebuild and disappeared after the next.
- Limitations: The rebuild costs a full build (~10 s) and the preview serves the previous export until it finishes; a failed build keeps the previous export but may leave it partially rewritten. Only the watched content directories trigger rebuilds; code, config, and non-watched asset changes still need a manual build. Recursive `fs.watch` is Linux/Node 20+ only.
- Source: [Stale static export incident](/home/kevin/coding/b-christmas-card-26/docs/postmortem/2026-12-22-stale-export-content.md) (SHA-256 `48531a5cca56c705b344968c294d3e610204ecec4bcce3d65de47abdee367eab`).

## local-wasm-ui-state-changed-not-drawn

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: A Blood Wasm or PoraUI page stays blank or on its old frame although the exported message call returned true; Host tests against a fake runtime pass while the real page draws nothing; WebGPU screenshots are blank in headless Chrome.
- Applicability: Browser hosts where a message changes Wasm state and a separate step draws it, such as the Blood ui.web runtime.
- Diagnostic checks: Check that the host calls send() from onStart after every successful message. Compare a control page that only clears a canvas to red; if it is blank too, the capture is at fault, not the app. Check that the fake runtime tracks drawn state separately from received messages.
- Remedy: Call send() after each accepted message. Make the fake runtime show a message only after a step, and assert that every message is drawn. Check WebGPU pixels in a visible window and Canvas 2D with navigator.gpu removed.
- Verification: The drawn-message test failed on the broken host and passes on the fixed one. Burn 0.2.0 drew live data with WebGPU in visible Chrome and with Canvas 2D on an emulated phone.
- Limitations: Headless WebGPU capture was only shown to fail on this machine. What lost the GPU in the first run is unknown.
- Source: [Burn blank page](/home/kevin/coding/blood/burn/docs/postmortem/2026-12-31-web-gate-blank-page.md) (SHA-256 `d6d1146b380ce041bbeaafd16886b53bab42041ab0ab7125682a9947faafa642`).

## visual-look-flag-reused-tests-pass

- Symptoms: rendering looks worse after an update but all tests pass; effect became flat or dull after a preset or default changed; visual quality regression blamed on a library update
- Applicability: Canvas, WebGL or game visuals where a flag made for one kind of content is switched on for another, and tests check controls instead of pixels.
- Diagnostics: Extract each published version and hash its engine or library to confirm or rule it out. Render every version side by side headlessly, then read the diff of the first bad one.
- Remedy: Give the content its own setting, then add a pixel measurement that fails on the bad version and passes on the fixed one.
- Verification evidence: bflame flames above text measured 19.6% of picture height before, 5.3% in the regression and 12.5% to 12.9% after the fix. Live bytes matched the commit.
- Limitations: The threshold is specific to one preset. Blood Browser can cut slow draws at 350 ms, so judge seams in Chrome.
