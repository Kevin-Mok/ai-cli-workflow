# Browser integrations and reference investigation

Use these reviewed incidents to distinguish application state defects from provider and tooling limits. Reproduce the relevant boundary and preserve the stated evidence scope before adopting a remedy.

## ext-browser-sdk-acknowledgements

- Status: verified_fix
- Confidence: confirmed
- Verification scope: code
- Symptoms: Early SDK audio samples erase saved preferences; delayed PLAYING overwrites paused intent; READY arrives before the factory handle.
- Applicability: Browser media adapters using asynchronous iframe SDK setters and sampled state.
- Diagnostics: Reproduce stale samples before setter acknowledgement, event-before-handle ordering, and delayed PLAYING after explicit pause.
- Remedy: Keep desired state separate from observed state; retain pending audio targets until acknowledged; record applied quality only after sending it through a ready handle; never let late PLAYING erase explicit paused intent.
- Verification: Defining regressions failed before correction; final 128 unit/integration and 18 static-browser tests passed with typecheck/build. Real initial volume drift was observed independently.
- Limitations: Native event causes remain ambiguous. Deterministic tests do not establish real Twitch moving video or audible output; pending settings may require an explicit user retry.
- Source: [2026-10-22-interface-validation.md](/home/kevin/coding/viewington-alt/docs/postmortem/2026-10-22-interface-validation.md); reviewed hash retained in sources.json.

## ext-browser-transfer-privacy-gates

- Status: verified_fix
- Confidence: confirmed
- Verification scope: code
- Symptoms: A validated import releases a corrupt-storage write gate; generated public shares copy unrelated page query parameters.
- Applicability: Browser-local apps with protected storage recovery and self-contained public sharing.
- Diagnostics: Import a valid profile over malformed stored bytes and compare the exact bytes.; Generate a share link while a synthetic private query parameter is present.
- Remedy: Keep the persistence gate until a separate explicit recovery action, even after successful imports. Construct shared URLs only from origin/path and the bounded public payload; omit unrelated query data.
- Verification: Both regressions reproduced before correction; the final 128 unit/integration and 18 browser checks passed. Synthetic values only; no private token was used.
- Limitations: A validated payload does not imply consent to overwrite old data. This verifies the tested app boundary, not arbitrary third-party sharing or browser extensions.
- Source: [2026-10-22-interface-validation.md](/home/kevin/coding/viewington-alt/docs/postmortem/2026-10-22-interface-validation.md); reviewed hash retained in sources.json.

## ext-rea-bounded-bundle-analysis

- Status: verified_workaround
- Confidence: confirmed
- Verification scope: workaround
- Symptoms: REA full-site bundle analysis exhausts the Node heap; ASAR extraction fails on missing unpacked companions.
- Applicability: REA 6.7.0 investigation of large web bundles and Electron resources extracted from an installer.
- Diagnostics: Keep passive capture evidence distinct from a failed analyzer result.; Identify the installer format and retain ASAR unpacked companions before analysis.
- Remedy: Use documented bounded app-specific chunk analysis after whole-site exhaustion. Extract required unpacked resources from the same verified installer alongside app.asar before retrying extraction.
- Verification: Bounded web analysis, complete ASAR extraction and selected desktop main/preload analysis returned exit 0 with retained REA evidence IDs.
- Limitations: Full-site/source-map analysis remained incomplete. Selected static resources do not establish Windows runtime behavior. Do not raise resource limits blindly or execute unknown installers for inspection.
- Source: [2026-10-22-reference-tool-contracts.md](/home/kevin/coding/viewington-alt/docs/postmortem/2026-10-22-reference-tool-contracts.md); reviewed hash retained in sources.json.

## ext-twitch-playback-evidence

