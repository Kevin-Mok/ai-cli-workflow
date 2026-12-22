# API contracts and fixtures

## local-tmux-command-target-context

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: `new-session` succeeds but `set-option -t =name` cannot find the still-live session.
- Applicability: tmux 3.4 launchers mixing command-specific session, window and pane target grammars.
- Diagnostic checks: Read each command synopsis; verify exact live identity; reproduce on an isolated real server rather than trusting an argv-only fake.
- Remedy: Capture the stable session ID, qualify option/window contexts with a trailing colon, and use the ID itself for attachment. Preserve owned partial starts and restore only the missing window.
- Verification: Real-server RED reproduced the old selector failure; corrected targeting and all 20 launcher tests passed. Live marker repair, Fleet completion and repeated start succeeded without duplicate agents.
- Limitations: This proves the tested launcher boundary, not automatic goal recovery. Never auto-adopt an unmarked session.
- Source: [Firstmate CTO startup](../../../../docs/postmortem/2026-11-05-firstmate-cto-startup.md) (SHA-256 `892c6a62d9fe99044d00c2ce77c6632b55d7a55e3358d4bb2d4396a6daffb16a`).

Use these reviewed findings to compare a failure with prior evidence. Check applicability and diagnostics before choosing a remedy; keep its verification scope and limits explicit.

## local-volume-profile-normalization-order

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: Finite 1e308 profile volume produces infinite histogram coordinates when pixel width is multiplied before normalization. Finite total volume times a percentage overflows before division, yielding the wrong value-area bounds.
- Applicability: Fixed/anchored volume-profile geometry and value-area calculations over finite but extreme inputs.
- Diagnostics: Compare ordinary and extreme-volume cases across both profile kinds and all histogram modes. Check arithmetic order as well as input finiteness: width*volume/maximum and total*percent/100 can overflow before the division. Inspect projected and final path/label coordinates; distinguish automated extreme cases from real-market native browser checks.
- Remedy: Normalize ratios before multiplication: width*(volume/maximum) and total*(percent/100). Preserve existing conservation, value-area selection and subnormal rules, and reject nonfinite projected or final coordinates explicitly.
- Verification: The report records six extreme histogram REDs plus derived-coordinate cases repaired in C12 and four percentage-order REDs repaired in C14. Committed 8090200 drawingVolume.ts normalization/finite guards and defining tests were independently inspected. Direct arithmetic reproduces Infinity for multiply-first and finite results for normalized-first. Product suites were not rerun by this ledger review.
- Limitations: Extreme-input acceptance is automated calculation/geometry evidence. Native checks used ordinary real market candles; they do not establish an extreme-volume live feed, numerical TradingView parity or independent C13/C14 acceptance.
- Source: [Drawing input boundaries](/home/kevin/coding/chartclutch/.worktrees/drawing-night-pool/.treehouse/chartclutch-97a91f/2/chartclutch/docs/postmortem/2026-11-05-drawing-input-boundaries.md) (SHA-256 `9a4cc51900eac34c33b01e6d5479575a80323c9c7d16d07ef8071bad10984415`).


## local-chart-hidden-axis-pane-bounds

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: Drawing placement rejects every point because hidden price timeScale.width() is zero despite valid time/price conversion and a visible price pane.
- Applicability: The inspected Lightweight Charts 5.2.1 drawing controller with a hidden price time axis while another pane owns the visible time scale.
- Diagnostics: Compare paneSize(0), timeScale.width(), coordinateToTime and coordinateToPrice for the same loaded chart point. Use a controller fixture with timeScale width zero and a nonzero price-pane size; then inspect trusted native placement separately.
- Remedy: Use chart.paneSize(0) for price-pane input and hit-test bounds instead of the hidden time-scale width; retain valid coordinate conversion and pane-height checks.
- Verification: The source report records a failing defining placement test, passing regression/related tests and trusted Chrome placement with stored market anchors. Review independently inspected committed DrawingEditor.ts pane bounds and the zero-width time-scale fixture in DrawingEditor.test.ts at 2a3579c.
- Limitations: Placement/input bounds only. The report does not establish pan acceptance or a shared-session explanation for stale references; its single-move wrapper pan trace is insufficient for that conclusion. No product tests rerun by this ledger review.
- Source: [Reviewed product report](/home/kevin/coding/chartclutch/.worktrees/drawing-night-pool/.treehouse/chartclutch-97a91f/2/chartclutch/docs/postmortem/2026-11-05-hidden-price-axis-drawing-bounds.md) (SHA-256 `33ed1f20e467aaf486e3b3c8acbed395099081fe16126ed62a2266c2043aed63`).


## local-chart-fractional-index-projection

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: Fractional Gann arc/grid x samples collapse to zero while integer endpoints remain correct.
- Applicability: The inspected Lightweight Charts **5.2.1** fractional bar-index adapter boundary.
- Diagnostics: Inspect installed implementation and typings; compare fractional samples, integer anchors and price/y projection. A dirty file alone does not establish whether its existing repair is committed.
- Remedy: Interpolate fractional x from projected loaded anchor coordinates and actual bar-index spacing; preserve market anchors and price projection. Reject unavailable or coincident index anchors. A nominal `Logical` cast cannot repair the integer-only runtime guard.
- Verification: The report records defining RED, then 125 focused/854 full tests, typecheck/build and 26 native checks. Review independently inspected installed implementation lines 6163/12983 and the interpolation already present in commit `2a3579c`.
- Limitations: This review did not rerun product tests. Evidence does not establish physical-device behavior, full-suite parity, future library versions or later worker edits.
- Source: [Drawing input boundaries](/home/kevin/coding/chartclutch/.worktrees/drawing-night-pool/.treehouse/chartclutch-97a91f/2/chartclutch/docs/postmortem/2026-11-05-drawing-input-boundaries.md) (SHA-256 `9a4cc51900eac34c33b01e6d5479575a80323c9c7d16d07ef8071bad10984415`).


## ext-boundary-error-contracts

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: Poll.question has no .text; args.port or default accepts explicit zero; missing context returns HTTP 500; integrity-check result ignored
- Applicability: Adapters, HTTP/CLI boundaries and persisted configuration recovery.
- Diagnostic checks: Inspect the installed library property type.; Test omitted versus explicitly invalid values separately.; Inject integrity-check failure, missing resources and invalid saved config.; Verify errors are actionable without exposing private values.
- Remedy: Match installed poll/string contracts, validate explicit ports, honor integrity failures, return JSON 404 for missing context, sanitize translated HTTP errors and preserve invalid configuration privately before offering repair.
- Verification evidence: Defining regressions failed before fixes; full wrapper passed 97 backend tests, lint and mypy; localhost verified JSON 404 and UI paths.
- Limitations: The runtime check covers localhost/synthetic data; live Discord behavior and private data were not exercised.
- Sources:
  - [2026-10-04-review-findings.md](/home/example/coding/discord-backup/docs/postmortem/2026-10-04-review-findings.md) (SHA-256 `cc3fd381068a`; 1 alias(es), all retained in [sources.json](../sources.json)).

## ext-calc-style-collision

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: ElementExistException; CellStyles.insertByName; workbook export stops during style definition
- Applicability: LibreOffice UNO workbook builders registering custom styles in the built-in CellStyles namespace.
- Diagnostic checks: List existing style names before insertion.; Inspect the original UNO exception at the boundary, including whether traceback conversion obscures it.
- Remedy: Prefix custom style names with a task-specific namespace; wrap UNO exceptions at the runtime boundary if contextlib conversion masks their traceback.
- Verification evidence: The builder exited 0, all 17 workbook checks passed with zero formula errors, and all three sheets were rendered and inspected.
- Limitations: The report confirms the specific built-in name collision; do not generalize a collision to every UNO exception.
- Sources:
  - [2026-10-05-calc-style-name-collision.md](/home/example/coding/codex-usage/docs/postmortem/2026-10-05-calc-style-name-collision.md) (SHA-256 `9b1dbfd296aa`; 1 alias(es), all retained in [sources.json](../sources.json)).

## ext-channel-access-onboarding

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: inaccessible channel startup error lacks invite path; optional voice warning obscures channel access problem
- Applicability: Discord bot onboarding with saved token and insufficient/unknown target channel access.
- Diagnostic checks: Separate channel ID/server installation/permissions from optional voice dependencies.; Verify invite URL scopes and minimum required permissions.; Ensure invite mode logs in without opening quota storage or Gateway.
- Remedy: Expose a login-only invite/re-authorization command and actionable startup guidance using only required scopes/permissions.
- Verification evidence: Four defining regressions passed after RED; 55 tests and Pyright passed; a real login-only invite command generated a valid invite URL and exited 0 without revealing the token.
- Limitations: The exact remote channel-access cause remained unknown. Generating a URL does not authorize or prove server installation/channel permissions.
- Sources:
  - [2026-10-02-channel-access-invite.md](/home/example/coding/twitter-cap-bot/docs/postmortem/2026-10-02-channel-access-invite.md) (SHA-256 `d726eefbb45d`; 1 alias(es), all retained in [sources.json](../sources.json)).

## ext-context-manager-return

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: mypy missing return inside APSW snapshot context; runtime search tests pass but return not exhaustive
- Applicability: Public Python wrappers returning from context managers whose type permits exception suppression.
- Diagnostic checks: Read __exit__ typing and account for suppression paths.; Verify transaction/snapshot lifetime and returned data.
- Remedy: Assign the result within the snapshot context and return after the context closes.
- Verification evidence: Focused mypy and Ruff passed; 27 storage/search tests passed.
- Limitations: Changing return placement must preserve snapshot consistency; it does not establish every context manager is suppression-capable.
- Sources:
  - [2026-10-04-relevance-cursor-type-check.md](/home/example/coding/discord-backup/docs/postmortem/2026-10-04-relevance-cursor-type-check.md) (SHA-256 `7fe1e07ced67`; 1 alias(es), all retained in [sources.json](../sources.json)).

## ext-gateway-state-typing-and-swap

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: Pyright rejects shared ConnectionState concrete subclass; sync callback parameter name differs; controller construction/save failure leaves mutated scope
- Applicability: Multi-guild controllers sharing one Discord Gateway while switching SQLite-backed scope.
- Diagnostic checks: Preserve the library's Self-parameterized state ownership.; Keep callback signatures matching the public contract.; Inject failure after real scope mutation and confirm rollback plus subsequent counting.
- Remedy: Bind the shared Gateway state narrowly as ConnectionState[Self]; keep controller connection ownership explicit. Snapshot and restore SQLite state on failed construction/save, and retire the previous controller only after success.
- Verification evidence: Ninety-five tests including sixteen guild regressions passed with Pyright; independent injected-failure review verified rollback and later counting.
- Limitations: A narrow cast is justified by explicit shared connection ownership; controllers must never connect independently. Live multi-server verification was not performed.
- Sources:
  - [2026-10-02-guild-router-verification.md](/home/example/coding/twitter-cap-bot/docs/postmortem/2026-10-02-guild-router-verification.md) (SHA-256 `293deda16a75`; 1 alias(es), all retained in [sources.json](../sources.json)).

