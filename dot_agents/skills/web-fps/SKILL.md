---
name: web-fps
description: >-
  Use when a web page or game stutters, drops below 60 fps, needs an on-screen FPS meter, or needs Low/Medium/High/Epic graphics presets with auto detection: add a frame meter and hold 60 Hz by scaling resolution and effects from measured frame time.
---

# Web FPS

Make a browser page hold 60 fps by measuring frame delivery, scaling the
expensive knobs, and showing the result. Ship three things together: a frame
meter users can toggle, quality presets (Low, Medium, High, Epic), and an Auto
mode that picks the highest level that still holds 60.

A page cannot be made faster by guessing. Measure first, then change one knob
per test, and re-measure on the device that stutters.

## 1. Get an honest frame clock

Run the simulation and the renderer from one `requestAnimationFrame` loop and
measure the delivered timestamps, not the work you scheduled.

```js
let last = 0
function frame(now) {
  const ms = Math.min(now - (last || now), 100) // 100 ms clamp: one tab-switch stall must not poison the average
  last = now
  update(ms)   // sim + input
  render()     // draw
  requestAnimationFrame(frame)
}
requestAnimationFrame(frame)
```

Why clamp: a background tab, GPU warmup or a single GC pause can deliver a 900
ms frame. Without the clamp, one spike makes Auto drop three levels and the page
looks bad for a minute.

### Fixed-step simulation

Do not tie simulation speed to frame delivery. Accumulate time and step the
world in fixed 16.67 ms ticks; pass the leftover fraction to the renderer as
`alpha` for interpolation. A 144 Hz display then renders smoother without
running the game two and a half times faster.

```js
let rest = 0
function frame(now, ready) {
  const us = Math.round(Math.max(now, ready) * 1000)
  const elapsed = Math.max(0, us - (last ?? us)); last = us
  rest += Math.min(elapsed, 100000) * 60 // 60 Hz intent
  const ticks = Math.floor(rest / 1e6); rest %= 1e6
  step(ticks); draw(rest / 1e6)
}
```

Chrome can hand the first callback a timestamp taken before WebGL finished
initializing. Remember that start time as `ready` and clamp `now` to it, or the
first delta is negative.

## 2. Show the meter

Accumulate for a quarter second, then print rounded FPS. Faster updates flicker;
slower ones hide problems.

```js
let elapsed = 0, frames = 0
if (elapsed >= 250) {
  label.textContent = `${Math.round(frames * 1000 / elapsed)} FPS  ${canvas.width} × ${canvas.height}`
  elapsed = frames = 0
}
```

- Include the internal render buffer size. It explains why High looks sharper
  than Low and catches accidental DPR blowups.
- Keep the readout top right by default: monospace, `font-variant-numeric: tabular-nums`, transparent background, small text with a shadow, and clear of existing top-right controls. Move it only where that corner is occupied.
- Make it a checkbox in Settings, remember the choice in `localStorage`, and
  default it on for games. Wrap storage in `try {} catch {}`; private browsing
  throws.
- In-game frame time matters, not average page health. Do not report a
  browser-styled ticker that rounds up and flatters.

## 3. Define the preset ladder

Give every level a name, one numeric id, and a set of knobs. Put the numbers in
one table; never scatter quality conditionals through the renderer.

| Knob | Epic | High | Medium | Low |
| --- | --- | --- | --- | --- |
| Render pixel budget | 8.29 MP | 4.15 MP | 2.35 MP | 1.80 MP |
| Internal scale at 1080p | 1× DPR (min 1.25) | 1× DPR | 0.86× | 0.62× |
| Anisotropic taps | 8 | 4 | 2 | 1 |
| Shadows | long, scenery | long | short | off |
| Post/glow | on | off | off | off |
| Texture filter | linear + mipmap | linear + mipmap | nearest mip | nearest |
| FXAA / grain | off | off | on | on |

Order the ladder by measured cost on the target GPU. The cheap knobs go first
when correctness is free; resolution usually buys the most frames and costs the
least visual sense of loss in motion. Cap device pixel ratio at 2 for all levels
and let Epic raise its floor, because a 3× phone buffer is four times the pixels
for no visible gain.

Resolution math that keeps the same field of view:

```js
const budget = [8294400, 4147200, 2350000, 1800000]
const ratio = Math.min(Math.max(dpr, minDpr), 2, Math.sqrt(budget[level] / (w * h))
  * [1, 1, 0.86, 0.62][level])
canvas.width = Math.round(w * ratio); canvas.height = Math.round(h * ratio)
```

An 8.29 MP ceiling still allows native 3840 × 2160, and keeps a 4K screen at
Epic from silently drawing 33 MP mid-frame and dying.

Changing the buffer reallocates GPU resources. Debounce it: apply a new level
once per frame, skip a swap while a frame is in flight, and reuse textures
instead of recreating them when only a filter or effect gate changes.

## 4. Auto mode: highest level that holds 60

