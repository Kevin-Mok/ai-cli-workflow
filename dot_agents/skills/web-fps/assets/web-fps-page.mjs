// Tier B: a frame meter and Auto quality for pages with no render loop.
// Drop this in a static page, point it at a label and an optional select:
//
//   import { createPagePerf } from './web-fps-page.mjs'
//   const perf = createPagePerf({ label, select, storageKey: 'site.perf' })
//   // in the page's existing rAF loop, or call perf.tick(now) from setInterval fallback
//
// The controller sets `data-fps-quality` to epic | high | medium | low on <html>.
// Ship one CSS block that spends its budget on those names; on pages with no
// effect CSS below epic the page simply keeps its look and the meter stays
// honest. Never invent a level for a page that has nothing to change.

const LEVELS = ['epic', 'high', 'medium', 'low']
const POLL = 1000
const STALL = 100
const FLOOR = 55
const LOSS = 0.10
const CLEAN = 0.06
const BACKOFF = 60000

const read = (key, fallback) => {
  try { return localStorage.getItem(key) ?? fallback } catch { return fallback }
}
const write = (key, value) => { try { localStorage.setItem(key, value) } catch {} }

export function createPagePerf({ label, select = null, meterToggle = null,
  storageKey = 'web-fps.page', defaultLevel = 'epic', onLevel = null }) {
  let mode = read(storageKey, 'auto')
  let level = LEVELS.indexOf(mode) >= 0 ? LEVELS.indexOf(mode) : LEVELS.indexOf(defaultLevel)
  if (level < 0) level = 0
  let elapsed = 0, frames = 0, late = 0, good = 0, wait = POLL, probed = false
  let refresh = 16.7, seen = []
  let over = 1
  const overMax = 1.5
  const round1 = value => Math.round(value * 10) / 10
  let meterElapsed = 0, meterFrames = 0

  const apply = hidden => {
    const name = LEVELS[level]
    document.documentElement.dataset.fpsQuality = name
    document.documentElement.dataset.fpsOverscale = String(over)
    document.documentElement.style.setProperty('--fps-render-scale', String(over))
    if (select && select.value !== (mode === 'auto' ? 'auto' : name)) {
      select.value = mode === 'auto' ? 'auto' : name
    }
    onLevel?.(name, mode, hidden)
  }
  if (select) {
    try {
      if (![...select.options].some(o => o.value === mode)) mode = 'auto'
      select.value = mode
    } catch {}
    select.addEventListener('change', () => {
      mode = select.value
      write(storageKey, mode)
      const manual = LEVELS.indexOf(mode)
      if (manual >= 0) { level = manual; elapsed = frames = late = good = 0; probed = false }
      apply()
    })
  }
  if (meterToggle) {
    meterToggle.checked = read(storageKey + '.show', '1') === '1'
    meterToggle.addEventListener('change', () => {
      write(storageKey + '.show', meterToggle.checked ? '1' : '0')
      if (label) label.hidden = !meterToggle.checked
    })
    if (label) label.hidden = !meterToggle.checked
  }
  apply()

  return {
    get level() { return LEVELS[level] },
    get overscale() { return over },
    get mode() { return mode },
    // Call once per delivered frame with the rAF timestamp.
    tick(now) {
      const next = typeof now === 'number' ? now : performance.now()
      const delta = Math.min(Math.max(0, next - (this.last || next)), STALL)
      this.last = next
      // Refresh estimate: the smallest stable delta cluster; skip the first zero delta.
      if (delta >= 2) seen.push(delta)
      if (seen.length > 120) seen.shift()
      if (seen.length >= 60) refresh = Math.min(...seen)
      meterElapsed += delta
      meterFrames += 1
      if (meterElapsed >= 250 && label && !label.hidden) {
        label.textContent = `${Math.round(meterFrames * 1000 / meterElapsed)} FPS`
        meterElapsed = meterFrames = 0
      }
      if (mode !== 'auto') return
      elapsed += delta
      frames += 1
      // A delta over 1.35× the refresh interval missed at least one refresh.
      const missed = delta > refresh * 1.35 ? Math.max(1, Math.round(delta / refresh) - 1) : 0
      late += missed
      if (elapsed < POLL || frames < 8) return
      const fps = frames * 1000 / elapsed
      const loss = late / frames
      if (fps < FLOOR || loss > LOSS) {
        good = 0
        if (probed) wait = Math.min(BACKOFF, wait * 2)
        probed = false
        if (over > 1) {
          over = Math.max(1, round1(over - 0.1))
          apply()
        } else {
          // A page at half the display rate needs two levels of relief.
          const step = fps < 0.55 * (1000 / refresh) ? 2 : 1
          const nextLevel = Math.min(3, level + step)
          if (nextLevel !== level) { level = nextLevel; apply() }
        }
      } else if (loss <= CLEAN) {
        good += elapsed
        if (good >= wait) {
          good = 0
          probed = true
          if (level > 0) { level -= 1; wait = POLL; apply() }
          else if (over < overMax) { over = Math.min(overMax, round1(over + 0.1)); wait = POLL; apply() }
        }
      }
      elapsed = frames = late = 0
    },
  }
}

// Minimal stylesheet: add --show when the page has no intention of honouring
// the levels, so reviewers can see the contract instead of a silent no-op.
export const REDUCED_CSS = `
[data-fps-quality="medium"] .fps-blur,
[data-fps-quality="low"] .fps-blur { filter: none !important; backdrop-filter: none !important }
[data-fps-quality="medium"] .fps-shadow,
[data-fps-quality="low"] .fps-shadow { box-shadow: none !important }
[data-fps-quality="low"] .fps-animate { animation: none !important; transition: none !important }
[data-fps-quality="low"] .fps-fixed-bg { position: absolute !important }
@media (prefers-reduced-motion: reduce) { [data-fps-quality] .fps-animate { animation: none !important } }
`
