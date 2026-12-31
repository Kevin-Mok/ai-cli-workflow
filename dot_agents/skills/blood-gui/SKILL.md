---
name: blood-gui
description: Use when building or changing a native X11 or desktop GUI in Blood, including a change to the first-party pkg/ui stack. Not for choosing or using the BloodHeroUI component API (blood-heroui).
---

# Blood GUI: native windows on `pkg/ui`

Covers the native desktop path in Kevin's Blood GUIs: vendored `pkg/ui` members,
changes sent as patches, desktop theme sources, keyboard focus, the C boundary
and screenshot proof. Every rule cites at least two projects and the path it
came from. Paths are relative to `/home/kevin/coding/blood/` unless they start
with `/home/kevin/`.

## Read before writing

- `bond/workspace.blood`, `bond/patches/ui/README.md`, `bond/patches/ui/x11-id.patch`,
  `bond/scripts/vendor`, `bond/scripts/check-host`, `bond/scripts/readme-capture`,
  `bond/AGENTS.md`, `bond/native/package.blood`
- `bouncer/plans/bouncer.md` sections 3 and 5, `bouncer/native/draw.blood`,
  `bouncer/AGENTS.md`
- `bar/native/state.c`, `bitty/app/theme.blood`,
  `bitty/profiles/minimal/native/package.blood`
- `burst/package.blood`, `bvid/native/package.blood`, `bring/workspace.blood`
- `/home/kevin/.agents/skills/blood-app/references/layout.md`
- `/home/kevin/coding/blood/bskills/skills/blood-ux/references/tokens.md`

## Contract

**Vendor as workspace members.** `pkg/ui` and `pkg/ui/tokens` are members in
`bond/workspace.blood`, each carrying a comment on why; add `pkg/ui/app` the
same way, as `bring/workspace.blood` does. Blood refuses the window package's C
when it is fetched instead of vendored (`bond/scripts/vendor`).

**Upstream changes are patches.** One file per change in `patches/ui/`, named
`pkg-ui-<change>.patch`, every path inside starting `pkg/ui/`
(`bond/patches/ui/README.md`). `scripts/vendor` applies each with `git apply`
after copying and stops when a patch no longer applies. Never edit `pkg/`; it is
generated (`bond/AGENTS.md`). A real patch touches three files, and
`bond/patches/ui/x11-id.patch` adds `pub fn Window.x11_id(sh: ui.Window) -> u64`.

**Each patch carries its own check under `xvfb-run`.** `bond/scripts/check-host`
runs `xvfb-run -a -s "-screen 0 1920x1080x24 -noreset" bash "scripts/host/$n.sh"`
and prints `PASS host NAME` per check, with `-noreset` keeping an `Xft.dpi`
property alive between the short-lived clients.

**Geometry and feel.** From `bouncer/plans/bouncer.md`: "2 px corners, no
shadow, no gradient, no animation", and "Tab and Shift+Tab reach every control,
Enter activates, Escape goes back. Focus has a 2 px ink outline."

**Draw through a named API.** `bouncer/native/draw.blood` declares
`fn rect(x: f64, y: f64, w: f64, h: f64, radius: f64, rgb: u32, stroke: f64)` and
`fn text(face: i32, x: f64, y: f64, size: f64, rgb: u32, utf8: std.ffi.CStr) -> f64`;
`stroke` 0 means fill (`bouncer/plans/bouncer.md`). Raw X11 stays in the one
native package that declares `ffi` (`bond/native/package.blood`,
`bvid/native/package.blood`).

**Desktop theme sources, in this order.** `bar/native/state.c` starts from
`wal[8]="#cbe4ff";`, then `theme()` overrides styles 1-3 from i3
XResources `focus_bg`, `active_bg`, `inactive_bg` and their `_text` keys, and
`read_local()` takes `color7=` from `g_get_user_cache_dir()/wal/colors.sh`
(pywal). `valid_color` rejects a malformed value, so the default stands.