## ext-installed-sqlite-types

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: mypy callback signature too narrow; fetchone optional result unguarded; SQL parameters typed object
- Applicability: APSW boundaries using installed SQLiteValue/SQL scalar declarations.
- Diagnostic checks: Compare callbacks and parameter lists against installed stub contracts.; Guard or assert an optional fetchone result under the established invariant.; Run runtime collection after introducing a stub-only type.
- Remedy: Use correct scalar callback/parameter types, explicit result guards, and postponed annotations for runtime-absent declarations.
- Verification evidence: Focused mypy/Ruff and 23 storage/search tests passed.
- Limitations: A justified assertion needs a real invariant; do not use it to suppress unexpected missing rows.
- Sources:
  - [2026-10-04-storage-type-check.md](/home/example/coding/discord-backup/docs/postmortem/2026-10-04-storage-type-check.md) (SHA-256 `d64256eda23d`; 1 alias(es), all retained in [sources.json](../sources.json)).

## ext-intent-command-contract-drift

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: exact Gateway intent bitmask stale; registered command count expected 7/8 observed 8/9
- Applicability: Features intentionally adding ordinary Discord intents or public commands.
- Diagnostic checks: Compare the new requirement to exact existing registration and intent assertions.; Assert added command names and preserve unaffected required commands.; Verify privileged intents stay disabled when unnecessary.
- Remedy: Update explicit contract tests alongside authorized feature registration, preserving exact minimal intent/command expectations rather than dropping assertions.
- Verification evidence: Reader suite passed 136 tests with exact intents/eight-command assertions and Pyright; subsequent source-filter suite passed 142 tests with nine commands.
- Limitations: Change expected contracts only after confirming intended product requirements; a count mismatch alone does not justify updating tests.
- Sources:
  - [2026-10-03-reader-gateway-test-contracts.md](/home/example/coding/twitter-cap-bot/docs/postmortem/2026-10-03-reader-gateway-test-contracts.md) (SHA-256 `f8ec5ca40ef9`; 1 alias(es), all retained in [sources.json](../sources.json)).
  - [2026-10-03-source-command-test-contract.md](/home/example/coding/twitter-cap-bot/docs/postmortem/2026-10-03-source-command-test-contract.md) (SHA-256 `312a843bcc38`; 1 alias(es), all retained in [sources.json](../sources.json)).

## ext-kitty-release-encoding

- Status: **unresolved**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: quick Backspace deletes twice only in Codex; kitty protocol flags 7 emits raw DEL on release; legacy shell Backspace unaffected
- Applicability: Historical combination kitty 0.32.2 and Codex CLI 0.160.0 running directly without tmux/SSH.
- Diagnostic checks: Run the installed encoder at flags 0/5/7/15 and inspect press/release bytes.; Compare the Codex-requested protocol flags and parser behavior.; Require the expected evidence marker as well as intentional reproducer exit status.
- Remedy: Upgrade to a maintained kitty release containing the historical 0.33.0 fix and reopen the terminal, or test the per-launch CODEX_TUI_DISABLE_KEYBOARD_ENHANCEMENT=1 wrapper before relying on it.
- Verification evidence: Installed encoder deterministically emitted identical DEL bytes on press/release at flags 7; wrapper env/argument forwarding and actual --version launch passed.
- Limitations: Neither a terminal upgrade nor a full interactive workaround session was performed. Legacy mode may reduce modified-key distinctions; physical input, Unicode and shortcuts remain manual checks.
- Sources:
  - [2026-10-02-kitty-backspace.md](/home/example/coding/kitty-codex/docs/postmortem/2026-10-02-kitty-backspace.md) (SHA-256 `2ea8d2e3eae4`; 1 alias(es), all retained in [sources.json](../sources.json)).

## ext-omit-absent-optional-argument

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: TextChannel.send rejects View | None; runtime tests pass but Pyright send signature fails
- Applicability: Library APIs where an optional argument is omitted rather than explicitly set to None.
- Diagnostic checks: Inspect the installed public signature.; Test configured and disabled branches separately.
- Remedy: Call send without view when no reader is configured; pass a concrete View only for the enabled branch.
- Verification evidence: Full 136-test suite and Pyright passed, both exit 0.
- Limitations: Do not generalize omission semantics to every optional API field; read the concrete contract.
- Sources:
  - [2026-10-03-reader-jump-view-type.md](/home/example/coding/twitter-cap-bot/docs/postmortem/2026-10-03-reader-jump-view-type.md) (SHA-256 `30a5fa5f801c`; 1 alias(es), all retained in [sources.json](../sources.json)).

## ext-realistic-fixture-boundaries

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: Discord message has no components attribute; forwarded mention assertion fails; SequenceProxy([]) != []; incremental high_water stays zero; fixture uses removed production constant
- Applicability: Offline fixtures representing installed library objects, protocol request order or independent synthetic identities.
- Diagnostic checks: Exercise real installed message constructors with complete optional payload fields.; Use plausible library-constrained IDs and compare the public sequence contract.; Distinguish snapshot/header requests from data pages when injecting interruptions.; Avoid borrowing unrelated production constants for fixture identity.
- Remedy: Keep fixtures realistic: full-size Discord IDs, optional fields, sequence emptiness checks, interruption after the intended page, and independent synthetic account IDs. Retain behavioral assertions instead of widening production parsing.
- Verification evidence: Discord adapter focused suite passed 24 tests; sync suite passed after request-count correction; bot suites passed 30 and 143 tests after public-sequence and fixture-ID corrections.
- Limitations: Offline fixtures and tests do not establish live Discord behavior. The checksum-fixture report has no completed rerun evidence and is tracked separately.
- Sources:
  - [2026-10-04-discord-adapter-review.md](/home/example/coding/discord-backup/docs/postmortem/2026-10-04-discord-adapter-review.md) (SHA-256 `5e329a29b1a3`; 1 alias(es), all retained in [sources.json](../sources.json)).
  - [2026-10-04-review-probes.md](/home/example/coding/discord-backup/docs/postmortem/2026-10-04-review-probes.md) (SHA-256 `3a811769558f`; 1 alias(es), all retained in [sources.json](../sources.json)).
  - [2026-10-04-storage-sync-integration.md](/home/example/coding/discord-backup/docs/postmortem/2026-10-04-storage-sync-integration.md) (SHA-256 `2ddef30312fe`; 1 alias(es), all retained in [sources.json](../sources.json)).
  - [2026-10-02-adapter-verification.md](/home/example/coding/twitter-cap-bot/docs/postmortem/2026-10-02-adapter-verification.md) (SHA-256 `7981990b082b`; 1 alias(es), all retained in [sources.json](../sources.json)).
  - [2026-10-03-reader-cleanup-constant.md](/home/example/coding/twitter-cap-bot/docs/postmortem/2026-10-03-reader-cleanup-constant.md) (SHA-256 `459ecb8778ab`; 1 alias(es), all retained in [sources.json](../sources.json)).

## ext-recovery-timeout-propagation

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: explicit longer restore timeout still expires at manifest timer; source accessor holds old capture timeout
- Applicability: Backup restore APIs whose verified-source accessor and writer both impose deadlines.
- Diagnostic checks: Use an actual protected-file reproducer with a shorter capture bound and explicit longer restore timeout.; Inspect propagation through both local and remote CLI paths.
- Remedy: Accept and pass the explicit restore timeout to the verified-source accessor and local/remote writer.
- Verification evidence: Two real private-fixture regressions failed under the old 0.1-second manifest bound and passed after correction; final CLI 9/9, image 35/35 and full infrastructure/KVM suite passed.
- Limitations: Synthetic/blank-disk verification does not establish a completed real-host backup, bootable restoration or release upgrade.
- Sources:
  - [2026-10-04-vps-recovery-implementation.md](/home/example/coding/example-client-app/docs/postmortem/2026-10-04-vps-recovery-implementation.md) (SHA-256 `db3fcc8d0ae1`; 1 alias(es), all retained in [sources.json](../sources.json)).

## ext-sha256-fixture-pending

- Status: **unresolved**; root-cause confidence: **confirmed**; verification scope: **none**.
- Symptoms: shared HTTP fixture rejects sha256='abc'; integration tests fail before requests
- Applicability: Fixtures crossing a storage boundary that requires a full SHA-256 digest.
- Diagnostic checks: Hash the independent fixture bytes with hashlib.; Ensure collection reaches the intended HTTP assertions after fixture correction.
- Remedy: Replace the placeholder checksum with the actual 64-digit SHA-256 and retain storage validation.
- Verification evidence: The report records five fixture failures and the corrective procedure, but no completed rerun result.
- Limitations: Do not label this individual fixture correction verified based only on an instruction to rerun.
- Sources:
  - [2026-10-04-api-fixture.md](/home/example/coding/discord-backup/docs/postmortem/2026-10-04-api-fixture.md) (SHA-256 `ebf63ddd2ee1`; 1 alias(es), all retained in [sources.json](../sources.json)).

## ext-type-only-imports

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: circular import from discord.types.message; APSW SQLiteValue missing at runtime; mypy passes but pytest import collection fails
- Applicability: Python libraries whose declarations include typing-only modules or symbols; parallel modules used solely for annotations.
- Diagnostic checks: Read installed runtime source and stubs separately.; Run import/test collection after type checks, not only the type checker.
- Remedy: Put typing-only imports behind TYPE_CHECKING, use forward-reference casts and postponed annotation evaluation, and avoid runtime imports for annotation-only dependencies.
- Verification evidence: The Discord suite passed 24 focused tests with lint/mypy; APSW storage/search passed 23 tests after postponed annotations.
- Limitations: The independent unfinished-storage import report specifies the TYPE_CHECKING correction but lacks its own completed rerun; covered as an unverified case separately.
- Sources:
  - [2026-10-04-discord-adapter-review.md](/home/example/coding/discord-backup/docs/postmortem/2026-10-04-discord-adapter-review.md) (SHA-256 `5e329a29b1a3`; 1 alias(es), all retained in [sources.json](../sources.json)).
  - [2026-10-04-storage-type-check.md](/home/example/coding/discord-backup/docs/postmortem/2026-10-04-storage-type-check.md) (SHA-256 `d64256eda23d`; 1 alias(es), all retained in [sources.json](../sources.json)).

## ext-typescript-regex-target

- Status: **unresolved**; root-cause confidence: **confirmed**; verification scope: **none**.
- Symptoms: regex u flag only available targeting es6 or later; Next.js compiles then TypeScript validation fails
- Applicability: Answer normalization using Unicode property escapes with an incompatible TypeScript compiler target.
- Diagnostic checks: Inspect the effective compiler target and actual language requirements.; Run production build as well as unit tests.
- Remedy: For the English-only checker in the report, use the compatible ASCII lowercase matcher; if Unicode support is required, make a deliberate target/support choice instead.
- Verification evidence: Build error and implemented replacement are documented; follow-up commands are listed without observed results.
- Limitations: The ASCII remedy does not preserve all Unicode behavior. No successful deployable build is established by this record.
- Sources:
  - [2026-08-19-unicode-regex-build.md](/home/example/coding/lucas/lucas-java-4/docs/postmortem/2026-08-19-unicode-regex-build.md) (SHA-256 `4f1975fa51c1`; 2 alias(es), all retained in [sources.json](../sources.json)).

## ext-unfinished-annotation-import

