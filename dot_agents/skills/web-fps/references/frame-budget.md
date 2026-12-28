# Frame budget and jank diagnosis

Read this when presets are in place and the page still misses 60, or when the
jank is reported but not reproducible. Work in this order: reproduce, attribute,
change one knob, re-measure.

## What 60 fps means

A frame has 16.67 ms. The browser does not give all of it to your code:
compositing and vsync overhead are real. Treat 16 ms as your ceiling and 14 ms as
comfortable. On a 120 Hz display `requestAnimationFrame` fires every 8.33 ms;
that does not double simulation speed and does not mean the page is fast. Aim
for no frame over two budgets after warmup, and judge smoothness by the share of
late frames, not the mean FPS alone. Mean FPS of 58 can hide a stutter every
other second.

## Reproduce honestly

- Run the real build on the reported device, display and window size. Browser
  "responsive" mode does not emulate a phone GPU.
- Turn the FPS meter on and watch for five seconds after the first render. Cold
  start compiles shaders and uploads textures; those frames are not steady state.
- Hide and show the tab once. Returning from a background tab can spike for
  seconds. A page that only stutters there is a lifecycle bug, not a renderer
  bug.
- Close devtools, or use the Performance panel rather than the console, since
  open devtools changes the timing of a small page.

## Attribute with the Chrome Performance panel

Record five seconds with the FPS meter visible:

1. Is the main-thread bar filled with JS, style/layout, or paint?
   - Long self-time under your frame callback: CPU work, allocations, or the
     simulation stepping too many ticks.
   - Style/layout blocks: DOM writes inside the loop, reading `offsetWidth`,
     `getComputedStyle` or bounding boxes per frame (layout thrash), CSS animations
     on layout properties.
   - Paint: large repaints, `backdrop-filter`/`filter: blur()`, box shadows,
     gradient stacks, `will-change` layers that never settle.
2. Is the GPU row overloaded with few CPU tasks? Then it is fill rate, overdraw,
   shadow maps, post-processing or a huge canvas.
3. Are there many small tasks instead of one? GC pauses from per-frame object
   allocation, promises per frame, `JSON.parse`/string building in the loop,
   `Object.keys` in hot code.
4. Open the frame in the flame chart and find the widest block. Fix that block,
   not the second-widest one.

Use `performance.mark`/`measure` around your own phases and read them in the
Timeline when the panel is ambiguous.

## Costs that dominate web games

Ordered by how often they are the real culprit:

| Cost | Symptom | Cheap fix |
| --- | --- | --- |
| Canvas/buffer pixels too large | GPU full, saturated, fans | Cap DPR at 2, budget pixels per level (see SKILL.md) |
| Shadow map resolution and passes | GPU heavy, one draw per light | Smaller map, one light, static baking |
| Full-screen postprocessing / bloom | GPU long bars, additive blend | Gate behind Epic, half-resolution bloom |
| `backdrop-filter`, big `filter: blur` | Compositor and paint spikes | Flat colors, or one small blurred element |
| Overdraw from particles and transparent quads | GPU fill, worse at high res | Fewer, larger sprites; cap particle count |
| Per-frame allocation | GC sawtooth in the profile | Reuse typed arrays and vectors |
| Peaked geometry / vertex count | Vertex bound on weak GPUs | Instance, merge, LOD |
| Fragmented textures / rebinds | Many tiny GPU tasks | Atlas, batch state changes |
| Layout thrash in HUD code | Style + layout every frame | Update the DOM only when a value changes |
| Fixed-step catch-up spiral | Frame time grows under load | Cap ticks per frame, drop simulation time |

## Change one knob per test

Ordered, least visible first:

1. Cap `devicePixelRatio` and the render buffer.
2. Turn off postprocessing and extra lights.
3. Reduce shadow map size, then shadow casters.
4. Replace blurred/filtered surfaces with flat ones.
5. Cut particle counts and transparent overdraw.
6. Reduce draw calls by instancing and atlasing.
7. Only then rewrite the hot loop or move work into a worker.

Re-measure after each step. A step that buys under 3% is not worth the risk; roll
it back.

## Verify at 60 and 120 Hz

The preset ladder must produce the same simulation speed on every display.
Check with a fixed-step sim and an interpolation alpha: at 120 Hz the renderer
draws twice per tick; at 60 it draws once. Log tick count and elapsed seconds
over 10 s in both cases and compare. If they diverge, the loop is wrong.

Also verify:

- `visibilitychange` does not leave the controller in a half-stepped state.
- Auto does not change level while the user is dragging the canvas, opening a
  menu, or loading.
- The lowest level still renders a recognisable page: keep text, HUD and hit
  feedback crisp even at 0.5× buffer scale by drawing the HUD in CSS over the
  canvas.
- Every level keeps the same input feel and physics.
