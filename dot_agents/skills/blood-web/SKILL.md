---
name: blood-web
description: Use when building, serving or verifying a Blood web app or browser game that compiles to WebAssembly. Not for native desktop windows or GUI toolkits (blood-gui).
---

# Blood web: wasm build, preview, OG card and accessibility

Every rule below cites at least two projects under `/home/kevin/coding/blood/`.
Read [pipeline](references/pipeline.md) when you start, debug or verify a build,
serve, deploy or card job; it holds the exact commands, probes and failure modes.

## Read before writing

- `bullet/scripts/build.mjs`, `bullet/scripts/serve.mjs`, `beat/scripts/build.mjs`,
  `brightwick/scripts/prepare.mjs`, `brightwick/package.json`.
- `bullet/web/index.html`, `bullet/web/style.css`, `beat/web/style.css`,
  `brightwick/web/index.html`, `brightwick/web/main.js`, `blink/core/web.blood`.
- `brightwick/vercel.json`, `bloodstack/scripts/executable_vercel-git`,
  `brightwick/scripts/verify-live.mjs`, `bullet/scripts/publish.mjs`,
  `bullet/scripts/check-preview.mjs`, `bullet/scripts/social-preview.mjs`.
- `/home/kevin/coding/blood/bskills/skills/blood-ux/references/tokens.md`,
  `/home/kevin/linux-config/references/cli-and-shell.md`.

## Contract

- `blood --frozen build <entry> --release --target wasm32-unknown-unknown
  --emit cdylib`, `BLOOD_WASM_LD` defaulting to `wasm-ld-19`, output
  `web/<name>.wasm` (`bullet/scripts/build.mjs`, `beat/scripts/build.mjs`).
  Compile into `.blood/<name>-<pid>.wasm` and rename, so a partial compile never
  lands in `web/`.
- Fingerprint instead of rebuilding: `brightwick/scripts/prepare.mjs` hashes
  `workspace.blood`, `package.lock`, `package.json` and every `*.blood` in the
  core and native packages into `.blood/brightwick.inputs`, and returns `current`
  for an unchanged tree.
- Prove the module outside the browser (`beat/scripts/verify.mjs`).
- `web/index.html` plus hand-written CSS, no framework (`bullet/web`;
  `blink/core/web.blood` keeps the sheet in a `const CSS: str`). `:root` roles
  come from the token table with `color-scheme: dark`, and variant palettes keep
  the same role names (`bullet/web/style.css`, `blunge/web/src/styles.css`).
- Head: OG 1280x640 with width and height, `twitter:card`
  `summary_large_image`, `theme-color` equal to the ground, `favicon.svg`
  (`bullet/web/index.html`), canonical URL (`brightwick/web/index.html`).
- `serve-web --init` once, commit `scripts/serve.mjs`, and both `dev` and `start`
  go through it (`bullet/scripts/serve.mjs`, `beat/scripts/serve.mjs`). It scans
  from 3000, prints `Open` and `Phone (tailnet)`, and probes the tailnet URL for
  30 s; no preview is ready until that URL answers. A busy port is never fixed by
  hand (`/home/kevin/linux-config/references/cli-and-shell.md`).
- `vercel.json` at the root with `framework: null`, an `installCommand`,
  `buildCommand` and `outputDirectory` (`brightwick/vercel.json`,
  `boutme/vercel.json`); `bloodstack/scripts/executable_vercel-git --dry-run`
  inspects the Git link before connecting.
- Cards come from a script: `bullet/scripts/social-preview.mjs` captures the real
  page plus a brand block at 1280x640 and asserts the wordmark rendered and the
  file is under 1 MB; `brightwick/scripts/social-preview.cjs` renders from the
  live game.
- A 200 is not a deploy: `bullet/scripts/publish.mjs --verify` and
  `brightwick/scripts/verify-live.mjs vX.Y.Z` compare bytes, and
  `bullet/scripts/check-preview.mjs` requires the OG and twitter tags to name the
  published PNG.