- Status: **unresolved**; root-cause confidence: **confirmed**; verification scope: **none**.
- Symptoms: adapter tests cannot collect while storage module unfinished; annotation-only Store imported at runtime
- Applicability: Parallel implementation of boundary modules with unfinished optional integration dependencies.
- Diagnostic checks: Determine whether the dependency is used at runtime or only in type annotations.; Rerun the isolated boundary suite, then the combined suite once the dependency exists.
- Remedy: Move the annotation-only import behind TYPE_CHECKING to let independent adapter tests collect.
- Verification evidence: The report records the collection failure and resolution procedure, but instructs a future rerun rather than recording success.
- Limitations: Do not remove a runtime dependency merely to bypass a collection failure; prove it is annotation-only.
- Sources:
  - [2026-10-04-integration-import.md](/home/example/coding/discord-backup/docs/postmortem/2026-10-04-integration-import.md) (SHA-256 `6975b9209434`; 1 alias(es), all retained in [sources.json](../sources.json)).

## ext-uno-collection-methods

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: AttributeError: addNew; NamedRanges; DatabaseRanges
- Applicability: LibreOffice UNO named-range and database-range collections.
- Diagnostic checks: Inspect the documented or installed collection interface.; Check each collection independently; fixing one assumed method can expose the same mistake on another.
- Remedy: Use addNewByName for these UNO collection interfaces instead of assumed addNew methods.
- Verification evidence: Builder exit 0; exported named range, dropdown reference and table filter verified; 17 workbook tests passed.
- Limitations: Applies to the named collection interfaces in this report; inspect other collection contracts separately.
- Sources:
  - [2026-10-05-named-range-api-mismatch.md](/home/example/coding/codex-usage/docs/postmortem/2026-10-05-named-range-api-mismatch.md) (SHA-256 `a7af82c2d7ca`; 1 alias(es), all retained in [sources.json](../sources.json)).

## local-absolute-installed-cli-contract

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: source entrypoint passes but installed command reports unsafe state path; chezmoi source-path relative target returns not managed
- Applicability: Installed fallback resolving a managed source repository through ChezMoi.
- Diagnostic checks: Run the installed command from a neutral directory.; Ask real chezmoi source-path for the absolute applied destination.; Make fake CLI implementations reject unexpected argv.
- Remedy: Resolve the absolute applied front-door target, then retain absolute-path, symlink, Git-root and expected-front-door validation.
- Verification evidence: Strengthened installed-layout test was RED then GREEN; 52 command/path/real-ChezMoi checks passed; installed status and dry-run succeeded from /tmp with matching source bytes.
- Limitations: Source-layout success can hide installed fallback defects. A permissive fake command returning expected output for every argument is insufficient.
- Sources:
  - [2026-07-14-installed-runtime-relative-chezmoi-path.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-07-14-installed-runtime-relative-chezmoi-path.md) (SHA-256 `7856a2cf520f`; 2 alias(es), all retained in [sources.json](../sources.json)).

## local-approved-output-contract-fixtures

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: older assertions reject requested state prefixes; playing/paused glyph tests pass but legacy labels fail
- Applicability: Changing a displayed output contract with existing fixtures.
- Diagnostic checks: Compare failed expectations to the authorized new contract.; Test dynamic text escaping and trusted small markup separately.
- Remedy: Update only expectations genuinely superseded by the authorized output change and preserve behavioral assertions; escape dynamic content before assembling trusted markup.
- Verification evidence: All 39 media tests, syntax, desktop regressions and installed comparisons passed; live paused JSON carried the raised compact span.
- Limitations: Visual centering was not re-screenshot-tested and live playing triangle was not present during final observation. Automated markup proof does not establish visual acceptance.
- Sources:
  - [2026-09-24-playback-glyph-test-expectations.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-09-24-playback-glyph-test-expectations.md) (SHA-256 `254846844ad9`; 2 alias(es), all retained in [sources.json](../sources.json)).

## local-artifact-interface-extraction-contract

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: FileExistsError escapes public ValueError contract; ambiguous prompt fences accepted; saved prompt disagrees with displayed final prompt; variadic repair passes positional tests but breaks public signature
- Applicability: Evaluation tooling exposing confined filesystem and final-artifact contracts.
- Diagnostic checks: Assert boundary exception type while preserving exclusive create.; Validate unique displayed/saved prompt identity and exact callable signature.; Validate frozen inputs before standalone report generation.
- Remedy: Translate collisions to actionable public errors without weakening atomic exclusivity; reject ambiguous/mismatched artifact presentations and compare public parameter names/kinds/defaults.
- Verification evidence: Defining regressions failed before repairs and the complete boundary/focused suites passed after them.
- Limitations: Terminal newline normalization was allowed for prompt agreement. Do not select a preferred conflicting artifact or silently reinterpret a frozen result.
- Sources:
  - [2026-10-03-metaprompt-benchmark-validation.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-10-03-metaprompt-benchmark-validation.md) (SHA-256 `95a98d719b14`; 2 alias(es), all retained in [sources.json](../sources.json)).

## local-effective-tool-catalog-carriers

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: fixture MCP catalog appears missing while top-level tools is empty; Code Mode unavailable because host disabled; direct-only config fails parsing
- Applicability: Codex Responses Lite isolation harness where tools may be conveyed in developer additional_tools.
- Diagnostic checks: Inspect all known effective tool catalog carriers.; Validate dotted config serialization against actual schema.; Use a no-inference catalog/budget-gate probe before spending permits.
- Remedy: Allow only the intended fixture MCP namespace across known carriers, reject unknown carriers, count combined effective catalog and keep native Code Mode host disabled.
- Verification evidence: Correct catalog probe passed guards with zero upstream calls; synthetic actual-CLI fixture reads/writes and held-out pairs ran successfully.
- Limitations: An empty top-level array alone proves nothing. Do not enable native host tools to work around an unverified catalog problem.
- Sources:
  - [2026-10-03-metaprompt-benchmark-trial-infrastructure.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-10-03-metaprompt-benchmark-trial-infrastructure.md) (SHA-256 `8e4453378c36`; 2 alias(es), all retained in [sources.json](../sources.json)).

## local-external-prompt-parser-contract

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: chezmoi add receives entire conflict prompt plus EOF instead of target path
- Applicability: Refresh adoption parser consuming ChezMoi human-readable conflict output.
- Diagnostic checks: Capture the exact emitted prompt line including same-line suffix.; Assert only the target path is passed to add.
- Remedy: Extract the first whitespace-delimited field from matching conflict lines rather than trimming a guessed suffix.
- Verification evidence: Fish syntax and focused regression passed; live target adoption and retry reached REFRESH COMPLETE.
- Limitations: This parser is grounded in the reported prompt format; format drift requires a new fixture. Review adopted source diffs.
- Sources:
  - [2026-09-16-refresh-config-conflict-parser.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-09-16-refresh-config-conflict-parser.md) (SHA-256 `6fa4439c3222`; 2 alias(es), all retained in [sources.json](../sources.json)).

## local-external-tool-output-streams

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: download appears idle; mocked progress test passes but real transfer lacks expected stderr percentage
- Applicability: CLI wrappers separating a final machine-readable artifact path from progress.
- Diagnostic checks: Test real local external-tool transfer output channels.; Inspect flags that implicitly suppress or reroute progress.
- Remedy: Forward child progress stdout to wrapper stderr and save the final path through the external tool print-to-file contract; clean temporary reports.
- Verification evidence: Real local transfer progress checker passed after the channel correction; 25 tests passed, refresh succeeded and installed bytes matched.
- Limitations: Mocks cannot establish actual stream behavior. Already running processes retain old code until restarted.
- Sources:
  - [2026-09-19-yt-dl-progress.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-09-19-yt-dl-progress.md) (SHA-256 `68b9d00a7eec`; 2 alias(es), all retained in [sources.json](../sources.json)).

## local-fixture-mtime-after-writes

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: sparse size fixture reports current date instead of expected historical date
- Applicability: Filesystem tests asserting modification time after writing/truncating files.
- Diagnostic checks: Check operation order: writing after utime changes mtime.
- Remedy: Assign the fixture timestamp after all file writes and sparse truncation.
- Verification evidence: Six focused tests passed after reordering; broader run retained only its known unrelated vault failure.
- Limitations: A sparse fixture verifies size/date logic, not storage consumption or media contents.
- Sources:
  - [2026-09-27-daily-size-sparse-fixture-mtime.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-09-27-daily-size-sparse-fixture-mtime.md) (SHA-256 `a477a948aec5`; 2 alias(es), all retained in [sources.json](../sources.json)).

## local-fixture-stage-preconditions

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: merge test fails ff-only safety stage before reaching intended normal merge; fixture main and remote have one unique commit each
- Applicability: Multi-stage Git workflow tests where a safety prerequisite and intended merge behavior need independent fixtures.
- Diagnostic checks: Inspect disposable branch graph and ahead/behind counts at each helper stage.; Confirm the failure occurred at the intended boundary.
- Remedy: Establish the required fast-forward main update before constructing feature divergence; preserve the separate divergence-refusal safety test.
- Verification evidence: Disposable graph confirmed 1/1 main divergence; corrected defining test and complete 32-test suite passed.
- Limitations: Do not weaken a safety assertion to make a later-stage behavior test pass. All probes used disposable repositories.
- Sources:
  - [2026-10-05-worktree-merge-fixture-divergence.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-10-05-worktree-merge-fixture-divergence.md) (SHA-256 `111610a2e1bd`; 1 alias(es), all retained in [sources.json](../sources.json)).

## local-generic-artifact-order-fallback

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: concat list-only fails on prior generic output without creation_time
- Applicability: Mixed directory contents where recognized camera names require capture timestamps but older generic files remain eligible.
- Diagnostic checks: Test an existing unrelated output in the source directory.; Use explicit --clips selection for intended inputs.
- Remedy: Keep generic filenames eligible with a deterministic position after recognized timestamped files; apply capture metadata requirements only where the naming contract needs them.
- Verification evidence: New fallback and pair-selection regressions passed; real full directory list-only succeeded with 22 videos and the generic output last.
- Limitations: Do not silently accept malformed recognized camera timestamps. Source and earlier output remain unchanged.
- Sources:
  - [2026-09-28-concat-existing-output-capture-time.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-09-28-concat-existing-output-capture-time.md) (SHA-256 `f16d8228eb64`; 2 alias(es), all retained in [sources.json](../sources.json)).

## local-git-short-revision-arguments

- Status: **verified_workaround**; root-cause confidence: **confirmed**; verification scope: **workaround**.
- Symptoms: git rev-parse --short HEAD @{upstream} says Needed a single revision
- Applicability: Read-only local/upstream SHA verification after delivery.
- Diagnostic checks: Check each command argument against rev-parse single-revision short mode.
- Remedy: Resolve HEAD and quoted upstream separately and compare their outputs.
- Verification evidence: Failed command was read-only and push/status already showed clean tracking; the report records the corrected separate invocation.
- Limitations: This command correction alone is not evidence of fresh remote equality; run both checks and remote comparison when required.
- Sources:
  - [2026-09-28-post-push-rev-parse-arguments.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-09-28-post-push-rev-parse-arguments.md) (SHA-256 `5a6e510f6ac4`; 2 alias(es), all retained in [sources.json](../sources.json)).