- Status: unresolved
- Confidence: hypothesis
- Verification scope: runtime
- Symptoms: Twitch embed reports ONLINE and qualities while showing Play preview; style visibility warning despite parent geometry and IntersectionObserver visibility.
- Applicability: Real Twitch integration checks in isolated HeadlessChrome using the supported player SDK.
- Diagnostics: Compare an app player with a bare official SDK embed in the same browser.; Measure current time and frame statistics across an interval; inspect PLAYING separately from ONLINE; verify actual visibility events before claiming background-tab behavior.
- Remedy: No verified remedy. Repeat in a normal visible desktop browser and record advancing frames and human audibility separately before changing application policy or declaring success.
- Verification: Both app and bare SDK attempts had incomplete startup. Bare currentTime stayed at 1.512999 over five seconds with fps 0, bufferSize 0 and no PLAYING; parent geometry was above minimum and visible. Chat loaded public controls.
- Limitations: Exact upstream/browser/application cause unresolved. A bare failure does not establish the app integration correct, and ONLINE, paused=false or a live thumbnail do not prove sustained playback.
- Source: [2026-10-22-interface-validation.md](/home/kevin/coding/viewington-alt/docs/postmortem/2026-10-22-interface-validation.md); reviewed hash retained in sources.json.

- Subsequent desktop occurrence: the user reports that starting a second live stream immediately stops it while the other keeps playing. Read-only app review found no explicit cross-channel pause command; root cause and two-stream playback remain unresolved. Source: [simultaneous playback report](/home/kevin/coding/twitch-grid/docs/postmortem/2026-10-22-simultaneous-playback.md).

## ext-twitch-native-resume-intent

- Status: verified_fix
- Confidence: confirmed
- Verification scope: code
- Symptoms: Native Twitch Play after paused intent starts playback and the app immediately pauses it again.
- Applicability: Media managers that enforce saved playback intent on SDK PLAYING and expose native iframe controls.
- Diagnostics: Replay native PLAY then PLAYING with paused intent and another playing stream; inspect app-issued Pause calls and persisted state after rendering.
- Remedy: Adopt playing intent on PLAY (unpaused, possibly buffering) before PLAYING. Do not issue another Play command; keep PLAYING alone subordinate to explicit pause.
- Verification: Defining manager regression failed paused/paused before correction. Afterwards 129 unit tests, 20 browser tests, typecheck/build and static inspection passed. Browser regression verifies persistence, no corrective commands, other-player isolation and subsequent explicit pause.
- Limitations: Fixture evidence does not establish live two-stream video or audible output. The original desktop symptom still requires retest. SDK events do not distinguish queued programmatic PLAY from a newer native resume; Chrome bridge startup failed and CUA had no browsers.
- Source: [native playback resume incident](/home/kevin/coding/twitch-grid/docs/postmortem/2026-10-22-simultaneous-playback.md); reviewed hash retained in sources.json.

## ext-twitch-fps-presentation-gap

- Status: unresolved (multi-stream lag); diagnostic wording/bitrate boundary verified in code.
- Confidence: confirmed metric-presentation gap; hardware/network cause unknown.
- Applicability: Twitch cross-origin player diagnostics.
- Symptoms: 42–64 reported FPS can accompany visibly choppy multi-stream playback; one stream is smooth.
- Diagnostics: Compare one stream/full lineup and available lower native qualities. Provider frame averages are not evenly presented frames; do not subtract unmatched dropped-frame counters to invent visual FPS.
- Remedy: No verified lag remedy. Show displayed FPS as unavailable when unsupported. Name playbackRate as playback bitrate and label combined partial coverage; never call it actual network download speed.
- Verification: RED→GREEN adapter/manager/browser checks, 136 unit tests/typecheck/build; live 3.11 +3.14 =6.25 Mbps for two advancing videos.
- Limitations: Does not establish user-desktop smoothness, GPU/CPU/network bottleneck or successful real resume.
- Source: [reported FPS and visible stutter](/home/kevin/coding/twitch-grid/docs/postmortem/2026-10-22-reported-fps-visible-stutter.md); reviewed hash retained in sources.json.

## ext-twitch-resolution-quality-ids

