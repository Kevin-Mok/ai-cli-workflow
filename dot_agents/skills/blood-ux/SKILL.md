---
name: blood-ux
description: Use when styling or adding interaction to any Blood surface, web, GUI, TUI or CLI, so it keeps the fixed identity and the cross-cutting UX floor. Not for Lavish artifacts or dashboards (dark-theme).
---

# Blood UX

Every rule below cites a real file, and the rules come from at least two of
Kevin's Blood projects. Read `skills/blood-ux/references/tokens.md` when styling
any surface: one token table, never a value invented on the spot.

## Read before writing

- `skills/blood-ux/references/tokens.md` — the identity table this skill owns.
- `bouncer/plans/bouncer.md` — tokens, geometry, keyboard contract.
- `bloodstack/plans/prototype/style.css`, `bloodstack/plans/prototype/catalog.css`
  — the web identity and one variant.
- `blink/core/web.blood`, `bitty/vendor/ui.tokens/theme.blood` — tokens in
  Blood source, at three terminal depths.
- `burn/core/style.blood`, `bls/app/render.blood` — status colour, glyph fallback.
- `brightwick/web/index.html`, `brightwick/web/main.js` — the a11y floor of a game.
- `/home/kevin/.agents/skills/dark-theme/SKILL.md` — the neighbouring palette.

## Contract

Identity sentence, from `bloodstack/docs/bloodstack-ux-chatgpt-review.md`:
"Identity is fixed and must survive: near-black ground, single red accent, Hack
mono for all type". Values: ground `#0a0a0a`, surface `#131211`, rule `#343230`,
red `#ea2a43`, red text `#ff4258`, ink `#f4f2ee`, body `#a8a5a0`
(`bloodstack/plans/prototype/style.css`, `blink/core/web.blood`,
`bouncer/plans/bouncer.md`). Shape: "2 px corners, no shadow, no gradient, no
animation" (`bouncer/plans/bouncer.md`).

- A variant palette keeps the same roles: ground, surface, rule, accent, ink,
  body. bloodstack overrides two values and keeps every role
  (`bloodstack/plans/prototype/catalog.css`); bullet, beat, boutme and blunge do
  the same in `bullet/web/style.css`, `beat/web/style.css`,
  `boutme/web/desktop.css`, `blunge/web/src/styles.css`.
- An art direction overrides the feel only when it is written down and quotable:
  brightwick says "Keep this art direction verbatim" before its palette
  (`brightwick/docs/brightwick-regency-estate.md`, `brightwick/web/style.css`).
- Focus is visible without colour: "Focus has a 2 px ink outline"
  (`bouncer/plans/bouncer.md`), and
  `:focus-visible { outline: 2px solid var(--ink); outline-offset: 3px }`
  (`blink/core/web.blood`).
- Status is a word plus a symbol or colour, never colour alone: `status_color()`
  pairs every status word with a named colour (`burn/core/style.blood`).
- Every glyph set keeps a plain fallback: `enum Icons { Mixed, None, Emoji,
  Unicode, Nerd }` with `.None => ""` (`bls/app/render.blood`).
- Terminal colour travels through `Tone` and `Ink`, never a raw rgb in an app
  (`bitty/vendor/ui.tokens/README.md`, `bitty/vendor/ui.tokens/theme.blood`,
  `bmux/pkg/ui/tokens/theme.blood`).
- Status line grammar: emoji-led label, gap, value, blocks joined by `│`
  (`bar/app/layout.blood`).
- Accessibility floor: `aria-label` and `aria-keyshortcuts` on every button,
  `role="status"` for a save, `role="alert"` plus the next step for a failed save,
  `prefers-reduced-motion` gating, `any-pointer: coarse` touch controls
  (`brightwick/web/index.html`, `brightwick/web/main.js`).
- Every screen designs loading, empty, error with the next step and too small;
  mirror `/home/kevin/.agents/skills/tui/SKILL.md` and blink's empty card
  ("Paste a destination or choose a TRY site.") in `blink/core/web.blood`.
- Web checks run at 390, 768, 1280 and 1440 with no overlap; safe-area insets are
  the floor (`bloodstack/plans/prototype/style.css`,
  `brightwick/web/style.css`).
- Every local web preview is reachable from a phone on mobile data: `serve-web`
  prints a `Phone` tailnet URL that the run proves answers
  (`/home/kevin/linux-config/references/cli-and-shell.md`).
- "Cut taglines, helper text and secondary labels. If a screen needs them to make
  sense, fix the layout", and "Make the best decision that will elevate all
  three: the user experience (UX), developer experience (DX), and agent experience
  (AX) always, without breaking anything"
  (`/home/kevin/linux-config/references/system-design.md`).

## Patterns from bouncer, brightwick

From `bouncer/plans/bouncer.md`:

```text
| Ground / surface / rule | `#0a0a0a` / `#131211` / `#343230` |
| Red / red text / ink / body | `#ea2a43` / `#ff4258` / `#f4f2ee` / `#a8a5a0` |
| Shape | 2 px corners, no shadow, no gradient, no animation |
Tab and Shift+Tab reach every control, Enter activates, Escape goes back. Focus has a 2 px ink outline.
```

From `brightwick/web/index.html` and `brightwick/web/main.js`:

```text
<p id="restart-error" role="alert" hidden>Couldn’t replace your save. Reload to check the latest village.</p>
const touch = matchMedia('(any-pointer: coarse)')
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)')
```

## Do not

- Do not invent a hex, spacing step or radius. Cite
  `skills/blood-ux/references/tokens.md`; a project needing another value
  overrides a role, as `bloodstack/plans/prototype/catalog.css` does.
- Do not let colour alone carry focus or a state. bouncer pairs a 2 px ink
  outline with the control; burn pairs the status word with the colour.
- Do not add a light branch, a soft shadow, a gradient or an animation to the base
  identity; `bouncer/plans/bouncer.md` fixes the shape.
- Do not restyle an art-directed project into the base palette; brightwick's
  written direction wins in `brightwick/docs/brightwick-regency-estate.md`.
- Do not ship a screen without its loading, empty, error and too-small states;
  `/home/kevin/.agents/skills/tui/SKILL.md` lists them and `blink/core/web.blood`
  shows the empty card.
- Do not add a tagline or helper line to explain a layout
  (`/home/kevin/linux-config/references/system-design.md`); bar carries its states
  with labels alone (`bar/app/layout.blood`).
- Do not claim a preview is ready before the `Phone` URL answers
  (`/home/kevin/linux-config/references/cli-and-shell.md`).

## Check before done

```sh
scripts/lint-skill skills/blood-ux
blood check pkg/ui/tokens/
git -C /home/kevin/coding/blood/bskills status --short -- skills/blood-ux
```

Then look at 390, 768, 1280 and 1440 in Chrome, tab with no mouse, and load once
with reduced motion on.

## Boundaries

- `dark-theme` owns the GitHub dark palette for Lavish artifacts and dashboards;
  Blood surfaces do not take it.
- `cli-output` owns emoji hierarchy, `--plain`, `--json` and progress on stderr.
- `tui` owns OpenTUI behaviour; this skill mirrors its state and focus list.
- `frontend-design` owns generic frontend craft and the AI-slop test.
- `tailscale-preview` owns the phone and Tailscale preview path.
- `gh-publish` owns GitHub surfaces, screenshots and the social preview card.
- `github-vercel` owns the Vercel Git connection and deploy verification.
- `blood-app` owns layout, manifests, FFI and README order.