## local-media-eligibility-before-selection

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: generic browser title or empty-player placeholder hides valid Spotify fallback; no eligible player leaves stale text/cache
- Applicability: Media status helpers selecting from real tracks and generic dashboard metadata.
- Diagnostic checks: Test structured artist/title and title-only variants.; Test fallback and cache clearing when the first source becomes ineligible.
- Remedy: Apply explicit eligibility at metadata read before selection/control validation. Exclude narrowly known placeholder representations while retaining real title-only tracks and clearing state when nothing qualifies.
- Verification evidence: 29-test filter suite and later 36-test placeholder suite passed; deployed bytes matched source and live Spotify fallback rendered.
- Limitations: The title-format heuristic in the earlier report was deliberately permissive and later superseded by source identity. Placeholder state was fixture-verified, not present in final live observation.
- Sources:
  - [2026-09-19-now-playing-width.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-09-19-now-playing-width.md) (SHA-256 `949a5aa25daa`; 2 alias(es), all retained in [sources.json](../sources.json)).
  - [2026-09-24-flavibot-empty-state.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-09-24-flavibot-empty-state.md) (SHA-256 `f3ec0efdabe3`; 2 alias(es), all retained in [sources.json](../sources.json)).

## local-native-handoff-and-safe-builtins

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: valid final Markdown artifact link triggers redundant continuation; restricted next/iter code raises NameError on StopIteration; serial fixture IO exhausts compiler allowance
- Applicability: Pre-freeze benchmark infrastructure calibration.
- Diagnostic checks: Test explicit native final-link variants and restricted standard Python exception behavior.; Measure request-level IO overhead using development trials.
- Remedy: Provide confined batch IO, recognize calibrated final Markdown links and include safe standard exception classes consistent with allowed iterators. Preserve original attempts/charges and resume only unused stages.
- Verification evidence: Defining regressions and real CLI integration passed before freeze; both development rounds stayed charged and round-two handoffs completed.
- Limitations: Later held-out em-dash/multiline heading variants remained unrecognized and downstream unmeasured. Do not apply pre-freeze fixes retroactively to frozen scored records.
- Sources:
  - [2026-10-03-metaprompt-selection-validation.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-10-03-metaprompt-selection-validation.md) (SHA-256 `21607fa9f53f`; 2 alias(es), all retained in [sources.json](../sources.json)).

## local-optional-metadata-diagnostics

- Status: **verified_workaround**; root-cause confidence: **confirmed**; verification scope: **workaround**.
- Symptoms: jq Cannot iterate over null; requested_formats absent from sidecar
- Applicability: Ad hoc diagnostics inspecting optional downloader metadata fields.
- Diagnostic checks: Check field presence before iteration.; Identify required top-level fields for the actual verification task.
- Remedy: Query required top-level ID/title/duration or provide a null-safe default for optional arrays.
- Verification evidence: The narrowed jq query avoids requested_formats and the integration checker does not depend on that optional field.
- Limitations: An optional inspection failure is not a failed download or proof of malformed required metadata.
- Sources:
  - [2026-09-18-yt-dl-metadata-inspection.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-09-18-yt-dl-metadata-inspection.md) (SHA-256 `a281ce69cd03`; 2 alias(es), all retained in [sources.json](../sources.json)).

## local-renamed-command-identity

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: copied helper help advertises obsolete command name; retained skill metadata test still expects old display identity
- Applicability: Copying or retaining a command/skill under a new authorized identity.
- Diagnostic checks: Assert exact public help name and discovery metadata.; Keep behavioral preservation assertions separate from identity assertions.
- Remedy: Update residual compound command strings and authorized metadata assertions while preserving behavior tests.
- Verification evidence: Installed helper help and exact-name regression passed; retained compiler suite passed 12 tests after identity-only updates with integration/helper checks also green.
- Limitations: Broad token replacement does not guarantee compound command identity. Identity migration alone is not behavior proof.
- Sources:
  - [2026-08-19-design-skills-timer-copy-rename.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-08-19-design-skills-timer-copy-rename.md) (SHA-256 `ff6f1e5780cc`; 2 alias(es), all retained in [sources.json](../sources.json)).
  - [2026-10-03-metaprompt-integration-validation.md](/home/example/linux-config/.worktrees/vps-aws-bootstrap-prompt/docs/postmortem/2026-10-03-metaprompt-integration-validation.md) (SHA-256 `21c81fbdab07`; 2 alias(es), all retained in [sources.json](../sources.json)).

## local-malformed-persistence-fixture

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: schema-drift rejection test fails during fixture setup before the loader assertion; guarded writer correctly rejects a malformed column intended as loader input.
- Applicability: Tests that must manufacture invalid persisted input to exercise a loader or migration rejection boundary.
- Diagnostic checks: Locate the first failing stack frame and check whether fixture setup reaches the intended loader assertion. Separate guarded production writes from isolated test-only invalid-input construction.
- Remedy: Construct deliberately malformed persisted input through a raw serializer in the isolated fixture, then assert that the production loader rejects it; retain the guarded writer for normal use.
- Verification evidence: The corrected schema-drift fixture reaches `Book.load` and its rejection assertion passes; `python3 -m unittest discover -s tests -p test_finance.py -v` passed all 15 tests.
- Limitations: Use a raw serializer only in disposable test fixtures designed to produce invalid persisted data. Do not weaken production writes or loader validation. Unit-test evidence does not establish LibreOffice calculation or live workbook behavior.
- Sources:
  - [2026-10-05-tracker-schema-test.md](/home/example/Documents/expenses/docs/postmortem/2026-10-05-tracker-schema-test.md) (SHA-256 `3c206245e81d`; 1 alias, retained in [sources.json](../sources.json)).

## local-validated-fixture-assignment-order

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: Pydantic validate_assignment fixture fails with turn end precedes start before intended DST assertion.
- Applicability: Test fixtures changing interdependent fields on models with assignment-time cross-field validation.
- Diagnostic checks: Check validate_assignment and the first failing fixture assignment.; Evaluate intermediate field combinations against the model invariant.
- Remedy: Keep every intermediate assignment valid: clear an optional end before moving start, then set the new end, or construct a fully validated replacement. Preserve production validators and intended assertions.
- Verification evidence: Corrected DST fixture reaches elapsed-time and Unknown-mix assertions. Final frozen-tree verification: 101 pytest tests, mypy 16 modules, Ruff/build and 47 smoke checks passed.
- Limitations: This verifies fixture construction and the tested report behavior; it does not establish live service activation. Optional-field clearing applies only where the model contract allows None.
- Sources:
  - [2026-10-06-burn-dst-fixture-order.md](/home/example/coding/track-codex-sessions/docs/postmortem/2026-10-06-burn-dst-fixture-order.md) (SHA-256 `8f9b4252cb91`; 1 alias retained in [sources.json](../sources.json)).

## local-rg-windowed-match-highlighting

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: a bounded highlighted excerpt still takes seconds on a dense single-line match; a matched trailing carriage return disappears from the displayed text.
- Applicability: CLI search renderers consuming ripgrep JSON byte offsets for a clipped decoded excerpt.
- Diagnostic checks: Benchmark a warm 160,000-match synthetic line; inspect which submatches trigger UTF-8 prefix decoding. Exercise a matched trailing CR and a long Unicode prefix in a real PTY.
- Remedy: Calculate the excerpt's byte boundaries once, stop ordered submatch processing past the window and decode only window-relative slices. Remove only the added newline, preserve decoded CR, and remap offsets after escaping controls before adding ANSI.
- Verification evidence: Dense-match defining test timed out at 5s before correction; afterward 160,000 matches took 0.392s (independent review 0.354s). All 29 tests and six installed PTY/option/performance checks pass; real picker Enter/Esc preserve safe selection/cancellation.
- Limitations: This bounds highlight-offset work, not rg scanning/JSON parsing. Terminal emoji-cell widths vary by font; complete resume commands can wrap. Runtime evidence uses synthetic histories.
- Sources:
  - [2026-10-06-codex-search-output-readability.md](/home/example/linux-config/docs/postmortem/2026-10-06-codex-search-output-readability.md) (current reviewed hash retained in [sources.json](../sources.json)).

## local-codex-search-json-boundary

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: malformed payload type causes TypeError; JSON unpaired surrogate causes UnicodeEncodeError; raw cwd terminal controls; BrokenPipeError caught as OSError
- Applicability: Streaming local JSONL search caches and terminal resume commands.
- Diagnostic checks: Inject non-string discriminants and isolated surrogates next to valid records.; Exercise cwd controls and an early-closing output consumer.
- Remedy: Validate discriminant types, skip per-record encoding errors, reject non-printable resume paths, and catch/flush BrokenPipeError before OSError.
- Verification evidence: All four defining regressions observed RED then passed; complete suite 22/22 GREEN.
- Limitations: Synthetic code evidence does not establish support for every historical Codex format.
- Sources:
  - [2026-10-06-codex-search-malformed-records.md](/home/example/linux-config/docs/postmortem/2026-10-06-codex-search-malformed-records.md) (SHA-256 `5d3fefff3238`; reviewed in [sources.json](../sources.json)).

## local-fzf-ui-stream-and-resume-fixture

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: real fzf picker is invisible while selection stubs pass; real-resume fixture wrongly asserts source byte immutability
- Applicability: CLI wrappers capturing a selected row from an interactive fzf subprocess.
- Diagnostic checks: Emit stderr from a defining picker stub.; Run real fzf Escape/Enter on synthetic history and inspect real Codex /status without a prompt.
- Remedy: Capture fzf stdout only; inherit stderr for the UI. Assert source immutability for search, not for the actual resumed application lifecycle.
- Verification evidence: Stderr regression RED/GREEN; 22 tests pass; live fzf cancel/select exit 0; actual saved messages and correct UUID/cwd shown in Codex with zero token use.
- Limitations: Live checks use synthetic logs and temporary fzf, not private history or a permanently installed fzf.
- Sources:
  - [2026-10-06-codex-search-picker-ui.md](/home/example/linux-config/docs/postmortem/2026-10-06-codex-search-picker-ui.md) (SHA-256 `9646e1b4d92a`; reviewed in [sources.json](../sources.json)).

## local-terminal-color-test-environment

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: Forced ANSI assertion fails when the test runner inherits NO_COLOR although product correctly suppresses color.
- Applicability: Terminal renderer tests whose output is controlled by inherited color environment variables.
- Diagnostic checks: Inspect NO_COLOR before interpreting an ANSI assertion failure. Exercise forced color and explicit no-color as independently controlled test environments.
- Remedy: Clear NO_COLOR in the color-enabled fixture; retain a separate NO_COLOR suppression test. Do not weaken production environment handling to satisfy a contaminated fixture.
- Verification evidence: The corrected fixture and separate NO_COLOR case passed in 28 focused tests and the 126-test full suite; installed NO_COLOR also suppressed explicit color requests.
- Limitations: A fixture repair does not alone prove terminal readability or live activation; those require separate rendered and installed checks.
- Sources:
  - [2026-10-06-burn-terminal-readability.md](/home/example/coding/track-codex-sessions/docs/postmortem/2026-10-06-burn-terminal-readability.md) (SHA-256 `74fdcb77a95a`; 1 alias, retained in [sources.json](../sources.json)).

## local-codex-effective-isolation-overrides