- Status: verified_fix
- Confidence: confirmed
- Verification scope: runtime
- Symptoms: Sidebar default 360p silently selects Auto while Twitch exposes 360p as group 360p30; 480p likewise uses 480p30.
- Applicability: Twitch iframe integrations that store human-facing bare resolution preferences but send SDK rendition IDs.
- Diagnostics: Compare saved preference with live getQualities name/group pairs, then observe getQuality and fixed-resolution stats. Reproduce at manager and browser boundaries with a saved per-stream override.
- Remedy: Prefer exact available IDs, then the corresponding 30fps ID for a bare resolution, before existing fallback. Do not rewrite explicit 60fps choices or per-stream overrides.
- Verification: Six defining manager regressions and the browser default-quality assertion failed before correction. Afterwards 142 unit tests, 29 browser tests and TypeScript/Vite build passed. Official live SDK selected 360p30 at 640x360 and 480p30 at 852x480; Auto selected auto.
- Limitations: The ID mapping was verified independently, but a later desktop report showed mapping alone was insufficient. See ext-twitch-quality-acknowledgement for ignored requests and older overrides. SDK selection does not establish audibility or sustained visible smoothness.
- Source: [default quality report](/home/kevin/coding/twitch-grid/docs/postmortem/2026-10-22-default-quality.md); reviewed hash retained in sources.json.

## ext-twitch-audience-warning-recovery

- Status: verified_workaround
- Confidence: supported
- Verification scope: runtime
- Symptoms: A live embed stays blurred while the app reports Live; its native frame presents a Gambling warning and Start Watching.
- Applicability: A visible audience-warning interstitial. The informational audience label alone is not conclusive.
- Diagnostics: Inspect the exact native prompt; distinguish ONLINE and cached statistics from moving video.
- Remedy: With explicit viewer approval, use native Start Watching, then native Play if a preview remains. Enlarge the tile to inspect controls. Do not auto-accept warnings or invent force-play loops.
- Verification: Approved acknowledgement removed the warning. Two screenshots show the original app's unblurred advancing video after native Play/startup. A bare official SDK comparison advanced 10.319188 to 16.723766 seconds; its temporary player was removed. No app code changed.
- Limitations: Diagnostic HeadlessChrome only; original desktop lineup and audibility unchecked. Initial post-consent startup delay was not isolated. Repeated cached state messages do not prove motion, and cross-profile acknowledgement persistence is not established.
- Source: [MrSavage blurred playback investigation](/home/kevin/coding/twitch-grid/docs/postmortem/2026-10-22-mrsavage-blurred-playback.md); reviewed hash retained in sources.json.

## ext-twitch-quality-acknowledgement

- Status: verified_fix
- Confidence: confirmed
- Verification scope: runtime
- Symptoms: A default remains at Source after an ignored startup quality setter; a resolved-ID cache suppresses explicit default changes; hidden saved stream overrides bypass the global default.
- Applicability: Twitch iframe managers with asynchronous quality setters, sampled state and persistent per-stream overrides.
- Diagnostics: Drop the first setter and replay mismatching samples; acknowledge then change quality natively; reconnect; change a default while clearing an override that resolves to the same rendition. Inspect actual saved data separately from a fresh browser context.
- Remedy: Send every changed request before accepting an acknowledgement, acknowledge only a later sample, retry pending requests from samples with a three-send budget, and rearm on genuine offline/online recovery. Rearm explicit default changes for default-following channels and changed overrides, even if the rendition ID is unchanged. When the user authorizes all-stream defaults, clear current-lineup overrides at the UI action; retain separately saved profiles.
- Verification: Four defining manager cases and two browser behaviors observed RED, then 146 unit tests, build/typecheck and both focused quality browser tests passed. Independent runtime assertions cover same available/fallback IDs, unchanged overrides and native choices. Real coachboop SDK recovered from a deliberately dropped first setter and the native menu showed360p. Commit-scoped HEAD plus only quality changes independently passed 140 unit tests, build/typecheck and both quality browser cases.
- Limitations: The actual original desktop stored overrides were inaccessible. Native changes before acknowledgement cannot be distinguished from ignored setters; retries are bounded. After three unacknowledged attempts an explicit default change or reload retries. Sustained smoothness/audio not verified. Latest full browser suite had29 passes and2 failures in concurrent bitrate text/video geometry; task quality cases passed.
- Source: [default quality report](/home/kevin/coding/twitch-grid/docs/postmortem/2026-10-22-default-quality.md); reviewed hash retained in sources.json.

