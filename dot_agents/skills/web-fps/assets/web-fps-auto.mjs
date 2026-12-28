// Self-initialising loader for Tier B pages: one module tag does the whole job.
// Copy next to `web-fps-page.mjs` and include:
//   <script type="module" src="./web-fps-auto.mjs"></script>
// Optional elements it binds when present: #web-fps-meter, #web-fps-settings.

import { createPagePerf, REDUCED_CSS } from './web-fps-page.mjs'

const meter = document.getElementById('web-fps-meter')
const select = document.getElementById('web-fps-settings')
const store = document.documentElement.dataset.fpsStore || 'web-fps'

if (!document.getElementById('web-fps-style')) {
  const style = document.createElement('style')
  style.id = 'web-fps-style'
  style.textContent = REDUCED_CSS
  document.head.appendChild(style)
}

const perf = createPagePerf({ label: meter, select, storageKey: store })
const start = performance.now()
let id = 0
const loop = now => { perf.tick(now); id = requestAnimationFrame(loop) }
id = requestAnimationFrame(loop)
addEventListener('pagehide', () => cancelAnimationFrame(id), { once: true })
export { perf, start }