- Status: **verified_workaround**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: quoted CLI dotted MCP keys report invalid transport; empty MCP table retains inherited servers.
- Applicability: installed Codex CLI 0.160.1 isolated recap and configuration probes.
- Diagnostic checks: inspect effective config/read, hooks/list, per-server enabled flags, and every effective tool-catalog carrier.
- Remedy: use validated plain dotted MCP names, disable each server and all execution/integration features explicitly, then verify before inference. Never assume an empty table replaces inherited configuration.
- Verification evidence: strict no-inference probe exited 0; no hooks; all servers disabled. Synthetic localhost catalog contained no shell/web/MCP tools and made zero upstream requests.
- Limitations: generic Code Mode wrapper remains advertised, but its disabled host reports fail-closed. Existing bubblewrap warning is unresolved; no real generation verified here.
- Sources:
  - [2026-10-07-codex-recap-runtime-probe.md](/home/example/linux-config/docs/postmortem/2026-10-07-codex-recap-runtime-probe.md) (SHA-256 `85c19fb97675`; see [sources.json](../sources.json)).

Codex also requires a regular model instructions file and projects
`tools.update_plan` out of its typed config response. Verify that supplementary
field in the highest-priority raw layer; never replace direct effective
security checks with the arguments you passed.

## local-cache-chmod-ctime-fixture

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: Cache reuse assertions fail only on ctime, with bytes, mtime and inode unchanged.
- Applicability: Private caches that call chmod while validating reusable files.
- Diagnostic checks: Compare each stat field and content; inspect permission-hardening calls.
- Remedy: Assert stable bytes, mtime and inode and required permissions for cache reuse; retain full source immutability assertions.
- Verification: Eight new index tests and 29 legacy CLI tests pass after correcting the cache-only assertion.
- Limitations: Does not permit ignoring changed source metadata or skipping permission checks.
- Source: [Recent index fixture](../../../../docs/postmortem/2026-10-07-codex-recent-index-fixture.md).

## local-dunst-stacked-script-state

- Status: **verified_workaround**; root-cause confidence: **confirmed**; verification scope: **workaround**.
- Symptoms: Dunst history recall played after a silent duplicate despite always_run_script=false
- Applicability: Dunst 1.9.2 scripts with native duplicate stacking and notification history.
- Diagnostic checks: Inspect queues_stack_duplicate transfers of script_run. Separate ordinary sounded history from a silently replaced duplicate object.
- Remedy: Preserve native stacking and global false; test/document that silently stacked replacements may sound once on later display instead of promising all history is silent or deduplicating text.
- Verification evidence: Actual private-daemon tests passed completion/approval, immediate duplicate, ordinary history and stacked-history cases with fake mpv.
- Limitations: Native state is unchanged; a previously silent stacked object can sound on history recall or restoration. Audio acceptance remains manual.
- Source: [Dunst fixture startup](/home/example/linux-config/docs/postmortem/2026-10-07-dunst-fixture-startup.md) (SHA-256 `0ecc5a5310ac`).

## local-second-brain-runtime-module-inventory

- Status: **verified_fix**; confidence: **confirmed**; verification scope: **code**.
- Symptoms: `chezmoi runtime package source is incomplete` after extracting a runtime module.
- Applicability: Second Brain Python modules installed through the timer helper.
- Diagnostics: Compare source `.py` filenames to `RUNTIME_MODULE_NAMES` and source directives in `scripts/executable_setup-second-brain-timer`; run timer installation fixtures.
- Remedy: Include the module in the explicit manifest in the same change. Keep strict inventory validation.
- Verification: Four existing installer tests failed before the addition; all 72 session tests passed afterward.
- Limitations: Synthetic installation does not establish live activation.
- Source: [Session review module manifest](/home/example/linux-config/docs/postmortem/2026-10-08-session-review-module-manifest.md).


## local-shortcut-stored-text-verification

- Status: **verified_fix**; confidence: **confirmed**; verification scope: **code**.
- Symptoms: absolute executables with arguments route as file paths; stored fish backticks gain backslashes.
- Applicability: shortcut routing and template/fish string encoding.
- Diagnostics: test absolute executable requests; compare stored `abbr --show` text in isolated fish without executing expansions. Syntax and idempotence alone can conceal changed strings.
- Remedy: multiword values are commands unless the whole value is an existing path; retain backticks without extra escaping inside fish double quotes.
- Verification: defining RED regressions preceded fixes; 19 shortcut tests, syntax and installed-file checks passed.
- Limitations: mapped commands were never executed; conditions remain host-specific and template-delimiter input has its own guard.
- Source: [Fish alias completion checks](/home/example/linux-config/docs/postmortem/2026-10-08-fish-alias-completion-checks.md).

## local-digest-provider-check-contract

- Status: **verified_fix**; confidence: **supported**; verification scope: **runtime**.
- Symptoms: Repeated `invalid_summary` classified as `invalid digest check`, with other recaps succeeding.
- Applicability: Provider schemas that permit values rejected by the local output validator.
- Diagnostics: Inspect safe field types/counts and the local error category. Compare emitted schema constraints with validation; do not log private model text.
- Remedy: Apply the existing lowercase kebab-case check-key pattern and nonblank bounded check-text contract to generation; state key rules in the prompt. Keep local validation strict.
- Verification: The inference-boundary contract test failed before repair; 80 session tests pass afterward. Installed default review exited 0 with five recaps, including the previously failing recap.
- Limitations: The exact earlier private invalid value was not retained, so its field-level cause is supported rather than independently reconstructed; unrelated model failures remain possible.
- Source: [Live session recap validation](/home/example/linux-config/docs/postmortem/2026-10-08-recent-session-review-live-check.md).

## local-picker-live-headline-integration

- Cached-fixture diagnostic: preserve ready cached states during synthetic startup. Verify opening titles and exact resume with zero inference workers; retain uncached live replacement checks separately.
- Cached-fixture evidence: startup previously overwrote ready ID1 and raced the initial assertion. Corrected real-fzf fixture and all 98 search tests pass (38.034s, exit 0).
- Additional source: [Cached fixture startup race](/home/example/linux-config/docs/postmortem/2026-10-08-title-progress-cached-fixture-race.md).

- Additional diagnostic: compare picker start and cache completion time before treating a transient generic label as a missed update.
- Additional runtime evidence: authenticated fzf state confirmed the exact reported row had its AI title after a recap completed 28 seconds from opening. No provider calls or selection changes were made during diagnosis.
- Additional source: [Guardian generation delay](/home/example/linux-config/docs/postmortem/2026-10-08-guardian-title-generation-delay.md).

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: Guardian review persists after recap arrives; ready headline exists while live row keeps its fallback; static rendering passes.
- Applicability: Recent-session pickers substituting AI headlines for generic native titles.
- Diagnostic checks: Compare active rows, recap metadata and installed source. Exercise real reloads with synthetic workers. Test stable-directory and old-title-only queries separately.
- Remedy: Publish current headlines on each status update. Retain query text and track selection while matching; allow normal re-filtering and safe zero-match Enter.
- Verification evidence: Defining live replacement RED preceded correction; 93 search tests and source/installed real-fzf fixtures pass, including exact UUID resume and worker cleanup.
- Limitations: Synthetic workers make no provider calls. Already-open processes need one reopen; missing recaps retain native titles.
- Source: [Guardian titles frozen after recap](/home/example/linux-config/docs/postmortem/2026-10-08-guardian-titles-frozen-after-recap.md).

## local-descendant-exit-observation

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: owned descendant remains R immediately after group cancellation while its leader is already reaped.
- Applicability: Linux cancellation fixtures observing process-group signals.
- Diagnostic checks: confirm owned group receives SIGTERM/SIGKILL and the leader is reaped; distinguish an immediate proc-state race from a surviving child; handle disappearance around the direct read.
- Remedy: retain immediate leader absence and bound observation of the owned child disappearing or becoming Z. Fail at the deadline with its last state; leader wait cannot reap grandchildren.
- Verification evidence: focused real subprocess cancellation and all98 search tests pass with a one-second observation bound that still rejects a running child.
- Limitations: synthetic Linux subprocesses; fixture correction does not establish live provider teardown or change production wait semantics.
- Source: [Descendant exit observation race](/home/example/linux-config/docs/postmortem/2026-10-08-title-progress-descendant-exit-race.md).

## local-less-prompt-control-syntax

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: less prompt hides refresh/search labels while the key works and CLI unit tests pass.
- Applicability: custom less prompts, including bat-wrapped viewers.
- Diagnostic checks: inspect the actual rendered PTY prompt; consult the less PROMPTS grammar.
- Remedy: escape reserved prompt characters or use fixed text without question marks, colons, periods, percent signs and backslashes. Assert visible controls in a real PTY.
- Verification evidence: source and installed real bat/less fixture pass after RED prompt assertion; r discovers new work and generates a missing recap after zero preview; Space/q remain normal. All109 session tests pass.
- Limitations: disposable sources and fake inference; provider availability/live recap generation are not claimed.
- Source: [Refresh controls disappeared from less prompt](/home/example/linux-config/docs/postmortem/2026-10-08-review-refresh-less-prompt.md).

## local-fzf-serialized-reload-acknowledgement

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: Priority reload restores a different UUID despite a retained query or --track.; A saved focus overrides a later visible selection.; cannot confirm updated selection after an action executed but its HTTP reply was lost.; Late restoration POST raises connection refused during normal cancellation.
- Applicability: Interactive fzf pickers that reload reordered rows and preserve a selected stable UUID, including fzf 0.44 callback contracts.
- Diagnostic checks: Exercise reordered reloads with real fzf and inspect current UUID/query plus capture, load and executed revision acknowledgements.; Deliver reload/restoration actions but deliberately lose their HTTP replies; distinguish uncertain delivery from process exit.; Select a different visible UUID after restoration and confirm Enter accepts that UUID; synchronize synthetic updates to observed selection.
- Remedy: Serialize immutable row generations. Capture UUID before reload, let the synchronous load callback publish its revision-bound restoration action without calling HTTP, and send it from the parent. Wait for an acknowledgement written by the executed fzf callback, retain active input and never replay an uncertain position action. Accept only the visible UUID and reap children after normal cancellation.
- Verification evidence: Defining real-fzf lost reload/restoration reply fixtures observed RED, then passed with exact UUID/query and cleanup. The actual source CLI passed three complete Guardian append/rename, cached-priority and newest-first repetitions. Visible-only acceptance regression passed. Final source suite passed 122 tests in 69.796s; protected refresh completed and the matching installed actual-CLI fixture passed live/cache/recent modes with exact UUID/cwd, zero added cached calls and complete child/temp cleanup.
- Limitations: Runtime evidence uses source and installed CLI with disposable sessions and synthetic inference, not provider/private history. Fixed-query identity is covered; simultaneous query edits during load-time positional restoration were not independently proved. Enter accepts the visibly supplied UUID but does not establish interleaved highlight intent. The environmental cause of short HTTP transport delay is unknown; verify supported actions against the actual fzf version.
- Source: [Codex priority refresh](/home/example/linux-config/docs/postmortem/2026-10-09-codex-priority-inspection.md) (SHA-256 `55a2a381970a`; reviewed in [sources.json](../sources.json)).

