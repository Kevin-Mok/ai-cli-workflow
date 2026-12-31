# Blood identity tokens

Kevin's Blood projects share one fixed identity: near-black ground, a single
red accent, Hack mono for type, sharp corners, no shadow, gradient or
animation. bloodstack's review fixes it in one sentence: "Identity is fixed and
must survive: near-black ground, single red accent, Hack mono for all type"
(`bloodstack/docs/bloodstack-ux-chatgpt-review.md`).

The `blood-ux` skill links this file. Read it when styling any Blood surface:
web, GUI, TUI or CLI. Cite a value from here instead of inventing one.

## Web identity

| Role | Hex | Appears in |
|---|---|---|
| ground | `#0a0a0a` | `bloodstack/plans/prototype/style.css`, `blink/core/web.blood`, `bouncer/plans/bouncer.md` |
| surface | `#131211` | same three |
| surface-2 | `#171514` | `blink/core/web.blood` |
| rule | `#343230` | same three |
| red | `#ea2a43` | same three; bitty's focus colour in `bitty/app/theme.blood` |
| red-text / link | `#ff4258` | same three |
| ink | `#f4f2ee` | same three |
| body | `#a8a5a0` | same three |

`color-scheme: dark` everywhere. Background is a flat ground or a dotted radial
in the rule colour (blink). No light branch.

## Type

| Face | Where |
|---|---|
| Hack mono | bloodstack (self-hosted woff2), blink, beat; the default |
| OpenMono Kinky 400 / Cond 500 | bouncer (`bouncer/assets/fonts/`), Cond for the uppercase wordmark |
| JetBrains Mono | boutme (`boutme/web/desktop.css`) |
| system-ui + Georgia headings | brightwick (`brightwick/web/style.css`) |
| Inter, only for text PoraUI draws | burn (`burn/web/host/style.css`); its browser text metrics need it |
| Arial, tabular-nums, skewed wordmark | blunge (`blunge/web/src/styles.css`) |

Body sizes sit at 15-17 px on web with `clamp()`; terminal faces stay 13-16 px.
Line height 1.4-1.7.

## Corners

| Radius | Project |
|---|---|
| 0 | blink (square), bouncer spec ("2 px corners" for controls) |
| 2 | bloodstack, bouncer |
| 3 | bullet HUD |
| 4 | blunge buttons |
| 7 | beat buttons |
| 13 | boutme (documented exception) |
| 24 | brightwick (documented exception, cozy game) |

bouncer's rule, quoted from its plan: "2 px corners, no shadow, no gradient, no
animation". Web projects follow it except boutme and brightwick, whose art
direction says otherwise.

## Variant palettes

Each keeps the same structure: ground, surface, rule, accent, ink, body.

| Project | ground | accent | ink / other | File |
|---|---|---|---|---|
| bullet | `#0c0505` | `#f33323` hot, `#ff3a24` HUD | `#ffe8c9`, bone `#f6d1a1` | `bullet/web/style.css` |
| beat | `#101011` | `#ff4056` | `#f4f2ee`, surface `#1a191a`, rule `#423d3e` | `beat/web/style.css` |
| boutme | `#070609` | `#ff526b`, ruby `#ff3450` | `#f7f4f5`, muted `#bdb4ba`, line `#ffffff23` | `boutme/web/desktop.css` |
| blunge | `#0b0c10` | `#ff3451`, button `#c91435` | `#ffffff` | `blunge/web/src/styles.css` |
| brightwick | `#c2daec` sky | `#815138` border | `#41291d`, cream `#fff7e4`, greens `#175b4f` `#246654` `#23574d` | `brightwick/web/style.css` |

beat's heatmap scale, from empty to peak: `0x1b1718`, `0x650b19`, `0xb51029`,
`0xea2a43`, `0xff2438` (`beat/core/palette.blood`).

## Terminal tokens (`ui.tokens`)

`bitty/vendor/ui.tokens/theme.blood` and `bmux/pkg/ui/tokens/theme.blood` are
byte-identical. Use the `Tone` and `Ink` enums; never hard-code an rgb in an app.

Surfaces, one neutral hue (h 255), ΔL 0.03 apart (`DARK_TONES`):

| Tone | L | rgb | 256-colour |
|---|---|---|---|
| Sunken | 0.148 | `0x080b0f` | 232 |
| Base | 0.180 | `0x0f1216` | 233 |
| Raised | 0.212 | `0x15191e` | 234 |
| Overlay | 0.245 | `0x1d2126` | 235 |
| Selected | 0.278 | `0x232930` | 236 |

Inks (`DARK_INKS`), each with rgb, a 256-colour index and a 16-colour pen:

| Ink | rgb | 256 | 16 |
|---|---|---|---|
| Title / Text | `0xdee2e7` | 254 | default |
| Quiet | `0x9a9fa6` | 247 | dim |
| Faint | `0x73787f` | 244 | dim |
| Accent (Blood red) | `0xe8605b` | 167 | ANSI 1 |
| Link | `0x93baed` | 110 | ANSI 4 |
| Ok | `0x7ccd8e` | 114 | ANSI 2 bold |
| Warn | `0xe0ae57` | 179 | ANSI 3 bold |
| Danger | `0xfb9890` | 210 | ANSI 1 bold |

`LIGHT_TONES` and `LIGHT_INKS` mirror them for light terminals. Enums:
`Tone { Inherit, Sunken, Base, Raised, Overlay, Selected }` and
`Ink { Title, Text, Quiet, Faint, Accent, Link, Ok, Warn, Danger, Code { Tok } }`.
Key codes and modifiers live in `keys.blood` (`KEY_*`, `MOD_SHIFT`, `MOD_ALT`,
`MOD_CTRL`, `MOD_SUPER`, `MOD_HYPER`, `MOD_META`, `MOD_CAPS_LOCK`,
`MOD_NUM_LOCK`). Vocabulary: `bitty/vendor/ui.tokens/README.md`.

## CLI status colours

Truecolour SGR map from `burn/core/style.blood`: base `230;237;243`, green
`57;211;83`, yellow `227;179;65`, orange `255;150;60`, red `255;107;107`, cyan
`88;166;255`, dim `139;148;158`. `status_color()` pairs every status word with a
colour: USE NOW, SURPLUS and ON PACE green; THROTTLE and EXHAUSTED red; INFO
cyan; NO DATA, UNKNOWN, DISABLED and BUFFER yellow. The word always travels with
the colour.

## Desktop theme sources

bar reads `color7` from `~/.cache/wal/colors.sh` (pywal), default `#cbe4ff`, and
overrides styles 1-3 from i3 XResources `focus_bg`, `active_bg`, `inactive_bg`
and their text colours (`bar/native/state.c`). bitty keeps a `DESKTOP_THEME`
with background `0x00001B`, foreground `0xD8DADF` and a 16-colour ANSI ramp
(`bitty/app/theme.blood`).

## Status line grammar

bar's Pango blocks: workspaces left; `thermometer k | notification | volume |
song | calendar` right; emoji-led labels with a gap, blocks joined by `│`
(`bar/app/layout.blood`). bitty paints a one-row tab strip: focused slot in the
cursor colour with black text, other slots in the theme background
(`bitty/app/render.blood`).
