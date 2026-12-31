---
name: blood-heroui
description: Use when a Blood GUI needs many typed controls, charts or icons and you must choose between first-party pkg/ui and BloodHeroUI (PoraUI) on Linux, macOS, Windows or web. Not for retheming the shared Blood palette (blood-ux).
---

# BloodHeroUI (PoraUI) for a Blood GUI

Every rule names its source file; the set cites `official/BloodHeroUI`, `bond`,
`bitty` and `official/blood-code`. Quotes are from v0.4.0 at `4fb221b`
(Apache-2.0).

## Read before writing

- `official/BloodHeroUI/bindings/blood/skills/poraui-blood/SKILL.md` is the
  upstream API reference; link it, never copy it.
- `official/BloodHeroUI/bindings/blood/README.md` holds the manifest, first app
  and lockfile rule.
- `official/BloodHeroUI/bindings/blood/docs/platforms.md` holds host
  prerequisites and the Linux script.
- `official/BloodHeroUI/bindings/blood/docs/agents/components.md` holds the
  focus, colour, motion, chart and icon contracts.
- `official/BloodHeroUI/README.md` states the release facts.
- `official/blood-code/pkg/ui/README.md` is the first-party `ui` call shape.
- `bond/patches/ui/README.md` and `bond/workspace.blood` are the other path:
  first-party `pkg/ui` vendored and patched per change.
- `skills/blood-ux/references/tokens.md` is the house palette.

## Contract

**Choice, in the plan.**
- A project already on first-party `pkg/ui` with `patches/ui/` stays there: one
  file per change, `pkg-ui-<change>.patch`, paths starting `pkg/ui/`, applied by
  `scripts/vendor` (`bond/patches/ui/README.md`).
- A greenfield app that needs many controls, charts or icons takes BloodHeroUI.
  `official/BloodHeroUI/bindings/blood/skills/poraui-blood/SKILL.md` states
  "82 components across seven families"; `official/BloodHeroUI/bindings/blood/docs/agents/components.md`
  pins `poraui.theme.ICON_COUNT = 368`.
- `ui.kit` already ships switch, button, tabs, slider and toast controls
  (`official/blood-code/pkg/ui/README.md`); name what PoraUI buys: charts, icons
  and typed options.

**Install.** PoraUI targets Blood 0.0.28 and is not on a registry, so pin the
tag `v0.4.0` per package (`official/BloodHeroUI/bindings/blood/README.md`),
allow the `ui` FFI and its live-relayout callback, then lock:

```sh
blood pkg lock   # commit package.lock
blood load .
blood check
blood run
```

**Linux host.** From a checkout, `python3 scripts/linux/setup.py` downloads
wgpu-native 29.0.1 rev 1.1, checks SHA-256, installs headers and
`libwgpu_native.so` under `/usr/local`; `--check` verifies without writing and
`--wgpu-only` covers a runtime machine
(`official/BloodHeroUI/bindings/blood/docs/platforms.md`). Keep `BLOOD_DB`
outside the checkout, use `BLOOD_CC=clang-19`, and add `/usr/lib/llvm-19/bin`
to `PATH` on Ubuntu and Debian.

**Call shape.** State lives in the model and messages travel through `on`: "A
minimal app keeps input state in the model and emits into the current view"
(`official/BloodHeroUI/bindings/blood/skills/poraui-blood/SKILL.md`).

**House rules, from
`official/BloodHeroUI/bindings/blood/docs/agents/components.md`.**
- Focus: `Style.focus_for` on the shape that should outline that action, so
  focus is visible without colour; disabled actions carry `ui.DISABLED`.
- Colour: `.BloodRed` is PoraUI's crimson preset, `0xd91e3eff` dark and
  `0xbe1835ff` light
  (`official/BloodHeroUI/bindings/blood/packages/theme/chart_tests.blood`), not
  the `#ea2a43` house red. House ground, surface, rule, accent, ink and body
  come from `skills/blood-ux/references/tokens.md`.
