// Dependency-free FPS meter and Auto quality controller for web pages and
// games. Import it from a checkout of the `web-fps` skill and wire four calls:
//
//   import { createFrameMeter, createQuality, bufferSize, PRESETS } from './web-fps.mjs'
//   const meter = createFrameMeter({ canvas, label, storageKey: 'app.fps' })
//   const quality = createQuality({ onLevel: level => applyPreset(PRESETS[level]) })
//   // each frame: const ms = clock.delta(now); meter.sample(ms, ms); quality.step(ms, selected)
//
// `applyPreset` is yours: set shadow distances, effect flags, anisotropy and
// canvas size from the preset object. Keep simulation independent of level.

export const PRESETS = [
  { level: 0, name: 'Epic', budget: 8294400, scale: 1, minDpr: 1.25, taps: 8, shadows: 'long', post: true, filter: 'linear' },
  { level: 1, name: 'High', budget: 4147200, scale: 1, minDpr: 1, taps: 4, shadows: 'long', post: false, filter: 'linear' },
  { level: 2, name: 'Medium', budget: 2350000, scale: 0.86, minDpr: 1, taps: 2, shadows: 'short', post: false, filter: 'nearest' },
  { level: 3, name: 'Low', budget: 1800000, scale: 0.62, minDpr: 1, taps: 1, shadows: 'off', post: false, filter: 'nearest' },
]

// Render buffer size for a level. Keeps the field of view; scales pixels.
export function bufferSize(width, height, dpr, level, overscale = 1) {
  const preset = PRESETS[level] || PRESETS[0]
  const ratio = Math.min(Math.max(dpr, preset.minDpr), 2,
    Math.sqrt(preset.budget / (width * height)) * preset.scale) * overscale
  return [Math.max(1, Math.round(width * ratio)), Math.max(1, Math.round(height * ratio))]
}

const read = (key, fallback) => {
  try {
    const value = localStorage.getItem(key)
    return value === null ? fallback : value
  } catch { return fallback }
}

const write = (key, value) => {
  try { localStorage.setItem(key, String(value)) } catch {}
}

// Quarter-second FPS readout with the internal buffer size. Returns an
// object whose `rb.checked` reflects the persisted toggle.
export function createFrameMeter({ canvas, label, storageKey = 'fps.show', rb = null, onToggle = null }) {
  let elapsed = 0, frames = 0
  if (rb) {
    rb.checked = read(storageKey, '1') === '1'
    rb.addEventListener('change', () => {
      write(storageKey, rb.checked ? '1' : '0')
      onToggle?.(rb.checked)
    })
  }
  return {
    get shown() { return rb ? rb.checked : true },
    sample(ms) {
      if (rb && !rb.checked) { if (label.textContent) label.textContent = ''; return }
      if (!(ms > 0)) return
      elapsed += Math.min(ms, 100)
      frames += 1
      if (elapsed < 250) return
      label.textContent = `${Math.round(frames * 1000 / elapsed)} FPS  ${canvas.width} × ${canvas.height}`
      elapsed = frames = 0
    },
  }
}

const POLL = 1000
const STALL = 100
const FLOOR = 55
const LOSS = 0.10
const CLEAN = 0.06
const BACKOFF = 60000

// Auto quality: keep the highest level that holds ~60 fps. Manual mode wins.
export function createQuality({ onLevel = () => {}, start = 0, max = PRESETS.length - 1,
  storageKey = 'app.quality', persist = false, overscaleMax = 1.5 } = {}) {
  let level = Math.min(max, Math.max(0, start))
  let elapsed = 0, frames = 0, late = 0, good = 0, wait = POLL, probed = false
  let refresh = 16.7, seen = []
  // Overscale uses spare frame budget to supersample past the preset's scale.
  // Probe upward only after a clean stretch; back off on the first miss.
  let over = 1
  const overMax = Math.max(1, overscaleMax)
  const round1 = value => Math.round(value * 10) / 10
  const emit = () => onLevel(PRESETS[level], level, over)
  return {
    get level() { return level },
    get overscale() { return over },
    // ms: this frame's delta (already clamped is fine). mode: 'auto' or preset name.
    step(ms, mode = 'auto') {
      if (mode !== 'auto') {
        const manual = PRESETS.findIndex(p => p.name.toLowerCase() === String(mode).toLowerCase())
        if (manual >= 0 && manual !== level) {
          level = manual; over = 1; elapsed = frames = late = good = 0; probed = false
          if (persist) write(storageKey, 'manual:' + manual)
          emit()
        }
        return level
      }
      if (!(ms > 0)) return level
      elapsed += Math.min(ms, STALL)
      frames += 1
      // Refresh estimate from the smallest stable delta; skip the zero first delta.
      if (ms >= 2) seen.push(ms)
      if (seen.length > 120) seen.shift()
      if (seen.length >= 60) refresh = Math.min(...seen)
      const missed = ms > refresh * 1.35 ? Math.max(1, Math.round(ms / refresh) - 1) : 0
      late += missed
      if (elapsed < POLL || frames < 8) return level
      const fps = frames * 1000 / elapsed
      const loss = late / frames
      if (fps < FLOOR || loss > LOSS) {
        good = 0
        if (probed) wait = Math.min(BACKOFF, wait * 2)
        probed = false
        if (over > 1) {
          over = Math.max(1, round1(over - 0.1))
          emit()
        } else {
          const step = fps < 0.55 * (1000 / refresh) ? 2 : 1
          const next = Math.min(max, level + step)
          if (next !== level) { level = next; emit() }
        }
      } else if (loss <= CLEAN) {
        good += elapsed
        if (good >= wait) {
          good = 0
          probed = true
          if (level > 0) { level -= 1; wait = POLL; emit() }
          else if (over < overMax) { over = Math.min(overMax, round1(over + 0.1)); wait = POLL; emit() }
        }
      }
      elapsed = frames = late = 0
      return level
    },
  }
}

// Optional cached convenience: saved manual choice wins, otherwise Auto.
export function restoredMode(storageKey = 'app.quality') {
  const saved = read(storageKey, 'auto')
  if (saved.startsWith('manual:')) {
    const level = Number(saved.slice(7))
    return Number.isInteger(level) && PRESETS[level] ? PRESETS[level].name : 'auto'
  }
  return 'auto'
}
