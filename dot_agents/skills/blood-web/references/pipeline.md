# Blood web pipeline: commands, checks and failure modes

Read this when you start, debug or verify a Blood WebAssembly web app or game.
Quotes come from `bullet`, `beat`, `brightwick`, `blink`, `bloodstack` and
`boutme` under `/home/kevin/coding/blood/`.

## Build

`bullet/scripts/build.mjs` and `beat/scripts/build.mjs` are the same twelve-line
script with a different entry and output name:

```js
execFileSync('blood', ['--frozen','build','bulletnative','--release','--target','wasm32-unknown-unknown','--emit','cdylib','-o',temp], {
  stdio:'inherit', env:{...process.env, BLOOD_WASM_LD:process.env.BLOOD_WASM_LD || 'wasm-ld-19'}
})
```

Rules the two share: `--frozen` so the compiler version cannot drift, `-o` into
`.blood/` so a failed compile leaves no half-written `web/` file,
`renameSync` into `web/<name>.wasm`, `rmSync` in `finally`.

`brightwick/scripts/prepare.mjs` adds caching. It builds one list from
`workspace.blood`, `package.lock`, `package.json` and every `*.blood` in the core
and native package directories, hashes it with sha256, and compares the
signature with `.blood/brightwick.inputs`. Equal signature: return `current`.
Different: compile, then re-fingerprint and loop until the inputs stop changing,
so an editor save mid-compile cannot record mixed inputs as current. It also
puts `~/.blood/bin` on `PATH` before calling `blood`.

`--vercel` mode does not build. It compares `deploy/brightwick.inputs` with the
signature of `deploy/brightwick.wasm`, throws `Stale Wasm release. Run pnpm
refresh-wasm and commit deploy/.` on mismatch, then copies the release into
`web/brightwick.wasm` and `assets/social-preview.png` into
`web/social-preview.png`.

`bloodstack/vercel.json` and `brightwick/vercel.json` both set
`framework: null`. Brightwick sets `installCommand: ""`, because nothing is
installed at deploy time, and `buildCommand: node scripts/prepare.mjs --vercel`.
`boutme/vercel.json` uses `buildCommand: scripts/build --vercel` with an
`outputDirectory`.

## Verify the module

`beat/scripts/verify.mjs` proves three things before any publish: the wasm
instantiates in Node, `blood_alloc(1024,16)` returns a buffer whose `proof`
export length is between 50 and 1024, and the PNG bytes decode to the expected
2x1 pixels. `bullet/package.json` runs `node tests/replay.mjs` plus
`node --test tests/renderer.mjs tests/scene.mjs tests/runtime.mjs
tests/boot.mjs`.

## Serve

`serve-web --init` copies the wrapper to `scripts/serve.mjs`, then sets
`package.json` `dev` to `node scripts/serve.mjs dev` and `start` to
`node scripts/serve.mjs static`. It refuses to overwrite a differing wrapper or
an existing `dev` script without `--force`, and it preserves the file's indentation.

`bullet/package.json` does not use the two default modes. Both scripts run
`node scripts/build.mjs` and then `node scripts/serve.mjs static --dir web`.
`brightwick/package.json` points both at `pns`, defined as
`node scripts/prepare.mjs && node scripts/serve.mjs static --dir web`.

Output lines: `Open http://127.0.0.1:<port>`, then `Phone (tailnet):
http://<ip>:<port>`, then `Tailnet reached: <url>/ -> HTTP <status>`. The probe
runs `TAILNET_PROBE_MS = 30000` against the loopback URL first and the tailnet
URL second. Failure of either prints a warning, not a false success. Exit codes:
0 started, 2 usage, 3 runtime, 130 interrupt.

`--json` prints one object with `ok`, `host`, `port`, `url`, `tailnetUrl`,
`serveUrl`. `--plain` drops the glyphs. `--dry-run` prints the plan.

## Deploy

`bloodstack/scripts/executable_vercel-git` reads `.vercel/project.json`, checks
the project id and name, queries `/v9/projects/<id>`, and connects with
`vercel git connect https://github.com/blood-stack/bloodstack.git --yes` only
when `link` is null and `--dry-run` is absent. It exits 3 with
`Check Vercel login and GitHub App access` and the install URL when anything
differs, including an unexpected production branch.