- Paint: semantic `poraui.core.Color` states intent, `poraui.core.RgbaColor` is
  the linear pixel, `poraui.ink` converts, `poraui.for_blend` compensates
  translucent paint over a known surface. Chart colours reach 3:1 against
  surface and page in both modes; keep series order stable and change colour
  only for status.
- Overlays: mount last in a viewport stack; keyboard dismissal through
  `poraui.OverlayState.dismiss`, pointer through `dismiss_quiet`.
- Motion: one transition per property through scoped `v.spring` or
  `v.spring_size()`, gated on reduced motion.
- Build `--release` and watch the motion before claiming it works: a reviewer
  saw pop-ups stutter on a debug build, fixed by the release build
  (https://news.sulat.com/2026/12/27/bloodherui, in
  `references/evidence-map.md`); the four-platform claim is in
  `docs/source-x-posts-2026-12-31.md`.

## Patterns from BloodHeroUI, bond

Manifest pins, `official/BloodHeroUI/bindings/blood/README.md`:

```blood
Dep { name: "ui", source: .Blood, allow_ffi: true, allow_callbacks: ["blood_ui_live_relayout_cb"] }
Dep { name: "ui.app", source: .Blood, allow_ffi: true }
Dep { name: "poraui.core", source: .Git { url: "https://github.com/Porabuild/PoraUI.git", tag: "v0.4.0", path: "bindings/blood/packages/core" } }
Dep { name: "poraui.theme", source: .Git { url: "https://github.com/Porabuild/PoraUI.git", tag: "v0.4.0", path: "bindings/blood/packages/theme" } }
Dep { name: "poraui", source: .Git { url: "https://github.com/Porabuild/PoraUI.git", tag: "v0.4.0", path: "bindings/blood/packages/components" } }
```

Entry point, `official/BloodHeroUI/bindings/blood/README.md`:

```blood
pub fn main() -> u8 {
    provide { ui.WindowHost } {
        let model = Model { theme: poraui.theme.Theme.skin(.Dark, .BloodRed) }
        ui.app.run("PoraUI", 560.0, 480.0, move model, draw, on)
    }
}
```

The other path, `bond/patches/ui/README.md`: "`scripts/vendor` applies every
`*.patch` here with `git apply` after copying".

## Do not

- Do not edit a vendored package: `bond/workspace.blood` copies `pkg/` members
  and `bond/patches/ui/README.md` carries every change as a patch.
- Do not keep view state in locals or send a message from `draw`; follow the
  model and `on` shape in
  `official/BloodHeroUI/bindings/blood/skills/poraui-blood/SKILL.md`.
- Do not hard-code an rgb inside an app: `bitty/vendor/ui.tokens/README.md` ships
  shared surface and ink roles, with values in
  `skills/blood-ux/references/tokens.md`.
- Do not call `.BloodRed` the house red.
- Do not edit `official/BloodHeroUI`, a read-only checkout, or copy the upstream
  skill prose; link its path.

## Check before done

```sh
blood pkg lock && git status --short package.lock
blood check
blood lint
blood test --guard
blood build <entry> --release
python3 bindings/blood/scripts/linux/setup.py --check
```

Run the built window and read the motion; on the `pkg/ui` path, each patch
carries its own `xvfb-run` check.

## Boundaries

- `blood-gui` owns the first-party `pkg/ui` plus `patches/ui/` path, vendoring,
  theme sources and the C ABI.
- `blood-ux` owns the tokens and UX floor, including
  `skills/blood-ux/references/tokens.md`.
- `blood-web` owns the wasm build, serve and OG pipeline.
- `blood-app` owns manifests, workspace shape and `scripts/check`.
- `tui` owns OpenTUI terminal apps; BloodHeroUI is native or web.
- `dark-theme` owns the Lavish palette; `frontend-design` owns generic craft.