**Platform pieces sit behind a profile.** `scripts/build --profile minimal`
overlays `bitty/profiles/minimal/native/package.blood`, which keeps the links the
surface needs, stubs the missing C and sets `-DBITTY_PROFILE_MINIMAL=1`.

**`Vec<str>` never crosses the C ABI.** `bouncer/AGENTS.md`: "Pass argument lists
as one `[u8]` block of NUL-terminated strings". `bouncer/plans/bouncer.md` takes
`const char *argv, size_t argv_len` and counts every NUL in the length.

**Screenshot proof.** `bond/scripts/readme-capture` opens the window on a private
Xvfb with software Vulkan, crops to its geometry and prints
`captured OUT WIDTHxHEIGHT mean=MEAN`. `bond/README.md` states every screenshot
comes from that script.

**Palette.** Colours come from
`/home/kevin/coding/blood/bskills/skills/blood-ux/references/tokens.md`;
`bitty/app/theme.blood` pins the same accent as `FOCUS_R`, `FOCUS_G`, `FOCUS_B`
= `0xEA`, `0x2A`, `0x43`.

## Patterns from bond, bouncer

`bond/workspace.blood`, verbatim:

```text
    members: [
        "core", "native", "app",
        "pkg/bvnative",
        "pkg/abi", "pkg/ui", "pkg/ui/authority", "pkg/ui/doc", "pkg/ui/handoff", "pkg/ui/render_plan", "pkg/ui/tokens", "pkg/verify",
    ]
```

`bouncer/plans/bouncer.md`:

```text
- Tab and Shift+Tab reach every control, Enter activates, Escape goes back. Focus has a 2 px ink outline.
```

## Do not

- Do not edit `pkg/` or hand-copy a vendored package into Git. `bond/AGENTS.md`
  sends every change to `patches/ui/*.patch`; `bond/scripts/vendor` recopies the
  pristine sources.
- Do not put X11 calls or an `ffi` block in the app package. `bouncer` draws in
  `bouncer/native/draw.blood`; `bond` keeps C in `bond/native/package.blood`.
- Do not pass a `Vec<str>` across the C ABI. `bouncer/AGENTS.md` sends a
  NUL-terminated byte block.
- Do not hard-code a desktop colour the environment publishes.
  `bar/native/state.c` defaults to `#cbe4ff`, then reads i3 XResources and pywal
  `color7`.
- Do not add a shadow, gradient or animation, and do not let focus show by
  colour alone. `bouncer/plans/bouncer.md` fixes 2 px corners and a 2 px ink
  outline.
- Do not hand-place a README screenshot or a private desktop capture.
  `bond/scripts/readme-capture` captures on a private Xvfb.
- Do not invent a hex value. `bouncer/plans/bouncer.md` and
  `bitty/app/theme.blood` both cite the identity accent.

## Check before done

- `scripts/vendor`, which fails on a stale patch.
- `scripts/check-host`, printing `PASS host NAME` per X11 patch.
- `blood check core native app`, which `bond/scripts/check-host` runs first.
- `scripts/check FILE MIN`, printing `PASS FILE N tests` (`bond/AGENTS.md`).
- `scripts/readme-capture`, printing `captured OUT WIDTHxHEIGHT mean=MEAN`; a
  mean near zero means the window never painted.
- `scripts/lint-skill skills/blood-gui` in `bskills`, printing
  `PASS blood-gui <N> bytes` last.

## Boundaries

- `blood-app` owns manifests, script templates, FFI shapes, dev gates and
  README order; this skill only selects GUI members and patches.
- `blood-heroui` owns the BloodHeroUI (PoraUI) component API and the choice
  between it and first-party `pkg/ui` with patches.
- `blood-ux` owns the token table and the UX floor; read its
  `references/tokens.md` instead of restating colours here.
- `blood-web` owns WebAssembly and `serve-web`; `blood-shot` films; `cli-output`
  CLI emoji and `--plain`; `tui` terminal UIs; `dark-theme` the Lavish palette;
  `gh-publish` GitHub surfaces; `tailscale-preview` phone previews;
  `frontend-design` generic frontend craft.
