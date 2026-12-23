---
name: dark-theme
description: Use whenever you build or restyle a Lavish artifact, HTML page, dashboard, mockup, chart, slide or web UI and the user named no other look, so every surface lands on the GitHub dark palette (#0d1117 canvas, #161b22 panels, #30363d borders, #f0f6fc text).
---

# GitHub Dark Theme

Kevin reads every Lavish artifact and dashboard against github.com. Rendering
them in the GitHub dark palette removes the per-artifact theme decision and
makes panels, borders and status colors mean the same thing everywhere.

## Which look wins

1. The user's explicit request (a named brand, light mode, an existing app's
   design system, or "match this screenshot").
2. The design system of the project the artifact is about.
3. GitHub dark, from this file.

This overrides Lavish's `data-theme="luxury"` default and its DaisyUI fallback.
For a Lavish artifact the answer is almost always 3: dark GitHub palette, no
other theme attribute.

## Tokens

| Role | Hex | Use |
| --- | --- | --- |
| Canvas | `#0d1117` | page background |
| Panel | `#161b22` | cards, sidebars, inputs |
| Panel raised | `#1f242c` | hover, selected row, popover |
| Border | `#30363d` | every panel and control edge |
| Border muted | `#21262d` | dividers, chart gridlines |
| Text | `#f0f6fc` | headings, body |
| Text muted | `#8b949e` | labels, metadata |
| Link / info | `#58a6ff` | links, primary actions, series 1 |
| Success | `#3fb950` | pass, additions, series 2 |
| Warning | `#d29922` | caution, series 3 |
| Danger | `#f85149` | fail, deletions, series 4 |
| Purple | `#bc8cff` | series 5 |
| Cyan | `#76e3ea` | series 6 |

## Paste this into `<head>`

Works with or without the Lavish DaisyUI snippet; the variable mapping makes
`bg-base-100`, `btn-primary` and `alert-error` land on GitHub colors.

```html
<style>
  :root, [data-theme] {
    color-scheme: dark;
    --gh-canvas: #0d1117; --gh-panel: #161b22; --gh-raised: #1f242c;
    --gh-border: #30363d; --gh-border-muted: #21262d;
    --gh-text: #f0f6fc; --gh-muted: #8b949e;
    --gh-link: #58a6ff; --gh-success: #3fb950; --gh-warning: #d29922;
    --gh-danger: #f85149; --gh-purple: #bc8cff; --gh-cyan: #76e3ea;
    --color-base-100: var(--gh-panel); --color-base-200: var(--gh-canvas);
    --color-base-300: var(--gh-border); --color-base-content: var(--gh-text);
    --color-primary: #238636; --color-primary-content: #ffffff;
    --color-secondary: var(--gh-link); --color-secondary-content: #0d1117;
    --color-accent: var(--gh-purple); --color-accent-content: #0d1117;
    --color-neutral: var(--gh-raised); --color-neutral-content: var(--gh-text);
    --color-info: var(--gh-link); --color-success: var(--gh-success);
    --color-warning: var(--gh-warning); --color-error: var(--gh-danger);
    --radius-box: 6px; --radius-field: 6px; --radius-selector: 6px;
  }
  html, body {
    background: var(--gh-canvas); color: var(--gh-text);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif;
    font-size: 14px; line-height: 1.5;
    -webkit-font-smoothing: antialiased;
  }
  a { color: var(--gh-link); text-decoration: none; }
  .panel { background: var(--gh-panel); border: 1px solid var(--gh-border); border-radius: 6px; }
  .num { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }
</style>
```

Set `<html data-theme="dark">` (not `luxury`, not `black`). If the page uses no
DaisyUI at all, keep the block anyway: the `--gh-*` variables and `body`
background are what matter.

## Surfaces

- Panels: `#161b22` on `#0d1117`, 1px `#30363d` border, 6px radius, no drop
  shadows. GitHub separates with borders, not shadow.
- Page sections stack as full-width bands or bordered cards; avoid floating
  cards on gradients.
- Inputs and search fields: `#0d1117` fill, `#30363d` border, placeholder
  `#6e7681`, focus ring `#58a6ff` at 30% alpha.
- Buttons: primary `#238636` fill with `#ffffff` text and `#2ea043` border;
  secondary is `#21262d` fill with `#f0f6fc` text; destructive `#da3633`.
- Status pills: `#3fb950` border and text on transparent, like GitHub's
  `Preview` badge. Labels ride at 12px, weight 500, letter-spacing 0.2px.
- Tables: header row `#161b22`, zebra rows `#0d1117` / `#010409`, cell padding
  8px 16px, monospace for numbers, hashes and refs.
- Code and diffs: `#161b22` block background, `#30363d` border, additions
  `#3fb950` accents, deletions `#f85149`.

## Charts and SVG

Series order: blue, green, yellow, purple, cyan, danger. Gridlines
`#21262d` at 1px, axis text `#8b949e`, data labels `#f0f6fc`. Never pure black
`#000` and never pure white `#fff` — the palette above is the whole range.

## Text and contrast

Body text `#f0f6fc`; secondary `#8b949e` at 13px or larger. Keep every text
color at WCAG AA 4.5:1 against its surface; `#8b949e` on `#0d1117` is fine, but
do not use it under 12px. Uppercase section labels are allowed only at 11-12px
with 0.5px tracking.

## Do not

- Do not add a light-mode toggle or `prefers-color-scheme: light` branch. These
  artifacts are dark only.
- Do not use Tailwind color names (`bg-gray-900`, `text-slate-400`) for
  surfaces or text; use the variables so a later restyle stays one edit.
- Do not default to DaisyUI `luxury`, `night`, `dim` or `black`.
- Do not force this palette when the user asked for light mode, another brand,
  or an existing product's own design system.

## Review surfaces

Skill-creator's review page is light by default and shows `.html` outputs as raw
source. Render the review in GitHub dark with live previews instead:

```bash
python3 scripts/dark_review.py <workspace>/iteration-1 \
  --skill-name <skill> --benchmark <workspace>/iteration-1/benchmark.json
```

That writes `review-dark.html`: same data and feedback box, dark chrome, an
iframe per HTML output, `.keep` placeholders dropped. Open it in Chrome.

## Finish check

1. Page background computes to `#0d1117`; panels to `#161b22`.
2. Every card, input and table edge is `#30363d`.
3. No `data-theme="luxury"`, no hardcoded Tailwind grays, no light branch.
4. Chart series use the palette order, never raw hex from a random source.
5. Rendered at 320px with no horizontal scroll.
