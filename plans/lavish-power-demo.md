# Lavish power demonstration

Build one interactive review page, inspect it in Chrome, and prove that feedback reaches this generating conversation. The user-approved description is `prompts/lavish-power-demo.md`.

## Outcome and scope

Deliver `.lavish/lavish-power-demo/index.html` in a 1980×1080 CSS viewport through local Lavish. One illustrative cache/API change connects the workflow diagram, before/after behavior, risk, and real annotation route. Use the user-specified GitHub dark palette, inline SVG and dependency-free HTML. No public publishing, commits, pushes, backend, or invented performance measurements.

## Context and decisions

- Prompt is fully specified and authorizes direct execution; no additional design approval is needed.
- Chrome and Lavish help/design plus diagram, explanation, comparison, input playbooks were read.
- Preserve all pre-existing changes from the initial `git status --short`, especially README, smoke tests, feedback log, postmortem ledger, and connection helper.
- The request is an illustrative artifact; it does not alter a real API. Permissions-before-cache is a scenario assumption.
- Native Plan Mode is unavailable in this executor; maintain this decision-complete plan inline during execution.

## Checklist

- [x] Capture dirty state and read prompt, relevant guidance, feedback, and known listener incident.
- [x] Create a defining browser check and observe missing-artifact RED.
- [x] Author the page with local comparison controls and real Lavish feedback entry.
- [x] Open explicitly in Chrome and measure outer viewport plus artifact frame.
- [x] Exercise controls, keyboard, comparison states, overflow, console, reduced motion, and visual readability; save screenshot evidence.
- [x] Run the actual-page connection helper with this executor's environment thread ID, reply to its nonce, and resume foreground polling.
- [x] Export portable artifact, record exact evidence and limitations, send concise Lavish completion reply, remain attached for review.

## Verification

Browser checks inspect actual rendered behavior (both comparison states and semantic controls), not source strings. Target outer viewport is 1980×1080 at 100% zoom; frame dimensions will be recorded after Lavish chrome is present. Main page must fit its available frame without horizontal or vertical scroll at that target. Narrow screens may scroll naturally with a stacked layout. Use actual console output, screenshots, keyboard activation, and native feedback queue. Connection requires fresh delivered nonce ACK plus resumed live listener.

## Risks and rollback

Lavish owns surrounding UI and the frame may be narrower than the outer viewport. Test inside that frame. A foreground poll requires keeping this turn active; no persistent daemon or automatic wake is claimed. Remove only this artifact directory and this plan to roll back the demonstration. Existing unrelated work stays intact.

## Progress and review notes

Context read. Read-only helper filename failure is tracked in `docs/postmortem/2026-11-06-lavish-demo-execution.md`; existing path-discovery guidance applies. No tracked configuration is being changed, so refresh-config is not needed for the HTML artifact.

## Verified result (2026-11-06)

- [x] Defining RED: `index.html` absent; later actual layout measured 5px overflow before the bottom-padding correction.
- [x] Page authored with two SVG diagrams, before/after native controls, live risk announcements, a real SDK queue action, and narrow-screen diagram containers.
- [x] Actual Chrome outer dimensions measured 1980×1080, visual viewport scale 1. Lavish top bar consumes 56px and Conversation consumes 360px, leaving 1620×1024.
- [x] Fresh `python3 .lavish/lavish-power-demo/verify.py --page 11` measured both states in the actual sandboxed frame: scroll size 1620×1024, no horizontally overflowing descendants, no hidden/clipped main overflow, zero animations, correct pressed state and risk heading. Independent tests agent repeated it successfully, exit 0. Evidence: `.lavish/lavish-power-demo/measurements.json`.
- [x] Browser click changed the SVG description, caption, risk heading/copy and pressed state. Shift+Tab + Enter returned to Before; Tab + Tab + Enter queued the real anchored question. The generated test card was removed using Lavish's Remove control without sending it.
- [x] Actual reduced-motion=true and light-system-preference=true retained the explicit GitHub dark theme, zero animations and 1620×1024 scroll dimensions; normal emulation restored. Chrome console error filter returned no messages.
- [x] `scripts/executable_lavish-connection-test http://127.0.0.1:4387/session/f17b013df8c88f80 --expect-thread "$CODEX_THREAD_ID" --timeout 60` passed with nonce `2ebf3081bc81426b97ab4e8d29a131a3`, generating executor `01a1b2f2-1cbb-7752-b3dd-dea7cb6b23d8`, and resumed listener. The expected ID came from this executor's environment.
- [x] Portable export completed with 0 unresolved local assets, 0 notices, 19,447 bytes. Direct file opened; comparison changed, queue fallback correctly explained disconnected use. Narrow viewport measured page width390 with diagram overflow contained at342/960 and308/600. Temporary verification tab closed; real review tab preserved.
- [x] Final screenshots captured and visually reviewed: `before-1980x1080.png`, `after-1980x1080.png`, `narrow-390x844.png` in the artifact directory. Independent visual review found no clipping or readability issue; clarified persistent instructions and added accessible change announcements from its comments.
- [x] Relevant grouped checks appended to `docs/smoke-tests.md`. README already documents the connection workflow; the illustrative local artifact does not establish a new installed command, so no README edit was needed. Pre-existing README and other dirty work preserved.
- [x] Execution incident reviewed and registered in canonical postmortem ledger with explicit no-new-learning decision; targeted check passed, errors empty. `git diff --check` passed.
- [x] Real Lavish completion reply accepted. Existing foreground listener remains attached; no detached daemon, public publishing, commit or push.
- [ ] Review remains active until user sends feedback or ends it. A foreground listener is point-in-time service, not a durable wake route after this executor terminates.