- Accessibility floor: `aria-label`, `aria-keyshortcuts`, `aria-pressed`,
  `role="status"` and `role="alert"` (`brightwick/web/index.html`);
  `matchMedia('(prefers-reduced-motion: reduce)')` read once in
  `brightwick/web/main.js`; `@media(any-pointer:coarse)` and
  `env(safe-area-inset-*)` in `brightwick/web/style.css` and `bullet/web/style.css`.

## Patterns from bullet, brightwick, blink

`bullet/scripts/build.mjs`:

```js
const temp = '.blood/bullet-' + process.pid + '.wasm'
execFileSync('blood', ['--frozen','build','bulletnative','--release','--target','wasm32-unknown-unknown','--emit','cdylib','-o',temp], {
  env:{...process.env, BLOOD_WASM_LD:process.env.BLOOD_WASM_LD || 'wasm-ld-19'}
})
renameSync(temp,'web/bullet.wasm')
```

`blink/core/web.blood`:

```blood
const CSS: str = """
:root {
  --ground: #0a0a0a; --surface: #131211; --surface-2: #171514; --rule: #343230;
  --red: #ea2a43; --link: #ff4258; --ink: #f4f2ee; --body: #a8a5a0;
```

## Do not

- Do not release without `--frozen`; `bullet/scripts/build.mjs` and
  `beat/scripts/build.mjs` pin the compiler that way.
- Do not write into `web/<name>.wasm` directly; rename from `.blood/`
  (`bullet/scripts/build.mjs`) or keep a stamp as
  `brightwick/scripts/prepare.mjs` does.
- Do not edit `scripts/serve.mjs` to dodge a busy port; the wrapper scans
  (`bullet/scripts/serve.mjs`) and the start contract lives in
  `/home/kevin/linux-config/references/cli-and-shell.md`.
- Do not call a preview ready on the loopback URL alone; the run probes the
  tailnet URL too (`beat/scripts/serve.mjs`).
- Do not hand-place a card or a README shot; run
  `bullet/scripts/social-preview.mjs` or `brightwick/scripts/social-preview.cjs`.
- Do not capture in Firefox; `bullet/scripts/chrome.cjs` and
  `bullet/scripts/social-preview.mjs` launch Chrome.
- Do not open a game README with setup; `brightwick/docs/user/` opens with the
  play link and the first key.- Do not restate palette hexes; they belong to
  `/home/kevin/coding/blood/bskills/skills/blood-ux/references/tokens.md`, which
  `blink/core/web.blood` and `bullet/web/style.css` already follow.

## Check before done

Run from the project root, in this order:

1. `node scripts/prepare.mjs` or `pnpm build` prints `built` or `current`.
2. `node scripts/verify.mjs` or `pnpm test` loads the wasm outside the browser.
3. `serve-web --init`, then `pnpm dev`: the log prints `Phone (tailnet):` and
   `Tailnet reached:`, and that URL answers.
4. `node scripts/social-preview.mjs` writes the card under 1 MB.
5. `node scripts/check-preview.mjs` and `node scripts/publish.mjs --verify`
   report matching bytes on the live URL.
6. `node scripts/verify-live.mjs vX.Y.Z` reports matching files on both routes.

## Boundaries

- `blood-app` owns manifests, workspace members, `scripts/check`, build templates
  and README section order; this skill adds the web pipeline only.
- `blood-ux` owns the identity tokens and the interaction floor; read
  `skills/blood-ux/references/tokens.md` instead of restating it, including the
  390, 768, 1280 and 1440 review widths.
- `tailscale-preview` owns the phone preview path and `serve-web` owns project
  start; `github-vercel` owns the Vercel Git link; `gh-publish` owns GitHub repo
  surfaces and the OG refresh; `blood-publish` owns the bloodstack.dev inventory,
  top-3 rule and changelog.
- `frontend-design` owns generic craft; `dark-theme` owns the Lavish palette;
  `cli-output` owns script emoji, `--plain` and `--json`.