Judge on one-second windows of delivered frames. Two signals matter: average
FPS and how often a frame missed the display's refresh interval.

```js
const FLOOR = 55      // fps
const LOSS = 0.10     // share of frames that missed a refresh
const CLEAN = 0.06    // share of misses that still allows upscaling
```

- Estimate the refresh interval from the smallest stable `requestAnimationFrame`
  delta (60 Hz is 16.7 ms, 120 Hz 8.3 ms), then count a miss when a delta
  exceeds about 1.35× that interval. A fixed 17.25 ms "late" threshold
  misreads ordinary jitter on a 60 Hz page and can block Auto from ever
  upscaling, so derive lateness from the measured refresh instead.
- Step down one level when `fps < 55` or more than 10% of refreshes were missed;
  step down two when the page sits near half the display rate, because a 31 fps
  latch on a 60 Hz screen is one missed deadline per frame, not a mild deficit.
- Step up only after a sustained clean stretch, and increase the wait after each
  probe: 1 s, then double up to 60 s. Upscaling is the expensive mistake; a
  level that flaps every 2 s looks worse than one stable level below it.
- Clamp input spikes, ignore the first second after a preset change, and never
  adapt mid-frame.
- Fallback when a manual preset is chosen: manual values win and Auto stops.
  Persist the user's choice and restart the controller from the measured case
  when they switch back to Auto.
- Keep the highest level that held 60 before stepping down. Remember it for the
  session so a transient stall does not permanently punish the page.
- Defending 60 is only half the job. Once the page sits at its top level with
  clean windows, spend the spare budget on quality: probe an `overscale`
  multiplier above the preset's render scale (in 10% steps, capped around 1.5×)
  and keep the last value that still held 60. A miss lowers overscale before it
  drops a whole level, because resolution steps are cheaper and less visible
  than losing shadows or effects.
- Never claim headroom from a 60 Hz rAF loop alone: it is capped, so "still 60"
  is the only honest probe. Where WebGL2 offers
  `EXT_disjoint_timer_query_webgl2`, read real GPU time and stop probing when it
  approaches the frame budget. Honour thermal and battery reality: every failed
  probe doubles the next wait, and a phone on low power gets fewer probes, not a
  hotter device.

Ship the reference controller from `assets/web-fps.mjs` unless the project
already has an equivalent: it implements the meter, the ladder, the resolution
math and this controller in one dependency-free module.

## 5. Pages without a render loop

A blog, dashboard or marketing page has no frame loop and no texture budget. It
still benefits from a small honest meter and from turning itself down when it
does miss 60. Do not bolt on a four-level shader ladder it cannot honour; give
it the same four names only if a real cost knob exists behind each one.

Use `assets/web-fps-page.mjs`: a quarter-second meter, the refresh-relative
Auto controller above, and a `data-fps-quality` attribute (`epic`, `high`,
`medium`, `low`) on `<html>`. The page opts in with one CSS block keyed on that
attribute:

```css
[data-fps-quality="medium"] .fps-blur,
[data-fps-quality="low"] .fps-blur { filter: none !important }
[data-fps-quality="low"] .fps-animate { animation: none !important }
```

- Mark only genuinely expensive surfaces: blur/backdrop-filter, large box
  shadows, fullscreen fixed backgrounds, long keyframe animations.
- Cap any canvas buffer at 2× device pixel ratio even on a static page; a full
  page screenshot or chart still costs fill rate.
- Put the select in an existing settings surface. If the page has none, ship the
  meter and Auto alone and say so; a selector that changes nothing is worse
  than no selector.
- Auto starts at the page's current look. It does not invent effects the site
  never shipped; where a canvas or a `--fps-render-scale` consumer exists it may
  probe that scale up while frames stay clean, and must back down on a miss.

## 5. Diagnose before tuning

Read `references/frame-budget.md` when a page still misses 60 after presets, or
when the user reports jank they cannot reproduce. It covers the Chrome
performance panel, GPU vs CPU attribution, common costs (shadow maps, filters,
`backdrop-filter`, full-screen compositing, per-frame allocation), and how to
verify on 60 Hz and 120 Hz screens.

Measure with the real page, at real size, on the target device. A desktop
capture of a phone layout proves nothing.

## Report structure

When you finish, state:

1. measured before/after FPS with the device and display size
2. the knob changes per preset and what each bought
3. where the meter lives and how it is toggled
4. what Auto does under load and how fast it settles
5. what remains unmeasured, honestly

## Smoke check

- Meter shows a plausible number and both debug toggles persist across reload.
- All four presets apply without a visual pop, reallocation storm or console
  error.
- Auto settles within ~5 s and does not oscillate on a steady page.
- A 10 s run at the target level has no post-warmup frame over 2× budget, apart
  from a deliberate stall.
- Hiding the tab and returning does not change the level.
- Simulation speed is identical at every preset.
- Tier B: every advertised level changes a named CSS or buffer cost; the
  default look is unchanged on first load; reduced-motion users get the calm
  path without Auto fighting them.
