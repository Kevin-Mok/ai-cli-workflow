# Lavish Editor: full-power single-screen demonstration

Build and open a polished, interactive HTML showcase demonstrating how Lavish Editor makes diagrams, visual explanations, comparisons, and collaborative review useful. Execute this task now; do not compile another prompt.

## User request and outcome

The original request is: "demonstrating the full power of how a lavish editor could be useful diagrams visual html benefits on a single viewpage chrome 1980x1080".

Deliver one coherent review page in Google Chrome, designed for a 1980×1080 CSS-pixel viewport at 100% zoom. Preserve 1980 as supplied. Fit the main story, diagrams, benefits, and primary interactions in one view without page scrolling, clipped content, or unreadably small type. Account for Lavish's surrounding UI and report actual measured dimensions. This is a focused demonstration, not a separate application or a long marketing page.

## Context and tools

Work in /home/kevin/linux-config under its applicable instructions. Keep existing unrelated work intact. Save the artifact under .lavish/lavish-power-demo/ using relative sibling assets. Consult the installed lavish-axi CLI help, design guidance, and all matching playbooks before authoring HTML: diagram, explanation, comparison, and input if collecting structured feedback. Prefer chrome-devtools-axi for Chrome control after inspecting its help. Select Google Chrome explicitly.

Use the user's established visual preference: GitHub-style dark theme with neutral charcoal backgrounds, light text, subtle gray borders, and blue links; no beige/gold luxury palette. Consult dot_agents/skills/feedback-memory/feedback.log for applicable current preferences.

## Demonstration

Use one clearly labeled illustrative scenario: reviewing a proposed software change. Tie every panel to that scenario so the page explains a useful workflow rather than displaying disconnected widgets.

- Make a labeled diagram the visual anchor, showing proposal → visual explanation → precise reviewer feedback → agent revision → verification. Use carefully composed inline SVG with legible labels and meaningful relationships.
- Include a second compact diagram or state comparison showing how the proposed change affects the system. Favor clarity over node count.
- Provide a working before/after or text/visual control that updates meaningful content in place and makes the benefit of visual HTML immediately apparent.
- Show concrete review benefits next to their demonstrations: understanding relationships, comparing alternatives, identifying risk, and anchoring edit requests to the exact element or selected text.
- Include a concise “Try it” route using Lavish's real annotation/conversation features. Distinguish local demo interactions from actual agent-backed feedback. Do not create a fake chat, fabricated reviewer messages, invented performance numbers, or unsupported capability claims.
- Make keyboard interactions, focus indicators, contrast, and reduced-motion behavior sound. Prevent nested grid/flex overflow; do not hide overflow merely to conceal layout problems.

Use the smallest implementation that fully demonstrates these capabilities. Do not add dependencies, accounts, an unrelated backend, public publishing, or an editable whiteboard unless the task actually requires them. A portable export may demonstrate reuse if supported by the current CLI.

## Verify and deliver

Open the artifact through lavish-axi and inspect the actual page in Chrome at the requested viewport. Exercise every authored control, verify keyboard operation and both comparison states, inspect overflow and console errors, and capture a screenshot as evidence. Check readability visually, not just with DOM dimensions. If browser or viewport control is blocked, report the exact limitation and do not claim that check passed.

Keep the generating executor conversation actively attached to Lavish feedback during review using its supported poll mechanism. Before claiming the page is connected, read and run scripts/executable_lavish-connection-test using this real page URL and the executor's actual CODEX_THREAD_ID with --expect-thread. Follow the helper's current usage; require a fresh delivered nonce reply and a resumed live listener. An open page, a mock connection label, or another page's smoke test does not prove this page is connected. Never claim monitoring without a verified listener/wake path, and never duplicate the executor merely to repair navigation.

Provide the actual local review URL, artifact and screenshot paths, observed viewport and interaction checks, the design source used, and the saved prompt path. Separate verified behavior from limitations. Send a concise completion reply into Lavish when handing back a revision; keep the supported feedback listener attached while review remains active. Do not publish externally or commit/push unless separately authorized.