## ext-twitch-transform-downscale-visibility

- Status: verified_fix
- Confidence: confirmed
- Verification scope: runtime
- Symptoms: Native Play works but SDK Play/autoplay fails in fitted Twitch grids; isVisible=false despite intersectionRatio≈1.
- Applicability: Chromium embeds downscaled through CSS transforms while Twitch enforces trackVisibility.
- Diagnostics: Compare real iframe intersection ratio and isVisible plus ancestor matrices. Compare equal-size transform and zoom rendering, then fullscreen and internal minimums.
- Remedy: Fit with CSS zoom and translation-only geometry (divide translations by zoom). Reset zoom for player fullscreen; do not retry blindly through a failed visibility gate.
- Verification: Actual 1363px Chrome windows at DPR 2.8125 went from invisible scaled frames to visible Playing streams with advancing clocks. Defining Chromium regression RED/GREEN; 152 unit tests, build, 42 browser tests and added native iframe fullscreen bounds check passed.
- Limitations: Audio/smoothness unassessed; user confirmation of automatic versus button start pending. Separate network/content gates remain possible. Twitch source retries autoplay after allowed visibility before first playback.
- Evidence: [W3C visibility algorithm](https://w3c.github.io/IntersectionObserver/#compute-visibility); official Twitch player chunks 61456 and 52722 inspected 2026-10-23.
- Source: [actual-window visibility incident](/home/kevin/coding/twitch-grid/docs/postmortem/2026-10-23-play-all-paused.md); reviewed hash in sources.json.


## local-weather-cacheable-issuance-redirects

- **Status:** verified_workaround
- **Symptoms:** Both agent-browser and direct Playwright hit ERR_TOO_MANY_REDIRECTS on the same TWN hourly page.
- **Applicability:** System Chrome156 fresh-profile TWN issuance redirects with accepted cookies and cacheable302 responses.
- **Diagnostics:** Attach CDP before navigation; distinguish main-frame cached redirects from rejected cookies; confirm active target and sandbox.
- **Confidence:** supported
- **Remedy:** Disable HTTP cache on the active sandboxed Chrome target before navigating the unchanged exact URL; retain agent-browser when both repaired controllers pass.
- **Verification:** Default native20requests included17cached redirects. Three cache-disabled paired runs/controller passed complete72record structured/DOM agreement; local302fixture fails before and passes after preparation. User-requested repaired publishing service18:25EDT succeeded;72Blob and12deployed API rows match, visible dashboard shows freshTWN.49tests plus separate browser fixture pass; reliability acceptance remains unmet. Automatic18:30calendar publication also succeeded; latest fetchedAt22:30:11Z reached Vercel. Trial3attempts/2successes/1failure remains unaccepted.
- **Verification scope:** runtime
- **Limitations:** Client workaround, not an upstream fix. Different load waits confound timing comparisons. Production restored at operator request with validated Blob/API/browser agreement; separate scheduled trial still has unresolved extraction failure and is not accepted.
- **Sources:** [2026-10-29-browser-comparison.md](/home/kevin/coding/scrape-weather/.worktrees/playwright-diagnostics/docs/postmortem/2026-10-29-browser-comparison.md)


## local-weather-intermittent-extraction

- **Status:** unresolved
- **Symptoms:** First systemd trial navigates successfully but fails during weather extraction; next calendar attempt succeeds.
- **Applicability:** Fail-closed weather extraction trials after cached-navigation repair.
- **Diagnostics:** Preserve every failed cohort/attempt and its immutable sanitized postmortem. Record evaluation/retrieval/validation stage, checked/generated/allowed-first/actual-first-last UTC, advertised/hydration/rendered counts and first differing row/allowlisted field before further retries.
- **Confidence:** hypothesis
- **Remedy:** No verified extraction remedy. Continue bounded nonpublishing measurements; compare alternatives only against specific observed failure evidence.
- **Verification:** Original attempt1 failed after19.036seconds following302/302/200; original body/error missing. Attempt2 passed72records in29.335seconds. A resumed synthetic early-window fixture rejects before the hour and passes after; this does not confirm the original cause.47tests and separate localbrowser fixture pass; independent resumed live diagnostic passed72records20.605seconds with safe coverage evidence, not a cohort run.
- **Verification scope:** runtime
- **Limitations:** A subsequent success does not establish reliability or identify the first failure. First error cannot be reconstructed from new instrumentation.48/48 and live DST observation remain unmet.
- **Sources:** [2026-10-29-trial-attempt-01.md](/home/kevin/coding/scrape-weather/.worktrees/playwright-diagnostics/docs/postmortem/2026-10-29-trial-attempt-01.md)

## local-browser-wrapper-input-contracts

- Status: **verified_workaround**; root-cause confidence: **confirmed**; verification scope: **workaround**.
- Symptoms: Browser wrapper rejects a UID from an expired snapshot generation with STALE_REF; CSS select fill receives visible label instead of the actual option value and produces an empty role rejected by the API; Home/ArrowDown/Enter leave the selected dataset unchanged because a preceding programmatic click left activeElement at BODY; An acceptance script waits for a ledger after changing mounted hidden Research controls while the Chart workspace remains active
- Applicability: Browser automation through generation-tagged references, wrapper CSS select-fill actions or scripted native-select keyboard steps.
- Diagnostic checks: Refresh the accessibility snapshot and resolve the intended observed control immediately before a UID action.; Compare actual option values, visible labels and the emitted request before blaming application validation.; Read the current wrapper interface; UID and CSS fill modes can have different selection behavior.; Inspect document.activeElement before keyboard input; a successful CSS click is not proof of native-select focus.; After reload, verify the intended workspace is actually active and visible; DOM presence alone can describe a preserved hidden component.
- Remedy: Use a fresh reference for the observed control, or use the documented selector action with actual option values; explicitly focus the observed select before keyboard steps when activeElement proves focus is absent. Verify visible labels and matching rendered data afterward. Preserve strict API rejection of invalid query values. After a development reload, re-select the observed visible workspace when active-view inspection proves the intended view is inactive.
- Verification evidence: A fresh snapshot/reference made the previously rejected Research click exit0. Correct option values made the complete browser matrix exit0 across six datasets, four roles in fold0 and selector folds1/2; audit244/final0 and no initial desktop overflow were observed. Keyboard inspection found activeElement BODY and unchanged dataset5; explicit select focus followed by the complete navigation rerun changed the dataset to1 and passed synchronized zoom, live canvas/navigation preservation and deliberate-outage Retry recovery. A post-edit timeout had only live market requests and a hidden Research workspace; selecting visible Research made quote-unit checks succeed without changing application polling/loading behavior.
- Limitations: These are automation workarounds, not application fixes or broad browser reliability claims. One refreshed click establishes only that action; the matrix and navigation run do not establish all responsive widths, numerical parity, financial validity or every native-browser interaction.
- Source: [2026-10-30-browser-stale-reference.md](/home/kevin/coding/jay-tradingview/docs/postmortem/2026-10-30-browser-stale-reference.md) (SHA-256 `6a3715b1a70358b6fe28db4e8502dd47b5498b85b190c1e94702ba6056f18261`).
- Source: [2026-10-30-browser-select-values.md](/home/kevin/coding/jay-tradingview/docs/postmortem/2026-10-30-browser-select-values.md) (SHA-256 `d46dc2bc22b4114b8500b8fcbea46507b9273a1e9a4843bc94fa1e141ed50036`).
- Source: [2026-10-30-browser-keyboard-focus.md](/home/kevin/coding/jay-tradingview/docs/postmortem/2026-10-30-browser-keyboard-focus.md) (SHA-256 `bc3d30743e196bf003101502dc015271fd29ffb221a13b50ec4745f3c7a3ef4a`).
- Source: [2026-10-30-research-quote-units.md](/home/kevin/coding/jay-tradingview/docs/postmortem/2026-10-30-research-quote-units.md) (SHA-256 `517003f748db48794ae2f47b5e78a65a1bf7c8deb0ee9657855a1bf0f85852b6`).

## local-browser-reload-request-containment

- Status: verified_workaround
- Confidence: confirmed
- Verification scope: workaround
- Symptoms: An active daily App polls intraday contexts despite a no-new-data restriction.; A window fetch patch disappears on full App reload, permitting background requests again.
- Applicability: Task-owned browser verification of a local app with background polling under a prohibited-download constraint.
- Diagnostics: Inspect timers and all native-context requests, not only the selected display timeframe.; Read retained response fetchedAt/cacheAge provenance without refetching.; Before app navigation, test target-level interception on inert local probes across reload; verify changed timeOrigin and guard presence after an actual app reload.
- Remedy: Quiesce or retire only the owned old app tab. Install target-level request interception before navigation plus a new-document guard, preserve only project settings, and keep the controller alive while polling is possible. Stop polling or close the owned target before releasing protection.
- Verification: Retained Binance1h response proves a fresh08:45UTC download after the restriction. Initial window patch was lost at full reload. Isolated installed-Chrome/CDP target passed two inert probes across reload and actual App timeOrigin changes with guard intact; default5m/context requests blocked. All14eyes,144offline cleanup cases and empty console verified; frozen471artifacts/138rows unchanged.
- Limitations: Task-target containment only; not a production polling fix or audit of all clients. Earlier forbidden downloads and the initial reload window remain disclosed; historical total is unaudited. No data or financial validation claim follows.
- Source: [night-browser-context-refresh.md](/home/kevin/coding/jay-tradingview/docs/postmortem/2026-10-31-night-browser-context-refresh.md); reviewed hash retained in sources.json.

## local-browser-capture-acknowledgement

- Status: **verified_workaround**; confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: batched dependent viewport/render/screenshot commands return out of order, leaving image-to-scene association unproved.
- Applicability: concurrent browser capture controllers.
- Diagnostic checks: match exact command and scene IDs; inspect completion timestamps, dimensions and media hashes rather than success alone.
- Remedy: await each correlated successful completion before sending its dependent command; preserve the initial pass and bind final media to registered sample IDs.
- Verification:144 awaited commands/48 PNGs/354 illustrations/4empty scopes and independent7claim audit pass; Research/guard restored and console empty.
- Limitations: controller concurrency remains; no initial PNG error is asserted (46identical/2different); representative sheets only were visually checked. No financial evaluation or edge claim.
- Source: [2026-10-31-case-capture-command-order.md](/home/kevin/coding/jay-tradingview/docs/postmortem/2026-10-31-case-capture-command-order.md) (SHA-256 b869493de710833256b050eb760ecbb18042cd25e8e1ce2f73209cbcb239a2c1).

## ext-react-pdf-dialog-render-commit

- Status: verified_fix
- Confidence: confirmed
- Verification scope: runtime
- Symptoms: Escape closes a React PDF dialog without restoring focus; Tab leaves native dialog toward browser chrome; Zoom percentage changes while the previous-scale canvas remains visible; Nonfocused button activation restores focus to body instead of the activated card
- Applicability: Conditionally mounted React native dialogs with asynchronously rendered PDF.js canvases.
- Diagnostics: Exercise Escape/Close and both Tab directions in real Chrome against actual PDFs.; Observe output and canvas mutations during zoom; count visible canvases whose scale differs from the displayed percentage.
- Remedy: Record the invoker from event.currentTarget rather than document.activeElement. Close the native dialog synchronously before React unmount and invoker focus restoration; wrap enabled focusable controls on Tab/Shift+Tab. Key the canvas host by scale, render to a detached owned canvas, cancel obsolete renders, and commit only finished current renders.
- Verification: The stale-scale check failed with one mismatch before the fix and zero after. A nonfocused activation check failed before recording the clicked card directly and passed after. Final production Chrome suite passed 6/6, covering 25 generated PDFs, focused/nonfocused activation, Tab in both directions, zoom bounds and retry; typecheck, lint, build and all resume gates passed again.
- Limitations: Verified in Chrome and mobile viewport emulation; real phones, other browser engines and assistive technology were not exercised. Environment discovery and shared-build workarounds are reported separately in the source narrative.
- Sources: [Resume gallery tool discovery and interaction failures](/home/kevin/coding/portfolio-site/docs/postmortem/2026-11-05-resume-gallery-tool-discovery.md) (SHA-256 `cf336e864582`).

## local-lavish-creator-foreground-listener

Make the orchestrator the default poll owner. Any relay is a fallback: it must
stand by on LISTENER_ACTIVE, LISTENER_REPLACED and browser_disconnected instead
of exiting, and forward messages to the orchestrator. A relay that exits, or
lives inside a worker turn, leaves the board unattended again.

Lavish 0.1.89 identifies sessions by artifact file, not originating Codex thread.
Verify the actual creator from its transcript/event, and keep that conversation's
foreground poll attached. Owner labels alone do not route messages. Respect
Send & End; never silently take over or reopen a stopped review.

Check live host /health and matching state identity: sandbox CLI inventory can
fall back to stale state. Observe delivery/chat without opening a competing
consuming poll. Allow queued feedback and the normal listener gap during agent
processing; require resumed listener before declaring connection success.

The reusable scripts/executable_lavish-connection-test has two modes:
- Bare: create a disposable preset and normal configured Codex creator; capture
  thread.started UUID, verify nonce, automatically SDK queue+send its isolated
  edit, verify it, clean only owned page/process group and exit0.
- Explicit URL/--expect-thread: nonce-only check of an existing page. It does not
  edit, close or automatically reconnect an unrelated review.

Recurrence 2026-12-23 (OpenCode): an orphaned swarm review showed the same
not-listening notice, and the notice cleared seconds after a poll attached. A
harness-tracked background job may hold the poll, so the Codex foreground
limitation does not apply verbatim there. Cross the gap between delivered
messages with a re-polling relay that passes `--agent-reply` each round, and use
`--owner`/`--takeover` when displacing another listener. Background polls still
die with their owning turn, and a relay does not route a preview back to the
worker that produced it. [Report](/home/kevin/coding/b-christmas-card-26/docs/postmortem/2026-12-23-lavish-agent-not-listening.md)

Require fresh unpredictable nonce and delivered receipt; never embed the expected
ID in the challenge. Manual/edit result requires actual parsed h1, removed helper,
delivered/done request, subsequent own CODEX_THREAD_ID field and resumed listener.
Commented/script headings and unrelated ID mentions cannot pass. Read partial
state JSON with bounded retries; installed store truncates on write. Deadlines
reject late success; socket I/O can delay failure by up to5s.

Only the user-authorized disposable smoke calls sendQueuedPrompts automatically.
Normal review drafts still require user submission. The SDK queuePrompt prepares
an unsent card, not composer text; no composer-prefill API exists. Do not weaken
the artifact sandbox or acknowledge unrelated feedback merely to add chat notes.

TEST COMPLETE must follow readable ended-page confirmation and owned group
cleanup, including descendants and registration during shutdown. Process liveness,
end-command exit0 or unknown state are insufficient. Real no-input SDK edit smoke
and36 regressions passed; subsequent mechanical file splits are checked in the
active plan. Source: docs/postmortem/2026-11-06-lavish-feedback-listener.md.

## ext-sandboxed-webgl-renderer-readiness

- Status: verified_workaround
- Confidence: confirmed
- Verification scope: runtime
- Symptoms: An embedded WebGL document loads but never reports a rendered frame in isolated Chrome.
- Applicability: Browser verification of sandboxed WebGL iframes under software-rendered Chromium.
- Diagnostics: Trace metadata, context creation and the first draw. Compare connected Chrome against isolated software modes.
- Remedy: Exercise the iframe handshake with a deterministic fixture and confirm actual playback separately in Chrome with a working renderer.
- Verification: Connected Chrome rendered desktop and phone previews and replayed after keyboard pause. Four focused Playwright lifecycle cases passed with the sandboxed fixture.
- Limitations: WebGL-only SwiftShader was intermittent in the isolated browser. One successful software render does not establish repeatable headless or cross-browser playback.
- Source: [2026-11-17-neofetch-renderer-readiness.md](/home/kevin/.codex/worktrees/2ee3/portfolio-site/docs/postmortem/2026-11-17-neofetch-renderer-readiness.md).

## local-scoped-browser-role-locator

A replay can match both a mutation control and dynamic listing labels with the same suffix. Inspect the names from the strict-mode error and scope the role query to the intended group inside the dialog. Keep strict uniqueness enabled. The corrected RotFinders replay completed 104 checkpoints at desktop and phone widths. This result covers local fixtures. [Incident report](/home/kevin/coding/rotfinder-reverse-engineer/docs/postmortem/2026-12-01-sold-comp-replay-selector.md)

## local-browser-stale-module-graph-after-deploy

- Status: verified_workaround
- Confidence: confirmed
- Verification scope: runtime
- Symptoms: A released fix still looks unshipped in the reporter's existing browser tab.; Public hosts and local preview serve the new bytes but the tab paints the old behavior.; The same URL behaves correctly in a private window or a new origin port.
- Applicability: A static browser game or site whose changed JavaScript module graph is served with no-cache revalidation while an already-running tab was never reloaded.
- Diagnostics: Compare the tag archive and served index/JS/Wasm bytes before touching product code.; Check the page title and What's New build stamp in the reporting tab; an old title means the module graph never reloaded.; Open the same URL in a private window or a fresh origin port and reproduce the behavior there.; Separate a persisted UI setting from the same visual symptom.
- Remedy: Verify the release server-side, then require a fresh client: close and reopen the tab, use a private window, or use a new origin port. Judge behavior only after the title/build stamp matches the release.
- Verification: Brightwick v3.0.4 archive and both public hosts matched 99 files. Ports 3002, 3025 and 3031 served the same index, fit-aspect main.js and Wasm hash. A fresh Chrome cropped at 50% with the mat and walker at the same scale, and the reporter confirmed it works in a private window.
- Limitations: An existing tab still needs one manual reload; server headers cannot force a live module map to refresh. The exploratory saved-square case was reverted and did not ship.
- Source: [2026-12-30-view-width-crop.md](/home/kevin/coding/blood/brightwick/docs/postmortem/2026-12-30-view-width-crop.md); reviewed hash retained in sources.json.

## local-canvas-vs-window-activity-framing

- Status: verified_fix
- Confidence: confirmed
- Verification scope: runtime
- Symptoms: A cropped or square canvas squeezes activity close-ups and dance framing while the walking view, greenhouse and camera remain correct.; Close-ups at View width below 100% or Square show the subject narrower than the room.
- Applicability: Browser games with a Graphics view that sizes a WebGL canvas smaller than the window, where activity cameras build their own projection instead of reading the render viewport.
- Diagnostics: Measure pixel scale per axis as `canvas.clientWidth * |camera x axis|` and `canvas.clientHeight * |camera y axis|`. Before the fix Brightwick read 123 against 219 (ratio 0.562) at 640 × 720 and in Square, while the 100% walk view read 1.000.; Search activity update code for `innerWidth`/`innerHeight` passed into close-up or camera builders, and compare with the already-correct greenhouse path that reads the render viewport.
- Remedy: Pass the live render viewport dimensions (`view.width`/`view.height`) into every activity close-up and dance camera call site, falling back to the window only when no viewport exists. Fit curated compositions to that canvas; keep the walking camera's untrimmed-scale crop for View width.
- Verification: Node axis test passed across 1280×720, 640×720, 720×720, 390×844, 390×390 and 568×320 for bench and dance, and asserted that a window-sized projection into a 640 px canvas squeezes. Chrome passed 100/75/50% width × Square on/off × three viewports for bench and dance.
- Limitations: Curated close-ups fit the canvas, so a 50%-width dance shows a smaller complete group rather than cropping members; full-suite verification was blocked by an unrelated concurrent wardrobe working set.
- Source: [2026-12-31-activity-view.md](/home/kevin/coding/blood/brightwick/docs/postmortem/2026-12-31-activity-view.md); reviewed hash retained in sources.json.
