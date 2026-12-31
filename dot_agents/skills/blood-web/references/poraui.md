# PoraUI in the browser

Read this before you build a Blood web app with
[PoraUI](https://github.com/Porabuild/PoraUI) (BloodHeroUI, Apache-2.0). The
working example is `burn/web/`. The component API is in
`official/BloodHeroUI/bindings/blood/skills/poraui-blood/SKILL.md`.

## Choose it or not

| Page | Use |
|---|---|
| Many typed controls, tables, meters or interactive charts | PoraUI |
| Text, links, a form or a landing page | hand-written HTML and CSS |
| Game with its own renderer | your own canvas, as in `bullet/web/` |

PoraUI draws on a canvas and mirrors controls into hidden HTML for keyboards
and screen readers. It costs about 1 MB of Wasm (1,052,943 bytes for a heading,
a meter and one bar chart) before compression.

## Set it up

1. Give the web app its own workspace. PoraUI v0.4.0 needs Blood 0.0.28; a CLI on
   an older pin keeps it, and the two share only JSON (`burn/web/workspace.blood`).
2. Pin `poraui`, `poraui.core`, `poraui.theme` and `poraui.scene` by Git tag, and
   take `ui` and `ui.web` from `.Blood` (`burn/web/app/package.blood`). List every
   browser export under `ffi: Ffi { symbols: [...] }`.
3. Vendor the PoraUI and Blood sources at the same tags for the JavaScript
   runtime, and check the commit (`burn/web/scripts/vendor`).
4. Derive the exports from upstream `gallery/web.blood` and keep its MIT and
   Apache notices (`burn/web/app/frame.blood`).
5. Stage with PoraUI's `stage_runtime` (`burn/web/scripts/stage.py`). It patches
   `ui.web` 0.0.28, which does not draw chart triangles by itself, and copies the
   licence files. Do not copy the JavaScript by hand.
6. Add app calls such as "new data" through `window_plugin`, not by editing
   staged files (`add_bridge` in `burn/web/scripts/stage.py`).

## Failures already met

| Symptom | Cause and fix |
|---|---|
| Page stays on its first frame after new data | A message changes state but does not draw. Call the host's `send()` from `onStart` after it (`burn/web/host/burn.js`) |
| `surface trapped and must be reopened` with no earlier error | The host closed the surface, for example when the GPU was lost. Handle `onError` and `onTeardown`, show an alert and stop calling it |
| `WebGPU` is reported but the screenshot is black | Headless Chrome may not capture WebGPU. Compare with a canvas cleared to red, then check pixels in a visible window |
| Fixture values match but `std.json.Value` differs | `100` and `100.0` are different values. Store the fixture as Blood encodes it |

## Rules

- WebGPU and `navigator.clipboard` need HTTPS or `localhost`. On a phone use
  Tailscale HTTPS, not `http://<ip>`.
- Test both renderers: with WebGPU, and with `navigator.gpu` removed so Canvas 2D
  draws.
- `ui.Cmds` has no clipboard command. Export the pending text and write it from
  JavaScript inside the same click (`burn_take_copy` in `burn/web/app/frame.blood`).
- Build chart data when the data changes, never inside `draw`.
- Keep Inter for PoraUI text; its browser text metrics are built for that face.
  Colours still come from the `blood-ux` tokens through `ThemeDocument`
  (`burn/web/app/model.blood`).
