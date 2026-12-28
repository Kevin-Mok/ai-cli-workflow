# web-fps on Blood sites

## Purpose

Give the Blood sites published from `~/coding/blood/bloodstack` a small, honest
frame-rate readout in the top right with a transparent background. Games show
FPS and render resolution; effect sites show FPS only.

## Scope

- In scope: the catalog page `plans/prototype/index.html`, the Blink tool at
  `plans/prototype/blink/index.html`, and Bullet (source
  `~/coding/blood/bullet`, published copy `plans/prototype/bullet`).
- Out of scope: every non-Blood project, and Blood project pages that are only
  catalog sections or external redirects (brightwick continues to its own
  Vercel app).
- The earlier "apply quality ladders to every web project" plan is dropped at
  the user's direction. The `web-fps` skill and `web-fps-apply` script remain
  as the reusable implementation.

## Decisions

- Bullet keeps its existing Auto/Low/Medium/High/Epic ladder. It already
  measures delivered frames and prints `N FPS  W × H`; only its position and
  chrome change.
- Catalog and Blink have no gameplay and no quality selector. They get a
  quarter-second rAF meter, label only, no settings surface.
- House style: top right, `#a8a5a0` monospace 11 px, tabular numerals,
  transparent background, text shadow, `pointer-events: none`, offset below any
  existing top-right control (catalog TOC button, Bullet sound/graphics row).
- Bullet's published copy is refreshed with `node scripts/publish.mjs`, never
  edited directly in bloodstack.

## Checklist

- [x] Inventory the Blood repos with browser entries.
- [x] Read Bullet's publish path before touching its published copy.
- [x] Move Bullet `#stats` to the top right with a transparent background.
- [x] Add FPS-only meters to the catalog and Blink.
- [x] Run `pnpm test` in Bullet and republish the 21 release files.
- [x] Commit and push both repos.
- [x] Verify the live build: deploy reached bloodstack.dev, catalog and Blink
  meters read 60 FPS top right with rgba(0,0,0,0) background, Bullet's live CSS
  and controls show both FPS and buffer size.
- [ ] Optional: confirm Bullet's on-screen look in a WebGL2-capable browser
  (the headless verifier reports no WebGL2, so the game itself did not render
  here).

## Evidence

- Local: catalog `{"fps":"60 FPS","x":1847,"y":72,"right":1889,"bg":"rgba(0, 0, 0, 0)"}`;
  Blink `{"fps":"60 FPS","right":1893,"y":12}`; Bullet simulated stats rect
  `x=1724,y=132,right=1881,align=right,bg=rgba(0,0,0,0)`.
- Bullet repo: `pnpm test` exit 0 (`# fail 0`), publish copied 21 files.
- Commits: Bullet `5d87226`; Bloodstack `bb5ed7b`, both pushed.
- Live: `https://bloodstack.dev/` and `/blink/` contain the meter and report
  60 FPS; `/bullet/style.css` serves the top-right transparent `#stats` and
  `/bullet/controls.js` still builds `N FPS  W × H`.

## Risks And Rollback

- The headless browser lacks WebGL2, so Bullet's rendered frame was not
  observed here. Its CSS/HTML/assets were verified live; a human glance in
  Chrome closes that gap.
- A later `publish.mjs` run rewrites the published Bullet copy; source changes
  must land in the Bullet repo first, which is how this change was made.
- Rollback is one revert per repo; the published copy can be regenerated from
  Bullet at any commit.
