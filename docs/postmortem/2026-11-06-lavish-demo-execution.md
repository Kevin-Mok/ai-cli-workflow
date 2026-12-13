# Lavish demo execution checks

This report records execution issues while building and verifying the single-screen Lavish demonstration. It preserves evidence and remedies separately from the demonstration's illustrative software scenario.

## Helper discovery

- Symptom: Python could not open the guessed personal-context `scripts/personal_context.py` path.
- Impact: one optional context read failed before any artifact write; no user data changed.
- Lookup: `skill helper path missing file` matched `local-discover-paths-before-reads`. Applicable: helper names must come from the installed directory inventory.
- Evidence: installed scripts are `context_store.py`, `knowledge_store.py`, and `project_sources.py`.
- Cause: guessed an undocumented helper filename.
- Resolution: inventory the actual skill directory and use `context_store.py`.
- Status: verified workaround; `context_store.py topics` and the relevant brief both succeeded. No new general learning beyond the existing discovery finding.
- Next: finish context lookup, then verify the actual artifact and feedback route.

## Chrome bridge startup

- Symptom: `chrome-devtools-axi pages` returned `BRIDGE_NOT_READY` after its 30-second bridge startup deadline (the chained help command still exited 0).
- Impact: no browser inspection occurred; no page changed.
- Status: investigate sandbox/host boundary before retrying. Existing Lavish listener report warns that sandbox inventory may not reflect host state.
- Next: search reviewed bridge/boundary guidance and try the authorized host-level Chrome inventory.

Chrome bridge resolution: host-level `chrome-devtools-axi pages` succeeded immediately. Sandbox boundary is the observed workaround; no Chrome settings or packages were changed. A subsequent actual Chrome screenshot proved the artifact loaded.

## Verification frame boundary and layout

- Symptom: the first browser check reported `Demo main is missing` because the Lavish iframe is sandboxed and `contentDocument` is unavailable from the parent. The artifact's main is visibly present in Chrome's accessibility tree and screenshot.
- Impact: that scripted measurement did not verify the artifact; the screenshot also showed the bottom content below the frame at 1980×1080.
- Status: adjust the authored layout against the measured frame and use the supported cross-frame browser context for measurements. No layout-inbox feedback was consumed or acted on; this is the requested independent author verification.
- Next: inspect CLI evaluation support and frame dimensions before revising the check; rerun both comparison states.

A temporary unframed `/artifact/.../index.html` navigation returned the server's intentional “Artifact load expired” guard because it lacked a current load token. The following measurement correctly failed on its missing footer. The artifact itself was unaffected. Do not treat served artifact URLs as standalone public routes; use the saved local HTML for isolated same-size rendering and keep the authenticated review URL for Lavish. This also exposed the relative portable-copy link as unsuitable in Lavish; replace it with non-interactive export information and deliver the actual saved file path.

Raw Chrome bridge inspection: the installed MCP rejected a `take_snapshot` call lacking `pageId`; the AXI CLI normally supplies this field. This was an input-schema rejection, not a browser mutation. Existing tool source confirms explicit child-element UID frame evaluation; include the observed review page ID when using the raw bridge. Earlier parent-frame probing did not establish scroll-free layout; standalone measurement found 5px vertical overflow, resolved by reducing bottom padding without hiding overflow.

The first new verification-helper launch had a Python bracket SyntaxError before making any bridge request. Correct the `args` list to contain exactly the discovered main UID and run Python compilation before the live check. No artifact or browser state changed in that failed launch. This is a local authoring error with no new general learning.


## Resolution and final evidence

