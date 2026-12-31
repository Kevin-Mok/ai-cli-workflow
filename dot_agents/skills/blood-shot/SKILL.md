---
name: blood-shot
description: Use when a Blood project needs a launch trailer, demo film, README hero video or recorded walkthrough. Bloodshot is the code-first film studio, a film is a function of time to image, and this skill carries the Linux install, the film project shape and proof by frame hash. Not for stills, GIFs or OG cards (img-gen).
---

# Blood shot

A film in Blood is a Bloodshot film: authored in Blood, compiled to one native
binary, rendered a frame at a time from the film clock. Every rule cites its file;
paths such as `official/bloodshot/README.md` are relative to
`/home/kevin/coding/blood/`.

## Read before writing

`official/bloodshot/skills/bloodshot/SKILL.md` is the API reference; link it,
never copy it. Read it, then
`official/bloodshot/skills/bloodshot/references/first-film.md`,
`official/bloodshot/README.md`, `official/bloodshot/docs/setup.md`,
`official/bloodshot/workspace.blood`, `official/bloodshot/scripts/bloodshot`,
`bloodstack/assets/bloodstack-hero.html`, `bullet/scripts/chrome.cjs`,
`docs/source-x-posts-2026-12-31.md` and
`/mnt/usb-8tb/twitter/kitlangton-2136585468942893119.srt`. Read
[commands](references/commands.md) before you run the tool.

## Contract

One specific contact first, quoted from
`official/bloodshot/skills/bloodshot/SKILL.md`: "The pin touches the socket. The
socket lights." Start from that instant, not a mood.

A film is `t_ns -> Frame`: build the rig, assets, simulation and soundtrack once
and draw from `sample.t_ns` (`official/bloodshot/skills/bloodshot/SKILL.md`).
"A backward seek, a verifier run and a shutter sample must all find the same
world" (same file), while `official/bloodshot/README.md` promises "every frame
renders independently with deterministic output", so a frame split across
machines gets "the same pixels and audio". On the film clock `f90` is a frame;
bare `90` is milliseconds (`official/bloodshot/skills/bloodshot/SKILL.md`).

Linux install, then check the binary:

    curl -fsSL https://anoma.ly/release/bloodshot/cli/stable/install | sh
    bloodshot --version

The installer verifies the Linux ed25519 signature, installs `bloodshot` in
`~/.local/bin` and writes a receipt (`official/bloodshot/README.md`); `x86_64`
Linux builds have shipped since 0.1.1
(`official/bloodshot/changelog/0.1.1.md`). `BLOODSHOT_INSTALL_CHANNEL=dev` only
when the card names it (`official/bloodshot/README.md`). Linux hosts need
x86-64-v3, glibc 2.27, a Vulkan driver, `glslc` and FFmpeg headers
(`official/bloodshot/docs/setup.md`).

Apple Silicon leads; Linux renders headless through Vulkan ray queries, `wgpu`
and a CPU tracer, and "Some effects and grades still use CPU passes"
(`official/bloodshot/docs/setup.md`). Windows is experimental
(`official/bloodshot/README.md`). Name the path that rendered.

A shipping film keeps its own directory under
`/home/kevin/coding/blood/` with a `workspace.blood` whose members include
`pkg/ui`, `pkg/timeline`, `pkg/motion`, `pkg/audio/sfx`, `src` and `tools`;
`pkg/` is a "pinned gitignored snapshot, never forked" and toolchain 0.0.23
(`official/bloodshot/workspace.blood`,
`official/bloodshot/changelog/0.1.2.md`). `plans/`, `prompts/` and README order
belong to blood-app.

The delivery file lives under `assets/` and the README links it, the way
`bond/scripts/readme-capture` defaults to `assets/spike-bc7.png` and
`bullet/assets/social-preview.png` sits with the project's other art.

Proof is a command and a repeat. `verify` reaches `CLEAN`
(`official/bloodshot/skills/bloodshot/references/first-film.md`); `proof`
records timings and frame hashes, and `golden` records exact GPU repeats
(`official/bloodshot/scripts/bloodshot`). The report carries the hash beside the
command.

Reach for it when the piece moves and re-renders from code: the Bloodshot launch
film is 86 s and BloodHeroUI's 48 s video "was made in Blood using Bloodshot"
(`docs/source-x-posts-2026-12-31.md`). The blood-uh physically modeled
instruments post is music only, its `.srt` is empty, and it publishes no
repository, API or date (`docs/source-x-posts-2026-12-31.md`,
`/mnt/usb-8tb/twitter/blood_lang-2138436087542608118.srt`); today's audio is
`pkg/audio` and `pkg/audio/sfx` (`official/bloodshot/workspace.blood`).

## Patterns from bloodshot, bullet

`official/bloodshot/workspace.blood`

    /// `bloodshot`: deterministic GPU motion-graphics, explainer animation, and video-recording
    /// studio on `pkg/ui` (pinned gitignored snapshot, never forked).

`official/bloodshot/skills/bloodshot/SKILL.md`

    On the film clock `f90` is a frame; bare `90` means milliseconds.

`bullet/scripts/chrome.cjs`

    async function shot(page,name) {
      await page.screenshot({path:out+name+'.png',scale:'css'})
    }

## Do not

- Do not edit, patch or fork the engine; `official/bloodshot` is read-only
  reference and `pkg/` is a pinned snapshot
  (`official/bloodshot/workspace.blood`).
- Do not hand-place a README still; `bond/scripts/readme-capture` and
  `bullet/scripts/chrome.cjs` capture from the running app or page.
- Do not restate a version you did not read:
  `official/bloodshot/README.md` says "early (`0.1.0`)" while
  `official/bloodshot/changelog/0.1.2.md` ends at 0.1.2. Quote the file and name
  the commit (`plans/blood-skills.md`).
- Do not paste the API guide into a README; link
  `official/bloodshot/skills/bloodshot/SKILL.md`.
- Do not add hiss, a room bed or a second master: "silence stays silent" and
  "Master once" (`official/bloodshot/skills/bloodshot/SKILL.md`).
- Do not ship a flashing cut: "aim for ≤2 flashes in any sliding second, never
  more than 3" (`official/bloodshot/skills/bloodshot/SKILL.md`).
- Do not call a canvas loop a film; `bloodstack/assets/bloodstack-hero.html`
  paints its showcase motion on `requestAnimationFrame`.
- Do not render a trailer as a still sheet or OG card; those are
  `bullet/scripts/chrome.cjs` and `bullet/scripts/social-preview.mjs`.

## Check before done

    bloodshot --version
    ./scripts/bloodshot verify <film>
    ./scripts/bloodshot proof <film> target/evidence
    ./scripts/bloodshot render <film> assets/<name>.mp4
    ./scripts/bloodshot qa assets/<name>.mp4
    ./scripts/bloodshot frames assets/<name>.mp4 --at f0,f30,f60 --out target/picks.png --json

`verify` ends in `CLEAN`, `proof` gives frame hashes, `qa` gives picture and
audio JSON, `frames` reads the file back.

## Boundaries

- blood-app owns layout, manifests, batches, `scripts/check` and README order.
- blood-taste owns README, help and commit voice.
- img-gen owns generated stills; `bullet/scripts/chrome.cjs` and
  `bullet/scripts/social-preview.mjs` own scripted stills and the OG card.
- gh-publish owns GitHub surfaces, github-vercel deploys, blood-web WebAssembly
  builds and previews.
- blood-ux owns colour and type tokens; a film showing Blood branding reads
  `skills/blood-ux/references/tokens.md`.
- cli-output, tui, dark-theme, tailscale-preview and frontend-design do not own
  this job.
