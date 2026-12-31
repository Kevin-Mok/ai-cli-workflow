# Bloodshot README hero for ai-cli-workflow

Status: in progress
Owner: Kevin
Skills: `blood-shot`, `gh-publish`

## Goal

Replace this repo's still hero proof with a Bloodshot film of the eight-agent
studio, delivered as `assets/ai-cli-workflow-hero.mp4` plus a poster PNG, linked
from the root README. Update every "six agents" claim to eight with evidence.

## Assumptions

- The film's subject is the live studio grid (eight agent panes), captured from
  the real desktop on `:1` rather than the pasted picture, which never reaches
  disk in this harness.
- The film project lives in `~/coding/blood/bhero` (a checkout of
  `anomalyco/bloodshot` on `dev`); the repo reference at
  `~/coding/blood/official/bloodshot` stays read-only.
- The delivered MP4 and poster are tracked in `linux-config/assets/`; the film
  source stays in `bhero` and is referenced from the plan, not copied here.
- GitHub README embeds play an MP4 only through a link or a `<video>` tag on
  supported surfaces; the poster PNG stays the fallback image.

## Blocker

Host dependencies need root. `./scripts/bloodshot setup` in `bhero` reports 9
missing items: clang, libavcodec/libavformat/libavutil/libswscale dev headers,
GLU, and wgpu-native (headers plus library). wgpu-native is already extracted to
`~/.local/opt/wgpu-29`.

One command now owns the whole host repair:
`~/linux-config/scripts/executable_setup-bloodshot` (installed as
`~/scripts/setup-bloodshot`). It installs the missing apt packages with sudo,
extracts wgpu-native when absent, runs the checkout's `setup`, and prints the
CLI version. `--dry-run` prints the plan and changes nothing.

## Steps

- [x] Install `bloodshot` CLI 0.1.2 and read the API, first-film, setup and
      command references.
- [x] Clone `bhero`, run `./scripts/bloodshot setup`: pinned Blood 0.0.23 and
      pkg snapshot `f3fc22cb0` downloaded.
- [x] Extract the pinned wgpu-native release to `~/.local/opt/wgpu-29`.
- [x] Install the apt build dependencies through `setup-bloodshot`.
- [x] Discover that Ubuntu's default `clang` 18 lacks C23 `#embed`; `verify`
      fails with `invalid application of 'sizeof' to an incomplete type`. The
      script now exports `BLOOD_CC=clang-19` when 19 is installed.
- [x] Smoke-verify the host: `verify copper_relay` -> `CLEAN (150 frames,
      0 findings, 1 warning)`, 48-151 ms on the CPU verifier.
- [ ] Capture the live eight-pane grid from `:1` and confirm with OCR that eight
      agent panes are present.
- [ ] Write the film in `src/examples/flagship/`, exposed controls for the
      grid, and reach `verify` -> `CLEAN` and `--lint` clean.
- [ ] Render with `render`, run `qa`, and read frames back with `frames`.
- [ ] Deliver `assets/ai-cli-workflow-hero.mp4` and a poster PNG.
- [ ] Update README/About claims from six to eight agents and re-run the
      readme gate, contract test and Blink audit.
- [ ] Regenerate `assets/social-preview.png` from the film poster.
- [ ] Commit and push, then report frame hashes and the exact commands.

## Risks

- Vulkan driver on this AMD host is RADV; `BLOODSHOT_TRACE=auto` falls back to
  the CPU tracer if the GPU path fails.
- A desktop capture can include private windows; the film must use only the
  grid region, and the raw capture stays in `/tmp/opencode`.
- The picture never exists in this session; if the live grid is gone, capture is
  impossible and the plan must change.

## Review notes

- Host is ready and smoke-verified; the film itself is not written yet.
- The picture never exists in this session; if the live grid is gone, capture is
  impossible and the plan must change.