## local-picker-metadata-first-readiness

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: Recent picker never reaches fzf while scanning old archives; malformed-record warnings repeatedly overwrite its terminal; another indexer holds startup behind its lock.
- Applicability: Recent-session terminal pickers whose first rows need identity metadata while text/AI evidence can arrive later.
- Diagnostic checks: Hold the archive lock on both cold and cached fixtures; delay source extraction; assert the actual listener and usable UUID rows appear before indexing finishes. Test malformed neighbors, absent source directories, pending dialogue and complete-discovery cleanup separately.
- Remedy: Read validated cached metadata without the archive lock or use bounded native headers/title tails. Mark missing dialogue explicitly pending, defer inference/manual requests until indexing, preserve seed rows through bounded background passes, and prune recap caches only after complete discovery. Send diagnostics to private disposable storage; default to concise in-UI progress/accuracy notices and bounded explicit details.
- Verification evidence: Defining startup, pending-recap, unreadable/discovery and title-budget checks observed RED then GREEN. Source and installed actual CLI/real-fzf fixtures open cold/cache/locked/malformed cases within 2s, resume exact UUID/cwd, preserve source bytes and reap children. Native installed history showed 199 usable rows in 1.968s and Escape cleaned up with summaries disabled.
- Limitations: Initial rows/activity/titles are preliminary and capped; budgets are checked between sources, so one large extraction/directory listing can exceed them after startup. Full text search and explicit rebuild retain full scans. Runtime startup checks call no provider. Inference substitution fixtures must keep native inventory, canonical cache and title metadata consistent; retry bounded GET observation, but do not replay uncertain position POSTs.
- Source: [Codex picker archive startup](/home/example/linux-config/docs/postmortem/2026-10-09-codex-picker-archive-startup.md).

## local-dunst-supported-scaled-sizing

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: Dunst ignores geometry/notification_height and popup width differs from configuration.
- Applicability: Dunst 1.9.2/X11 with automatic HiDPI scaling.
- Diagnostics: Check installed settings and startup warnings; measure actual drawn window after bounded readiness polling, including DPI and frame pixels.
- Remedy: Use width, height (maximum), origin, offset and notification_limit. Account for desktop scaling rather than treating logical width as physical pixels.
- Verification: Refresh/activation and five focused tests passed. At Xft.dpi=135, supported width 169 rendered 250x270 and width 347 rendered 501x134; removed-sizing warnings absent.
- Limits: Content controls height; fixed ratio is not guaranteed. Values depend on DPI and frame. Other legacy settings remain outside scope.
- Source: [Dunst ignored sizing](../../../../docs/postmortem/2026-10-13-dunst-ignored-sizing.md).

## ext-libvirt-explicit-key-count

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: Headless restored login fails immediately after successful console detection without reaching the secure password prompt.
- Applicability: libvirt-python virDomain.sendKey callers passing explicit nkeycodes and flags.
- Diagnostic checks: Inspect the installed Python signature and C override, not just virsh screenshot success. Verify explicit nkeycodes equals the nonempty keycode list length; test single keys, Shift chords and whole-input validation.
- Remedy: Pass len(keycodes) as the fourth argument and flags as the fifth; retain key encoding, hold time, input validation, worker deadlines and credential redaction.
- Verification evidence: Strict key-count RED/GREEN passes for ordinary keys, Shift chords and newline with no partial invalid input. Operator subsequently reached the secure password prompt; read-only screenshot shows the complete readiness command and output. This verifies the rejected-key-count path advanced; no complete login receipt or service acceptance is claimed.
- Limitations: Native key delivery is supported by runtime evidence, but post-password OCR failed. Full authenticated acceptance and the new calibrated-frame transport still need a live verified receipt.
- Source: [Restored console acceptance](/home/kevin/coding/triway-nextjs/docs/postmortem/2026-10-19-headless-console-acceptance.md).

## ext-calibrated-console-evidence

- Status: **activation_pending**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: A visible post-password readiness nonce is misread by OCR and the headless test times out.
- Applicability: Machine-generated evidence read through a native monospaced VGA screenshot, with exact nonce and checksum requirements.
- Diagnostic checks: Compare the captured frame visually with OCR without publishing private console contents. Distinguish screen recognition from input delivery and login predicates; test exact nonce, altered payload and checksum rejection.
- Remedy: Print clear/home and a fixed calibration alphabet in normal monochrome output. Read same-frame glyph masks exactly; keep ordinary prompts on OCR and preserve downstream nonce, checksum, identity and checklist validation. Cap dimensions before full-frame allocation and name only trusted failure stages.
- Verification evidence: Actual saved frame contains complete command and standalone marker while PSM6/11/3, DPI and integer scaling misread characters. Synthetic calibrated frames roundtrip through the actual report decoder and reject wrong nonce, payload and checksum. Focused107 tests/one skip, full infra434/two skips and app48 pass; scoped system-Python mypy passes3 files.
- Limitations: New calibrated output has not been exercised by a live authenticated run. Requires uniform bright-on-dark glyph cells at clear/home, at most4096x2160 and4,194,304pixels; unsupported/incomplete frames block. Startup warnings and full server/GNOME recovery remain separate. Calibration alone is not authentication.
- Source: [Restored console acceptance](/home/kevin/coding/triway-nextjs/docs/postmortem/2026-10-19-headless-console-acceptance.md).

## ext-console-prompt-cursor

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: A viewer-visible fresh login prompt times out when OCR appends a mark for its blinking underline cursor.
- Applicability: Ordinary VGA login/password prompt recognition before local restored-account acceptance.
- Diagnostic checks: Compare cursor-on/off native screenshots privately and inspect only known prompt suffixes. Verify actual worker OCR; isolate cursor pixels before changing OCR preprocessing or nonce validation.
- Remedy: Accept the exact ordinary prompt label/colon with at most one trailing horizontal cursor (em dash, underscore, hyphen) and horizontal whitespace. Keep username/shell text and multiple marks blocked; preserve exact machine nonce/checksum gates.
- Verification evidence: Two720x400 native frames differ only in9x2 cursor pixels. Same cursor-on frame: old predicate false, new true. Three defining RED/GREEN parser/integration/actual-Tesseract raster tests pass;87 focused and471 infra/two skips pass, mypy and independent review pass.
- Limitations: Ordinary prompt code fix only. Unknown OCR suffixes block. No real guest input or authenticated login/server/GNOME acceptance was performed; native private captures removed.
- Source: [Restored startup and prompt incident](/home/kevin/coding/triway-nextjs/docs/postmortem/2026-10-20-restored-login-startup-prerequisite.md) (SHA-256 f2df6f5e846e43055f3d9bbbfb2c6c3c48725101540f58b08a9227b4d707c8e4).

## local-dunst-replace-notification-id

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: Dunst stack-tag replacement allocates new notification IDs.
- Applicability: Helpers that must edit the current notification in place.
- Diagnostic checks: Compare returned IDs while the popup is active; history deduplication alone does not establish identity.
- Remedy: Capture notify-send --print-id and reuse --replace-id under the existing caller lock; tolerate delivery failures.
- Verification evidence: Live Redshift calls reused 109/109 at unchanged 3000 K; six controller tests passed after defining RED, including malformed saved notification IDs.
- Limitations: Expiry or daemon restart may allocate a new ID; subjective animation was not inspected.
- Source: [Redshift notification identity](../../../../docs/postmortem/2026-10-20-redshift-notification-id.md) (SHA-256 `740c8dbad026eb73c5007af6139d211f1de0339142ee373767fc8f1899691cd1`).


## local-i3-probe-ipc-unicode

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: An i3 monitor probe waits forever for an acknowledgement; workspace cleanup creates names containing literal Unicode escapes.
- Applicability: Live i3 shortcut probes subscribing to IPC events and restoring Unicode workspace names through command text.
- Diagnostic checks: Distinguish binding events from later mutable focus. Inspect monitor reply semantics and compare restored exact workspace names and visible outputs.
- Remedy: Use raw IPC when explicit subscription readiness is required: i3-msg monitor mode discards the acknowledgement. Send literal UTF-8 names in i3 command text, disable auto-back-and-forth for cleanup, and put setup inside cleanup coverage.
- Verification evidence: Final XTest probe exited 0 for both Alt keys with 1/2/0, recording Mod1 bindings and workspace focus events; restored visible workspaces 10/3/1 and focus 3. No escaped-name workspace remained.
- Limitations: Corrects the diagnostic probe; no keyboard mapping change or physical firmware acceptance is established. The default sandbox still cannot reach X11.
- Source: [Keycode 108 desktop probe](../../../../docs/postmortem/2026-10-20-keycode-108-x11-access.md).

## local-video-rotation-fixture-metadata

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: rotation pixels remain unchanged even with an automatic orientation filter.
- Applicability: FFmpeg MP4/MOV fixtures for GStreamer orientation.
- Diagnostics: assert ffprobe display-matrix side data before interpreting pixels; trace image-orientation tags. FFmpeg rotation degrees have the opposite sign from GStreamer tags.
- Remedy: fixture remux uses input `-noautorotate -display_rotation`, then verifies metadata. Initialize GTK with a usable X11 display before creating gtksink.
- Verification: matrix90 produced rotate-270; baseline renderer failed six metadata cases and current focused seven-test suite passed.
- Limitations: synthetic pixels do not establish every personal clip; two local samples were verified separately. Xvfb needs scoped X11 access here and lacks DRI2.
- Source: [orientation fixture incident](/home/kevin/linux-config/docs/postmortem/2026-10-20-orientation-test-gtk-init.md) (SHA-256 `b5450bc880ee68896d17866fb8ff89eb462e5a2c6d6f903129d420b0cffcf93e`).


## ext-delayed-guest-password-readiness

- Status: **unresolved**; confidence: **hypothesis**; scope: **runtime**.
- Symptoms: fresh automated readiness fails54s after password input; manual same-password login and normal user session work. Earlier90-minute prompt delay cannot alone explain recurrence.
- Applicability: console authentication followed by an exact interactive-login-shell challenge.
- Diagnostics: classify prompts/markers privately, record manual access separately, and independently check login flag, interactive flag and printf output inside the manual VM shell.
- Remedy: preserve completed image cache/manual session; do not repeat hashes, modify credentials, weaken exact gates or change timing without a reproducer. No verified remedy.
- Verification: failed frame shows login prompt/no readiness; operator manual login/use succeeds and later frame shows account shell prompt/startx-related output. Independent producer/decoder static review finds no confirmed mismatch. No guest keys or VM/account/cache changes by agent.
- Limits: shell-mode/printf results unavailable; key timing/chord or function-shadowing hypotheses unproven. Manual access is not automated acceptance.
- Source: [login-shell readiness](/home/kevin/coding/triway-nextjs/docs/postmortem/2026-10-21-login-shell-readiness.md) (SHA-256 `7c422ae8a36b`).

## local-kitty-explicit-os-window-font-sizing

- Status: verified_workaround; confidence: confirmed; verification scope: runtime.
- Symptoms: Kitty0.49.2 matched font action changed the other OS window in a two-window fixture.
- Applicability: monitor sizing requiring unfocused OS-window isolation.
- Diagnostics: compare actual `os_window_font_size` metrics before/after commands in multiple OS windows and separate instances.
- Remedy: no-UI kitten applies `boss._change_font_size` to explicit OS-window IDs; keep per-window baseline/last-applied state on the boss and interpret zoom using the previous output ratio.
- Verification: real12/19pt isolated fixtures passed both ratios, repeated returns, restart, zoom, restore and unfocused/cross-instance isolation. Live disposable i3 windows followed both side outputs and repeated main returns; service restart preserved existing metrics.
- Limitations: internal API version-sensitive; dispatch root cause unproved. Physical calibration remains manual; dedicated XID-targeted whole-workspace moves passed. Scoped deployment bypassed unrelated audio-mute refresh divergence without resolving it.
- Source: [Kitty monitor runtime](../../../../docs/postmortem/2026-10-22-kitty-monitor-probe-access.md); reviewed hash retained in sources.json.