## Files and delivery

Review URL: http://127.0.0.1:4387/session/f17b013df8c88f80

Artifact: `.lavish/lavish-power-demo/index.html`; export: `.lavish/lavish-power-demo/portable.html`; saved user prompt: `prompts/lavish-power-demo.md`.

Design source: user-provided direction (highest-priority Lavish design source), implemented with GitHub dark colors, local system typography and plain CSS. No CDN assets or dependencies.

Exact manual check: at1980×1080, toggle both views, Tab/Shift+Tab through controls, Enter to queue, inspect the anchored card, remove the test card, annotate an element/selected text and send any genuine question through Conversation. The helper verifies actual delivery separately. A screen-reader session, live API security test, and physical terminal wrapped-copy test were not run; the scenario is illustrative and terminal rendering was not modified.

Atomic plan for a follow-up: edit only the artifact; rerun the actual-frame verification and affected control checks; re-export; capture affected screenshot; update this plan and smoke check if behavior changes; reply and resume polling. Do not change unrelated work.

Paste-ready Cursor prompt: "Read prompts/lavish-power-demo.md and plans/lavish-power-demo.md. Preserve this single-screen GitHub-dark Lavish demo and all unrelated dirty files. Apply only the requested artifact edit, verify actual 1980×1080 Chrome with its1620×1024 Lavish frame, test both comparison states and affected keyboard/feedback controls, regenerate portable.html, update evidence, and keep the generating conversation attached to feedback. No public publishing, commit or push."

Conventional Commit suggestion if separately authorized: `feat(demo): showcase Lavish visual review` (include the matching plan and smoke-test update; generated screenshots/export should remain outside a commit unless explicitly requested).

## Final review notes

The figure is intentionally an illustrative API permission/caching scenario, not architecture discovered in this dotfiles repo. All automated connection messages in Conversation are real verification traffic; no reviewer messages were fabricated. The installed Lavish UI can continue to show Working while the foreground listener waits even after an accepted reply; live delivery is proved by the nonce test, not that status label. No installed app repair was attempted. The initial parent-frame metric script was replaced with the installed bridge's documented explicit-frame API; the obsolete check file was removed. Runtime issues and reviewed learning are in `docs/postmortem/2026-11-06-lavish-demo-execution.md`.

## Revision: social-preview emphasis

The user requests a bigger, catchier diagram, less small text, and an obvious indication that the real agent chat bar supports discussion and visual edits. Keep the same local review and verified generator; do not replace it with fake chat or publish externally.

- [x] Define and observe RED for a larger headline/diagram and explicit chat cue.
- [x] Enlarge the workflow to the visual anchor; shorten secondary copy and retain the working cache comparison.
- [x] Point to the actual Lavish Conversation bar and keep its real queue/send route.
- [x] Verify both states and keyboard flow, measure1980×1080/frame1620×1024 again, export and capture a fresh social-preview screenshot.
- [x] Update smoke evidence and reply in Lavish; keep foreground review attached.

Design decision: large two-line SVG node labels, a roughly300px-tall workflow, a54px headline and short lower-panel copy. User-specified GitHub-dark direction stays. Native chat remains the real Lavish sidebar; artifact callouts point to it.


Revision evidence: defining RED measured headline38, workflow166 and no chat cue. Final GREEN measured headline54, workflow300 and chat cue=true; frame and scroll dimensions1620×1024 in both states, footer1006.97, zero animations and no hidden/horizontal overflow. Independent tests agent repeated this, exit0. Independent visual reviewer found the larger diagram dominant, reduced copy clearer, and native chat/composer obvious with no clipping. The remaining visual distraction is genuine older connection-test traffic; it was not deleted or fabricated for the screenshot.

Keyboard regression: focused After, Shift+Tab+Enter returned Before; three Tabs reached the explicit queue button; Enter created the actual review-question card. Removed only that test card. The social screenshot includes a prepared unsent example in the real composer; it was cleared afterward without sending. The live review remains on the same URL and listener. Final export is17,793bytes,0 unresolved local assets,0 notices. Final console recheck exposed one native409 response; inspect its request and report it separately from artifact-script behavior.

Social-preview output: `.lavish/lavish-power-demo/discord-twitter-preview.png` (1980×1080, actual Chrome screenshot). The original `before-1980x1080.png`, `after-1980x1080.png` and narrow screenshot retain baseline evidence from the first design; the social-preview file is the latest layout. No social-network post or public hosting was performed.

Final revision console classification: a historical409 for stale artifact_revision8 was followed by revision9 artifact/SDK and layout-diagnostic200responses. The console retains that recovered native race; no authored JavaScript exception was observed. Reduced-motion emulation on the revised page again passed with zero animations and unchanged frame/scroll dimensions. The preview's example draft was never sent and is now cleared; native inspection confirms queued=false and draft empty.

Review-wait event: the original foreground poll returned143 without feedback or an end event. The same generating executor reattached the same page's supported poll. Cause is unknown; no session reopening, replacement executor, daemon, or persistent-wake assumption. The original nonce proof remains historical point-in-time evidence; the resumed listener is active only during this review turn.
