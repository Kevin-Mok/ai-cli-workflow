---
name: blood-publish
description: Use when publishing or refreshing a Blood project's public surfaces (blood-stack origin, Blink audit, OG card, bloodstack.dev inventory, changelog, live check). Not for README, About or topic polish on its own (gh-publish).
---

# Publishing a Blood project

Covers the Blood layer over a repository publish: the `blood-stack`
organization, the Blink link audit, the OG card, the bloodstack.dev inventory
and its featured three, the profile showcase, the changelog and the live check.
Every rule below carries its path and rests on at least two projects.

## Read before writing

`/home/kevin/.agents/skills/gh-publish/SKILL.md`,
`/home/kevin/linux-config/AGENTS.md`,
`/home/kevin/linux-config/dot_agents/skills/feedback-memory/feedback.log`,
`bloodstack/plans/prototype/index.html`,
`bloodstack/plans/prototype-checks/inventory.test.mjs`,
`bloodstack/scripts/social-preview.mjs`, `bullet/scripts/publish.mjs`,
`bullet/scripts/check-preview.mjs`, `bullet/scripts/social-preview.mjs`,
`bullet/CHANGELOG.md`, `bar/CHANGELOG.md`, `bxyt/CHANGELOG.md`,
`brightwick/CHANGELOG.md`, `brightwick/scripts/social-preview.cjs`,
`github/profile/README.md`, `github/docs/task-status.md`, `bmux/AGENTS.md`,
`blink/README.md`.

## Contract

- **Organization.** `feedback.log` line 134: "Publish Blood apps under the
  GitHub organization blood-stack by default in $gh-publish".
  `bmux/AGENTS.md`: `origin` is `git@github.com:blood-stack/bmux.git`, and
  "only the orchestrator pushes". `gh-publish` checks it first.
- **Blink, twice.** `/home/kevin/linux-config/AGENTS.md` requires the audit
  before and after any preview change and opens previews in Chrome, never
  Firefox. `blink/README.md` shows the per-field report.
- **Card from the generator.** AGENTS line 53: a `gh-publish` refresh reruns
  the audit and regenerates the card with "the repo's own generator".
  `bloodstack/scripts/social-preview.mjs` composes "the real site header" into
  a 1280x640 card. `bullet/scripts/social-preview.mjs`: "Never invents UI: the
  screenshot is the real page captured from the local build";
  `brightwick/scripts/social-preview.cjs` asserts "Use the local game URL".
- **Live card before the word published.** AGENTS line 53: "A new project is
  not published until the live card serves the new image".
  `bullet/scripts/check-preview.mjs` proves it: the live head names the PNG
  in both image tags and serves bytes equal to `assets/social-preview.png`.
  `bullet/scripts/publish.mjs --verify` applies that test to every release
  file.
- **Featured three, one change.** AGENTS line 54: the first three projects in
  `bloodstack/plans/prototype/index.html` are the featured set and the card
  must highlight them; moving one there updates hero lead links, TOC order,
  section edition numbers, `bloodstack/plans/prototype-checks/inventory.test.mjs`
  `projects`, README order and the card "in one change". The test pins lead
  hrefs to `projects.slice(0, 3)`, the TOC to `['top', ...projects]`, editions
  to `01`..`NN`, and the count text to title, description, `og:description`,
  lead, TOC count and TOC label. Source links are pinned too: blink `/blink/`,
  blooddisk upstream, boutme `https://kevin-mok.com/`, others
  `https://github.com/blood-stack/<id>`.
- **Profile showcase.** AGENTS line 55: "capture a catchy real GIF of each
  featured project from its live bloodstack.dev demo, keep every GIF looping
  and under 8 MB, and refresh the capture when the featured set changes".
  `github/profile/README.md` still points at sized `.jpg` stills pinned to a
  raw revision, as `github/docs/task-status.md` puts it, "pins local captures
  to their published revision": the refresh replaces stills with GIFs.
- **Changelog per bump.** AGENTS keeps prior entries and adds "a versioned
  changelog entry" for every bump "including patch releases".
  `bar/CHANGELOG.md` opens `## Blood 0.0.26` with a verb-first line;
  `bxyt/CHANGELOG.md` `## 0.2.0 — 2026-12-28` with verb-first bullets;
  `brightwick/CHANGELOG.md` `## v3.3.0` with one bold lead per change.
- **Deployed bytes.** AGENTS: deploy every Bullet change to
  `https://bloodstack.dev/bullet/` and every Brightwick fix to
  `https://brightwick-hp.vercel.app/`, with version tags verified at
  `https://bloodstack.dev/brightwick/`. `bullet/scripts/publish.mjs` refuses
  a dirty site path, runs the site tests, then copies the release files.

## Patterns from bullet, bloodstack

`bullet/scripts/check-preview.mjs`, after the line that sets `url` to the
PNG's public address:

```js
const image = await fetch(url)
assert.equal(image.status,200,url)
assert.match(image.headers.get('content-type'),/^image\/png\b/)
assert.ok(Buffer.from(await image.arrayBuffer()).equals(readFileSync(new URL('../assets/social-preview.png',import.meta.url))),'Published artwork differs')
```

`bloodstack/plans/prototype-checks/inventory.test.mjs`:

```js
const lead = html.split('class="lead"')[1].split('</p>')[0]
assert.deepEqual([...lead.matchAll(/href="#([^"]+)"/g)].map(m => m[1]), projects.slice(0, 3))
const toc = html.split('id="toc"')[1].split('</nav>')[0]
assert.deepEqual([...toc.matchAll(/href="#([^"]+)"/g)].map(m => m[1]), ['top', ...projects])
```

## Do not

- Do not draw or retouch a card by hand. `gh-publish` bans inventing UI,
  `bullet/scripts/social-preview.mjs` reruns the live page, and
  `brightwick/scripts/social-preview.cjs` refuses a remote URL.
- Do not publish with a personal remote. `bmux/AGENTS.md` names the
  `blood-stack` origin and reserves pushes for the orchestrator.
- Do not stop at a copied file. `bullet/scripts/publish.mjs --verify` and
  `bullet/scripts/check-preview.mjs` compare served bytes.
- Do not skip the post-change audit. `/home/kevin/linux-config/AGENTS.md` asks
  for it before and after; `blink/README.md` shows the report.

## Check before done

Run each command in the checkout that owns it:

```sh
node scripts/social-preview.mjs
node scripts/publish.mjs --verify
node plans/prototype-checks/inventory.test.mjs
~/coding/blood/blink/target/blink https://bloodstack.dev/<name>/ --all --audit
gh repo view --json nameWithOwner
```

Published means every platform agrees on title, description and image, the
inventory test exits 0, and `--verify` matches every file.

## Boundaries

- `gh-publish` owns README order, the About line, topics, screenshots, the card
  as visual design and the Settings upload route. This skill adds the Blood
  targets only.
- `github-vercel` owns the Vercel Git connection; `tailscale-preview` owns the
  phone URL for a local preview.
- `blood-app` owns project layout, manifests, `scripts/check` and the build.
- `blood-taste` owns README and changelog voice; `blood-ux` owns the identity
  tokens. `dark-theme` owns Lavish palettes, `frontend-design` generic craft,
  `cli-output` terminal output, and `caveman` stays chat-only.