## ext-console-readiness-diagnostics

- Status: **verified_fix**; confidence: **confirmed**; verification scope: **runtime** (diagnostic classification only).
- Symptoms: generic prelogin readiness timeout hides capture-versus-screen outcome; printed resume encourages an unchanged retry instead of inspection.
- Applicability: offline VM console readiness before any guest input.
- Diagnostics: retain only successful frame count, fixed last-screen class and stable read/prompt failure code; observe the actual native reader without keys and remove temporary frames.
- Remedy: keep exact login acceptance unchanged. Password/account-session hints only block input. Print normal-user open-proof as next_command and retain resume_command separately for after inspection.
- Verification:3 defining RED tests then daily22/full506 with2skips and helper mypy pass. Actual native probe reads1frame/session-like, console-session in0.893s with no keys; sanitized artifact independently reviewed.
- Limitations: hints never prove authentication; false positives only block. Historical failed frame unavailable. Root daily-run/login/report/server/GNOME remain pending. Native timing and credentials unchanged.
- Source: [Repeated console readiness timeout](/home/kevin/coding/triway-nextjs/docs/postmortem/2026-10-29-console-ready-timeout.md) (SHA-256 `8c8b179ea0c6b9d53e12664920f114a732b953a8876f413bc661a7b2b1abc383`).

## local-fish-keyword-abbreviation

- Status: **verified_fix**; confidence: **confirmed**; scope: **runtime**.
- Symptom/applicability: Fish3.7 lists an or abbreviation but skips its command-position expansion because or is a keyword.
- Diagnostic: capture the editable buffer in a real interactive PTY; enumeration is insufficient.
- Remedy: guard an anywhere/function abbreviation to a buffer containing only or and whitespace. Reload generated definitions in each existing shell.
- Verification: fixture RED/GREEN, installed PTY captures for standalone expansion and unchanged logical/argument or, and full refresh exit0.
- Limits: fresh command lines only; unguarded anywhere expansion breaks logical operators.
- Source: [or expansion incident](../../../../docs/postmortem/2026-10-29-or-abbreviation-expansion.md).

## local-i3blocks-config-properties

- Status: **verified_fix**; confidence: **confirmed**; scope: **runtime**.
- Symptoms/applicability: i3blocks1.4 rejects an arbitrary SHORTFMT config key and i3bar reports status-command exit.
- Diagnostic: run the installed scheduler against the actual config before refresh; pure layout tests do not exercise config parsing.
- Remedy: use supported config properties; keep custom display defaults inside the script. Finish focused regressions before live application; immediately remove rejected keys to recover an already affected bar.
- Verification: 62 i3blocks and13 Redshift tests passed, refresh/restart exited0, and live screenshots show recovered full calendar/compact clock and colored playback icons.
- Limits: physical laptop rendering untested; later i3blocks versions can differ. Hack Mono gives Unicode thin spaces a full character cell, so inspect actual spacing.
- Source: [Calendar format compatibility incident](../../../../docs/postmortem/2026-10-29-i3blocks-calendar-format.md).

Asymmetric i3block padding must be injected into i3bar JSON, not the i3blocks1.4 config: even border keys are rejected there. Native min_width includes border, border sizes scale with DPI, and a separator is still drawn before a later empty array entry. Verify the actual scheduler and shared wrapper before activation.

## local-i3-workspace-label-activation

- Status: **verified_workaround**; confidence: **supported**; verification scope: **runtime**.
- Symptoms: Renaming after reload can reapply output assignments; strict tree snapshots also count restarted i3bar dock windows.
- Applicability: Live workspace label updates with existing select/move shortcuts and private installed configuration.
- Diagnostics: Capture exact UTF-8 labels and numbered output/focus state; compare application XIDs separately from docks, then inspect rendered button width.
- Remedy: Rename labels before reloading their new assignment rules; guard exact installed edits. Use native minimum button widths for compact padding and account for those widths in adaptive status layout.
- Verification: 27 isolated real select/move keys passed; 32 original application windows retained workspace numbers. Output restoration retained current visibility/focus; final padding update preserved IDs/output/visibility/focus. 16 layout and one scheduler test plus live checkers passed.
- Limits: Physical firmware untested, padding varies with font/DPI, unrelated stale music-label assertion remains failing, default IPC still needs scoped approved execution.
- Source: [Workspace icon activation boundaries](../../../../docs/postmortem/2026-10-29-workspace-icons-activation.md).

## local-strategy-finite-detached-snapshots

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: Infinity survives in failed-candidate report parameters and changes to null after JSON serialization.; An unknown nested confluence property retains a caller object reference that can mutate completed report evidence.
- Applicability: Finite, serializable research-candidate snapshots recorded for both successful and failed trial evaluations.
- Diagnostic checks: Round-trip failed-candidate reports through JSON and mutate the original caller objects after creating a report.; Test unknown nested keys, nonfinite numbers and omitted optional values independently of finite but invalid candidate settings.
- Remedy: Snapshot only known scalar fields, reject unknown keys and nonfinite values before trials, omit undefined values, and copy supported nested fields. Keep finite invalid candidate evaluations counted as failed trials rather than silently dropping them.
- Verification evidence: Independent Infinity/JSON and nested-mutation reproducers exposed the boundary defects. Strict snapshots and detached confluence copies passed final 38 focused/167 full tests, typecheck/build and independent review; original assertions remained intact.
- Limitations: This is an explicit small schema, not a general object serializer or proof against every JavaScript object behavior. Code/fixture evidence does not establish a trading edge or external data fidelity.
- Source: [2026-10-29-strategy-input-boundaries.md](/home/kevin/coding/jay-tradingview/docs/postmortem/2026-10-29-strategy-input-boundaries.md) (SHA-256 `c886f914372c59dbd743f868e2994ddaa7da51e073093f79d38496e1ff926040`).

## local-json-zero-allocation-return

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: Multiplying a negative baseline return by zero allocation produces JavaScript negative zero, violating exact zero-exposure and JSON-round-trip equality assertions.
- Applicability: Numeric reports where zero allocation semantically means a cash-only zero return and deterministic JSON equality is required.
- Diagnostic checks: Use a losing baseline with zero allocation and assert positive zero plus JSON-round-trip equality.; Retain a nonzero-allocation loss case so a serialization repair cannot clamp genuine negative returns.
- Remedy: Return explicit positive zero only when allocation is zero; otherwise retain the signed baseline-return multiplication.
- Verification evidence: The first exposure/controller GREEN attempt passed36/38, with exact-zero and report-round-trip failures. The zero-allocation-only normalization then passed38/38 strategy and167/167 full tests, typecheck/build and independent exposure-formula review.
- Limitations: This normalizes a semantically zero result only; it is not a general numerical rounding policy and must not hide losses or other nonfinite values.
- Source: [2026-10-29-strategy-input-boundaries.md](/home/kevin/coding/jay-tradingview/docs/postmortem/2026-10-29-strategy-input-boundaries.md) (SHA-256 `c886f914372c59dbd743f868e2994ddaa7da51e073093f79d38496e1ff926040`).

## local-typescript-assertion-narrowing-guard

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: TypeScript reports Property error does not exist on type never in a fault branch after a typed Node assert.equal has already narrowed a discriminated union to its healthy case.
- Applicability: TypeScript smoke scripts combining assertion-function typings and an explicit discriminant guard on the same value.
- Diagnostic checks: Read the installed assertion signature and adjacent control-flow guard; distinguish a compiler narrowing error from a runtime accounting failure.; Confirm the fault guard remains reachable before narrowing and retain all financial/idempotence assertions.
- Remedy: Use the explicit fault guard as the status check and remove only the preceding redundant healthy assertion. Do not cast away the union, remove the fault throw or weaken unrelated checks.
- Verification evidence: The runtime fixture and179/179 full tests passed before typecheck failed at paper-smoke.ts:40 with TS2339. After removing one redundant assertion, fresh typecheck/build and delayed/zero-delay/plain/JSON smoke commands exited0; independent review reran12/12 broker tests and typecheck. Broker/test sources were unchanged; the full179-test pass preceded the CLI-only correction.
- Limitations: Evidence verifies the compiler/CLI boundary and synthetic accounting checks, not live broker behavior or actual market arrival. The full suite was not repeated after the one-line CLI correction.
- Source: [2026-10-29-paper-cli-narrowing.md](/home/kevin/coding/jay-tradingview/docs/postmortem/2026-10-29-paper-cli-narrowing.md) (SHA-256 `725aabbb802bbc807699aa8565becbe3cf9882881d9abddad84ce00124f32777`).

## local-history-raw-window-provenance

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: Aggregate snapshot rejects newest-page oldestRawTime after older windows are appended; Short normalized candle arrays can falsely imply provider exhaustion after invalid-candle omission
- Applicability: Paginated historical market-data loaders whose normalization can omit provider observations and whose immutable cache stores aggregate and per-window provenance.
- Diagnostic checks: Track raw timestamp cursor and explicit provider exhaustion before OHLC omission rather than deriving completion from normalized count.; Check per-window cursor chains, count sums, warnings, request bounds and aggregate metadata against the actual combined bars.; Validate versioned snapshots and fingerprints on offline reuse; preserve earlier schema files.
- Remedy: Retain raw cursor/exhaustion separately from normalized bars. Bound raw observations before normalization, keep aggregate oldest cursor coherent with all windows, preserve newest observation metadata, and publish only validated complete versioned snapshots without overwriting earlier observations.
- Verification evidence: Defining omission/cursor/provenance cases preceded the fix. Loader gate reached61 focused tests; shared276-test gate, typecheck and build passed. Ten frozen provider histories validated and reused offline twice with identical bounds/counts.
- Limitations: The evidence verifies loader and cached-observation contracts, not provider completeness, historical session arrival, executable prices or TradingView numerical parity. No financial experiment or final holdout ran.
- Source: [2026-10-29-history-window-provenance.md](/home/kevin/coding/jay-tradingview/docs/postmortem/2026-10-29-history-window-provenance.md) (SHA-256 `c34e53fdb1fab6df18c9f88d183e1f40e5ce3cd3551ac7a3af87dde661a0e6f8`).

## local-exclusive-provider-window-exhaustion

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: A nonempty Yahoo response exactly equal to exclusive endTime becomes NO_MARKET_DATA; A later boundary-only page can cause false maximum-history completion and publication
- Applicability: History paginators that treat a provider empty-data classification as exhaustion while applying exclusive end bounds.
- Diagnostic checks: Test daily and weekly quotes exactly equal to the exclusive end, not only strictly later timestamps.; Exercise a valid5000-candle first page followed by a nonempty boundary-only page and require an error with no published snapshot.; Keep truly empty terminal-page tests unchanged.
- Remedy: Reject nonempty observations at or after the exclusive end as INVALID_PROVIDER_DATA instead of translating them into empty history; propagate that failure through the existing paginator and preserve the immutable cache.
- Verification evidence: All three defining regressions failed before the minimal > to >= predicate correction.61 focused tests and the shared276-test gate passed with typecheck/build; the integrated case verifies two provider calls and no cache publication.
- Limitations: Offline provider fixtures establish the boundary/exhaustion contract only. The separate loopback permission failure needed scoped execution; the fix does not validate actual market performance, feed latency or historical completeness.
- Source: [2026-10-30-history-exclusive-boundary.md](/home/kevin/coding/jay-tradingview/docs/postmortem/2026-10-30-history-exclusive-boundary.md) (SHA-256 `3fa22dea01ffd8bea4be71699bb004b0a07a4afd52bfcd531bc4ea966337a867`).