`bloodstack/scripts/wait-for-domain.sh` takes `--url`, `--every`, `--max`,
`--plain` and `--dry-run`, prints one WORKING or NOT WORKING line per interval,
notifies once when the site starts working, and exits 0 working, 1 gave up, 2 bad
arguments.

`brightwick/scripts/verify-live.mjs vX.Y.Z` resolves the tag, reads every file
under `web/` at that commit plus `deploy/brightwick.wasm`, adds
`assets/social-preview.png` when the index carries `og:image`, and fetches them
six at a time against `https://brightwick-hp.vercel.app/` and
`https://bloodstack.dev/brightwick/`. A differing byte fails the tag.

`bullet/scripts/publish.mjs --verify` fetches the redirect target and then all
22 release files, asserting status 200, `application/wasm` for `bullet.wasm`, and
byte equality with the local `web/` and `assets/` copies.
`beat/scripts/publish.mjs --verify` does the same for its bundle.

## Card and screenshots

`bullet/scripts/social-preview.mjs` serves `web/` from a temporary
`127.0.0.1` server, launches Chrome, waits for `window.bullet.ready`, runs the
simulation until the HUD reads 55 FPS or more, pauses, and screenshots. It then
composes a 1280x640 card page, asserts the wordmark image is wider than 300 px,
asserts `document.documentElement.scrollWidth` is 1280 and that the brand block
stays inside its 480 px column, and quantizes with
`convert <raw> -colors 220 -dither FloydSteinberg -strip PNG8:<out>` before
asserting the file is under 1048576 bytes.

`brightwick/scripts/social-preview.cjs` renders the portrait from the live game:
it imports `runtime.js`, `renderer.js` and `emote-friends.js`, calls
`game.frame(...)`, and requires a `127.0.0.1` or `localhost` URL.

`bullet/scripts/chrome.cjs` is the QA harness. It allowlists the hostname
(`127.0.0.1`, `localhost`, `bloodstack.dev`), appends `?bench`, installs a
`AudioContext` shim to record which sounds loop, and pushes every page error,
console error and 4xx response into `problems`. Desktop runs at 1920x1080;
mobile runs at 360x800, 390x844, 430x932 and 844x390 with `hasTouch`. Each
mobile button must be at least 70 px, the fire button 96 px, and stay inside the
viewport. `--measure` runs three 60-second foreground samples and writes
`captures/run-<n>.json`.

## Accessibility floor

From `brightwick/web/index.html`: `aria-label` on every icon-only button,
`aria-keyshortcuts` on the shortcuts that have one, `aria-pressed` for toggles,
`aria-expanded` for the help and gear buttons, `role="status"` on
`#save-status`, `role="alert"` on `#restart-error`, `<dialog>` with
`aria-labelledby` and `aria-describedby`, `aria-haspopup="dialog"` on the
restart trigger, and the controls section split into `.touch` and `.keyboard`
lists so each audience reads only its own keys.

From `brightwick/web/main.js`: `const reducedMotion =
matchMedia('(prefers-reduced-motion: reduce)')` is read once at startup and
every branch checks `.matches` instead of animating regardless.

From `brightwick/web/style.css`: fixed chrome anchors on
`max(env(safe-area-inset-top), 20px)` and similar, the touch pad only appears
under `@media(any-pointer:coarse)`, and transitions are wrapped in
`@media(prefers-reduced-motion:no-preference)`. `bullet/web/style.css` defines
`--left`, `--right` and `--bottom` from the same insets, and
`blunge/web/src/styles.css` does the same with `--top`.

## Failure modes seen in these files

- A stale release passes a `--vercel` build silently unless the signature check
  runs; `brightwick/scripts/prepare.mjs` throws instead.
- A publish that copies files without a `--verify` pass ships a card the live
  page does not reference; `bullet/scripts/check-preview.mjs` catches that.
- A busy port edited out of `scripts/serve.mjs` breaks the shared wrapper; the
  wrapper scans instead (`bullet/scripts/serve.mjs`).
- A card captured from a stalled frame reports a false FPS; the generator pauses
  before the screenshot (`bullet/scripts/social-preview.mjs`).