- Actual-frame verification now uses the installed Chrome MCP `take_snapshot`/`evaluate_script` APIs with explicit `pageId` and a child-frame main UID. This runs in the correct frame without changing browser security or the artifact's origin.
- `python3 .lavish/lavish-power-demo/verify.py --page 11` passed both states: frame and scroll dimensions 1620×1024, no hidden/clipped overflow, no horizontally overflowing descendants, correct pressed state and risk text, zero animations. Outer Chrome viewport was measured 1980×1080, scale 1.
- Reduced-motion plus light-system-preference emulation retained the requested dark palette with zero animations and the same scroll-free dimensions. Emulation was restored.
- Portable export opened directly; its comparison worked and its queue button correctly explained disconnected use. Narrow rendering measured page width 390 and contained diagram scroll widths of 960/600. Final before/after/narrow screenshots were captured and visually reviewed.
- The exact-page nonce handshake passed and its listener resumed. This is point-in-time delivery evidence; no automatic wake after executor termination is claimed.
- Status: resolved for the requested artifact. Root causes were guessed helper path, sandbox-only bridge access, evaluating in the wrong frame, oversized initial layout, token-gated direct artifact route, missing raw-bridge page ID, and a local Python bracket typo. Scope stayed within the demonstration; no installed package changes.
- Learning decision: no new general remedy. Existing path-discovery and creator-listener guidance applies. Current package-specific page/UID contracts belong in the runnable verification helper and this report; lookup results about Twitch/cache issuance were not applicable and were not used as fixes.

Independent verification repeated the actual-frame check after final export and passed both states, exit 0. Its initial sandbox-only localhost request was blocked; host-level permission succeeded, consistent with the earlier bridge boundary. No remedial browser changes or product changes were required.

## Social-preview revision: inactive review tab

After the requested visual revision, the size check still saw the old38px headline/166px diagram despite updated source. Chrome snapshot showed an unchanged artifact_revision4 and “This review is open in another Lavish tab” with Take over here. Impact: the first GREEN attempt inspected a stale spectator tab, so it is not evidence against the new layout. Preserve the user's active viewer; inspect current tabs and reload only the owned verification tab if necessary. Do not create a replacement executor or take over the user's review merely to repair navigation.

Reloading only the owned verification tab loaded revision7 successfully; no takeover or replacement executor was needed. The enlarged first layout then measured1118px scroll height in the1024px frame. Its54px headline and324px workflow met the new emphasis, but lower-panel height must be reduced before completion. Keep the big diagram and fix spacing/content, without masking overflow.

The compact revision passed at54px headline,300px workflow and1620×1024 scroll dimensions in both states. A following composer-fill attempt correctly rejected a stale AXI ref after the accepted agent reply changed the page snapshot generation; no draft was entered. Refresh the snapshot or use the documented stable selector path before acting. Existing Playwright freshness guidance applies; no new general learning.

The revised page's final console recheck returned one native HTTP409 resource response after multiple-tab review activity. Source URL inspection is pending; do not claim a clean console for the revision until this is classified. Author controls and both layout states passed.

Revision resolution: network inspection identified the409 as a stale artifact_revision8 load token (request39), followed by successful revision9 artifact and SDK loads (requests42/43,200) and successful layout diagnostics(request44,200). This recovered native load race is not an authored script error; the console retains its historical entry. Reduced-motion=true again measured zero animations and1620×1024 frame/scroll sizes. Final keyboard regression queued a real review-question card; it was removed, and the prepared screenshot draft was cleared without sending. Parent inspection confirmed draft empty and queued=false.

Independent test-run sandbox evidence: socket creation raised `PermissionError: [Errno 1] Operation not permitted`, wrapped as urllib.error.URLError; approved host access passed the unchanged command.

Revision status: verified requested social-preview layout. Larger workflow300px versus166px, headline54px versus38px, explicit real-chat cues and less prose; independent visual and runtime checks passed. Final screenshot is `.lavish/lavish-power-demo/discord-twitter-preview.png`. Existing transport history remains visible and was not fabricated or deleted. No new general learning beyond path/API discovery, origin/load-token boundaries, snapshot freshness and the existing foreground-listener guidance.

## Foreground listener interrupted while awaiting review

The existing poll returned exit143 with “Poll interrupted before user feedback arrived.” No feedback or review-end event was delivered, and this agent did not terminate it. Cause is unconfirmed; the review may still be active. Existing creator-foreground-listener guidance and CLI output require rerunning the same page poll in the same generating conversation. Do not infer a user stop or reopen/replace the session. Resume the supported foreground listener and retain its original nonce evidence as historical point-in-time proof.

Lookup `Lavish poll interrupted foreground listener` matched `local-lavish-creator-foreground-listener`; applicable to the observed143 interruption. The same executor resumed `lavish-axi poll` on the same page and received the normal long-poll registration notice. Root cause remains unconfirmed; reattachment is an observed mitigation, not a persistent-wake claim. No new general learning.