## local-cli-plain-before-argument-validation

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: A CLI correctly rejects unsupported arguments but emits an emoji despite --plain because validation throws before parsed display flags are applied
- Applicability: Human-facing CLI entrypoints whose argument parser can throw before the normal output-mode assignment.
- Diagnostic checks: Exercise --plain together with a deliberately invalid argument before any data access.; Read display-mode initialization and catch/error formatting separately from the parser.; Distinguish restricted test-worker subprocess launch errors from the direct executable result.
- Remedy: Determine plain mode from raw display flags or the established plain environment option before validating arguments, then use the same mode in the error path. Keep invalid arguments rejected.
- Verification evidence: The direct paper-study command with --plain --open-test rejected final access with ASCII error output after initialization moved before parsing; focused15 tests and fresh typecheck passed. The temporary nested subprocess wrapper failed with EPERM and was not treated as application evidence.
- Limitations: This verifies error formatting and argument rejection only. It neither grants final access nor proves data loading, paper execution or subprocess permissions.
- Source: [2026-10-30-paper-source-path-lookup.md](/home/kevin/coding/jay-tradingview/docs/postmortem/2026-10-30-paper-source-path-lookup.md) (SHA-256 `f92f8c3559f3fe5c55ec5c8e19b7ac5f5cde3398403d3fb5aaca237c35a0e51a`).

## local-frozen-research-result-specification

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: Checksum-valid saved run drifts MA/config while its ID matches the frozen version; empty-message exception loses error classification; reuse ignores corrupted attempt journals.
- Applicability: Immutable experiment reports with frozen candidate/configuration and reserved attempts.
- Diagnostic checks: Change MA period, risk, initial cash, timeframe or seed and recompute checksum; load must reject. Throw an empty error and corrupt one journal envelope.
- Remedy: Compare complete resolved candidate/config to the frozen specification; classify errors by nullness; validate every journal checksum and claim/version/phase sequence before reuse.
- Verification evidence: Defining RED observed all three gaps; fixes passed33 focused and484 full tests, typecheck/build.
- Limitations: Checksums are not authentication against a malicious local writer; fixture evidence does not establish edge or provider parity.
- Source: [Confluence discovery and evidence validation](/home/kevin/coding/jay-tradingview/docs/postmortem/2026-10-30-confluence-source-discovery.md) (SHA-256 `ae885475754c0e771c643bf5a31c4dbfc1877acaa7bc7b8e67c1b28b82b22233`).


Indicator-loop extension: strict complete claim/result/metric fields and canonical folds, identical read/reuse journal/outcome/Markdown checks, resolved currency/default labels, frozen-end checks and safe newline append passed14 focused/528 full plus11/11 review. Source: [2026-10-30-indicator-loop-review.md](/home/kevin/coding/jay-tradingview/docs/postmortem/2026-10-30-indicator-loop-review.md) (SHA-256 `e66d83273eeb9bb787d25b7fabbd6559979f65c051baea1339cd67424c96200f`).

Per-batch Markdown placement extension: an identical later financial header exposed first-table insertion. Select the explicitly intended latest table in this sole-writer workflow; test pending append and fill-once finalization with earlier completed rows and later notes preserved. Defining RED→GREEN22focused/576full/typecheck/build and actual-ledger-copy probe verified placement;381priorartifacts/96financialrowstrings unchanged. This is not concurrent-writer safety, a general Markdown parser or financial evidence. Source: [Indicator audit table placement](/home/kevin/coding/jay-tradingview/docs/postmortem/2026-10-31-indicator-audit-table-placement.md) (SHA-256 `6829574beaecf592a249c1cea66df5586ea0402a135790a4580e62bb7a40f8e1`).


Optional-rebalance journal extension: enforce cash/units after each chronological fill, not only at bar end. Separate closed-trade versus open-pointer identities; require positive holding until the true final exit, and derive trade/exit counts, drawdown and profit factor before eligibility gates. Test checksum-valid counter/accounting tampering and decimal threshold equality; a representational tolerance must not become a tuned market parameter. Defining RED→GREEN14boundary/611full/typecheck/build and independent pure fixtures verify this bounded code repair. Five prior claims/420hashes/114rows remain unchanged; no financial edge or authentication claim. Source: [V90 fill invariants](/home/kevin/coding/jay-tradingview/docs/postmortem/2026-10-31-volatility-fill-cash-order.md) (SHA-256 `fcc67bdac4d3d2cdcb2925861b213d6398bf2c47f2df2889b1e54a922e48a7c0`).

Cumulative-ledger extension: freeze/check prior asset attempts before reservation; count pending/errors/repeats once above the audited legacy baseline. Reject unknown fourteen-column financial families and header-name impostors; share the exact full header and accept only complete dividers. Include imported validators/accounting inputs in source scope. Version future inconclusive/selection-bias labels without rewriting old rows. RED→GREEN21focused/615full/typecheck/build, independent pure probes and five old report reads preserved420hashes/114rows before any new financial call. Source: [Cumulative counter boundaries](/home/kevin/coding/jay-tradingview/docs/postmortem/2026-10-31-cumulative-count-fixture-type.md) (SHA-256 1aa54f5735c86baa1de7f497b3fa8a441b48e3668601ba7ef97826ba538c051f).

- Supplemental admission evidence: shared core must enforce version/raw declaration/profile/data/prior gates before reservation; CLI-only enforcement left a direct-call bypass. Preserve synthetic read-validation fixtures by testing the exact reader parameter guard, not weakening financial data admission. Role38focused/636full/typecheck/build and independent12claims/sixoldreads/471hashes/138rows pass;0marketcalls. Source: /home/kevin/coding/jay-tradingview/docs/postmortem/2026-10-31-role-execution-admission.md.

## local-closed-native-prefix-spacing

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **code**.
- Symptoms: Provisional Yahoo quote overlaps its forming native week; strict interval validation runs before availability clipping.
- Applicability: Causal native-timeframe indicator and backtest inputs.
- Diagnostic checks: Inspect raw timestamps/closure; compare full vs clipped replay; retain malformed CLOSED overlap rejection and valid New York DST exception.
- Remedy: Validate raw finite OHLCV/order, filter by nominal availability, then validate spacing of the used closed prefix. Preserve raw snapshots unchanged.
- Verification evidence: Engine/strategy RED→GREEN,1000→998 raw SPY replay, actual SPY values,498 tests/typecheck/build.
- Limitations: Nominal closure is not actual session/arrival proof; no performance/parity claim.
- Source: [W1 rejects SPY weekly context](/home/kevin/coding/jay-tradingview/docs/postmortem/2026-10-30-weekly-trend-spy-context.md) (SHA-256 `eef2ae064c8b3231eb73cd775ec00477b447f9332eeaab7ed45389be338f952a`).

## local-joint-validation-stress-screen

- Status: **verified_fix**; confidence: **confirmed**; scope: **code**.
- Require normal-validation sample, positive net and matched excess before stress-retention comparison; stress also needs its own sample/net/excess. Never rescue one phase with another or retune training choices from them.
- Verification: insufficient-sample and negative-net validation surrogate fixtures observed RED→GREEN;14 focused/528 full/type/build and11/11 review. No financial-edge evidence.
- Source: [2026-10-30-indicator-loop-review.md](/home/kevin/coding/jay-tradingview/docs/postmortem/2026-10-30-indicator-loop-review.md) (SHA-256 `e66d83273eeb9bb787d25b7fabbd6559979f65c051baea1339cd67424c96200f`).

CF supplemental evidence for local-frozen-research-result-specification: /home/kevin/coding/jay-tradingview/docs/postmortem/2026-10-31-role-confluence-integration.md; profile/candidate identity must remain bound to the exact protocol asset through reservation and read-only reuse. Defining asset-mismatch and checksum-valid profile-mutation checks passed42focused/629full/typecheck/build; this is code evidence, not a financial result.

Case-statistics fixture review: valid chronology must reach the intended boundary; fixed retained-index order and finite computed outputs are part of the reporting contract. Sparse calibration requires both buckets eligible, and source-defined intrabar fill timestamps must survive normalization. Defining regressions and focused14/full650/type/build checks cover code only; no new financial call or live claim. Source: /home/kevin/coding/jay-tradingview/docs/postmortem/2026-10-31-case-statistics-fixtures.md (SHA-256 22aa1dd8dbbb696d4409bcf157722589961d114cee9f7f16f685bbc31098fdae).

## local-multitimeframe-fixture-time-coverage

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: A synthetic browser API returns an empty oldest history window and the client correctly rejects the empty response, although candles exist in other timeframes.
- Applicability: Synthetic browser or integration fixtures combining chart candles with independently paged higher-timeframe history.
- Diagnostic checks: Compare timestamp bounds and every exclusive page window across timeframes; equal candle counts do not imply equal time coverage.
- Remedy: Generate each timeframe from a shared intended time domain, calculate warm-up independently, and cover the requested oldest page. Preserve production empty-window behavior.
- Verification evidence: The corrected offline Chrome run passed six ordered batches, increasing colored bars from 166 to 399; failure retention, Refresh recovery, cancellation and polling passed.
- Limitations: This verifies synthetic responses through the real App, validated client boundary, loader, engine and chart. It does not establish live provider completeness, feed behavior or TradingView parity.
- Source: [Progressive PMO browser fixture bounds](/home/kevin/coding/chartclutch/docs/postmortem/2026-11-01-progressive-pmo-fixture.md) (SHA-256 `d723a0d976c0218298c5a1cec482c03630a4c68089f921ae7f03341751add0a8`).

## local-shortcut-requested-name

- Status: **verified_fix**; confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: requested `btw` unavailable while derived `nbtw` passes activation.
- Applicability: legacy source-key conventions differ from the requested name.
- Diagnostics: compare the request first token with the actual activation-check name; include legacy shortcuts in generated-catalog regression.
- Remedy: new file requests use existing editor-command mappings under the exact requested name; preserve legacy prefixed rows.
- Verification: RED expected btw, actual nbtw;22 shortcut and7 admission tests passed. Scoped refresh and real interactive btw expansion matched exactly without editor execution.
- Limitations: never execute mapped commands; existing shells need reload.
- Source: [Requested shortcut name](../../../../docs/postmortem/2026-11-06-btw-requested-name.md).

## local-i3-startup-workspace-quote-loss

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: An unlabeled i3bar workspace at login can contain windows on a duplicate number.
- Diagnostics: Compare entire workspace names using raw IPC. A missing quote in a Pango attribute can be visible in IPC before the bar renders.
- Remedy: Use native i3 class assignments and direct startup commands. Use `i3-msg -r -t get_config` when consuming JSON.
- Verification: Isolated startup reproduced the malformed name before the change and routed windows correctly afterward. The installed config matched the running config.
- Limits: A physical reboot remains to be checked.
- Source: [i3 login workspace incident](../../../../docs/postmortem/2026-11-25-i3-login-workspace-routing.md).
