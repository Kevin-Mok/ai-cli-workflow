let canvas = document.getElementById('game')
let ctx = canvas.getContext('2d', { alpha: false })
let button = document.getElementById('fire')
let scoreEl = document.getElementById('score')
let particles = []
let shots = 0

function size() {
  const dpr = devicePixelRatio || 1
  canvas.width = Math.round(innerWidth * dpr)
  canvas.height = Math.round(innerHeight * dpr)
  canvas.style.width = innerWidth + 'px'
  canvas.style.height = innerHeight + 'px'
}
addEventListener('resize', size)
size()

function spawn(count) {
  for (let i = 0; i < count; i++) {
    particles.push({
      x: canvas.width / 2, y: canvas.height * 0.7,
      vx: (Math.random() - 0.5) * 18, vy: -Math.random() * 14,
      life: 60 + Math.random() * 80, age: 0,
      hue: 20 + Math.random() * 40,
    })
  }
}

function step(ticks) {
  for (const p of particles) {
    p.x += p.vx; p.y += p.vy; p.vy += 0.4; p.age += ticks / 60
    p.life -= ticks
  }
  particles = particles.filter(p => p.life > 0)
}

function draw() {
  ctx.fillStyle = '#0d1117'
  ctx.fillRect(0, 0, canvas.width, canvas.height)
  // Fake glow: this is the expensive line.
  ctx.save()
  ctx.filter = 'blur(6px)'
  ctx.globalCompositeOperation = 'lighter'
  for (const p of particles) {
    ctx.fillStyle = `hsl(${p.hue} 90% 60%)`
    ctx.beginPath()
    ctx.arc(p.x, p.y, 3, 0, Math.PI * 2)
    ctx.fill()
  }
  ctx.restore()
  ctx.fillStyle = '#e6edf3'
  ctx.font = '600 20px system-ui, sans-serif'
  ctx.fillText('Shots: ' + shots, 24, 40)
}

let last = 0, rest = 0
function frame(now) {
  const elapsed = Math.min(Math.max(0, now - (last || now)), 100)
  last = now
  rest += elapsed
  const ticks = Math.floor(rest / (1000 / 60))
  rest %= 1000 / 60
  step(ticks)
  draw()
  requestAnimationFrame(frame)
}

button.addEventListener('click', () => { shots++; spawn(900); scoreEl.textContent = shots })
addEventListener('keydown', e => { if (e.code === 'Space') { shots++; spawn(900); scoreEl.textContent = shots } })
requestAnimationFrame(frame)
