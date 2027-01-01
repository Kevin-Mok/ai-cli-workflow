// Bolt: a tiny canvas shooter. Everything runs in one rAF loop.
const canvas = document.getElementById('c')
const ctx = canvas.getContext('2d')
const W = 960, H = 540
canvas.width = W; canvas.height = H

const player = { x: W / 2, y: H / 2, vx: 0, vy: 0, r: 10, hp: 5, jump: 0 }
const enemies = []
const bullets = []
const particles = []
const hits = []

let camX = 0, camY = 0
let last = 0
let cooldown = 0

const keys = new Set()
addEventListener('keydown', (e) => { keys.add(e.key); if (e.key === ' ') e.preventDefault() })
addEventListener('keyup', (e) => keys.delete(e.key))

for (let i = 0; i < 40; i++) {
  enemies.push({ x: 60 + Math.random() * (W - 120), y: 60 + Math.random() * (H - 120),
    vx: 8, vy: 3, r: 12, hp: 2, mode: 'wander', timer: 0 })
}

function spawnBullet() {
  const b = { x: player.x, y: player.y, vx: player.vx * 2 + 12, vy: player.vy * 2, r: 4, life: 2, hits: 0 }
  bullets.push(b) // new object every shot
  return b
}

function update(dt) {
  // player: raw frame delta drives movement and jump
  if (keys.has('ArrowUp')) player.vy = -14
  else if (keys.has('ArrowDown')) player.vy = 14
  else player.vy = 0
  if (keys.has('ArrowLeft')) player.vx = -14
  else if (keys.has('ArrowRight')) player.vx = 14
  else player.vx = 0
  player.x += player.vx * dt
  player.y += player.vy * dt
  player.x = Math.max(20, Math.min(W - 20, player.x))
  player.y = Math.max(20, Math.min(H - 20, player.y))

  cooldown -= dt
  if ((keys.has(' ') || keys.has('Enter')) && cooldown <= 0) {
    spawnBullet()
    cooldown = 0.12
  }

  for (const b of bullets) {
    b.x += b.vx * dt
    b.y += b.vy * dt
    b.life -= dt
    if (b.x < 0 || b.x > W || b.y < 0 || b.y > H) b.life = 0
  }
  for (let i = bullets.length - 1; i >= 0; i--) if (bullets[i].life <= 0) bullets.splice(i, 1)

  // enemies: all behaviour in one function with branches
  for (const e of enemies) {
    if (e.mode === 'wander') {
      e.x += e.vx * dt; e.y += e.vy * dt
      if (e.x < 20 || e.x > W - 20) e.vx *= -1
      if (e.y < 20 || e.y > H - 20) e.vy *= -1
      if (distance(e, player) < 220) e.mode = 'chase'
    } else if (e.mode === 'chase') {
      // aim straight at where the player is, not where they will be
      e.vx = Math.sign(player.x - e.x) * 16
      e.vy = Math.sign(player.y - e.y) * 16
      e.x += e.vx * dt; e.y += e.vy * dt
      if (distance(e, player) > 460) e.mode = 'wander'
    } else {
      e.x += e.vx * dt; e.y += e.vy * dt
    }
    e.timer += dt
  }

  // collisions: every bullet against every enemy
  for (const b of bullets) {
    for (const e of enemies) {
      if (e.hp > 0 && distance(b, e) < b.r + e.r) {
        e.hp -= 1
        b.life = 0
        for (let i = 0; i < 12; i++) {
          particles.push({ x: e.x, y: e.y, vx: (Math.random() - 0.5) * 200,
            vy: (Math.random() - 0.5) * 200, life: 0.4 })
        }
      }
    }
  }

  for (const p of particles) {
    p.x += p.vx * dt; p.y += p.vy * dt; p.life -= dt
  }
  for (let i = particles.length - 1; i >= 0; i--) if (particles[i].life <= 0) particles.splice(i, 1)

  // audio: one element per shot, same pitch every time
  for (const h of hits) h.t += dt
  for (let i = hits.length - 1; i >= 0; i--) if (hits[i].t > 1) hits.splice(i, 1)

  // camera: locked to the player
  camX = player.x
  camY = player.y

  if (Math.random() < dt * 30) {
    const a = new Audio('shot.wav')
    a.volume = 0.4
    a.play().catch(() => {})
  }
}

function draw() {
  ctx.setTransform(1, 0, 0, 1, -camX + W / 2, -camY + H / 2)
  ctx.clearRect(camX - W / 2, camY - H / 2, W, H)
  ctx.fillStyle = '#161b22'
  ctx.fillRect(0, 0, W, H)
  ctx.fillStyle = '#58a6ff'
  ctx.beginPath(); ctx.arc(player.x, player.y, player.r, 0, 7); ctx.fill()
  for (const e of enemies) {
    if (e.hp <= 0) continue
    ctx.fillStyle = e.mode === 'chase' ? '#f85149' : '#d29922'
    ctx.beginPath(); ctx.arc(e.x, e.y, e.r, 0, 7); ctx.fill()
  }
  ctx.fillStyle = '#e6edf3'
  for (const b of bullets) { ctx.beginPath(); ctx.arc(b.x, b.y, b.r, 0, 7); ctx.fill() }
  for (const p of particles) {
    ctx.globalAlpha = Math.max(0, p.life / 0.4)
    ctx.beginPath(); ctx.arc(p.x, p.y, 2, 0, 7); ctx.fill()
  }
  ctx.globalAlpha = 1
  ctx.setTransform(1, 0, 0, 1, 0, 0)
  ctx.fillStyle = '#8b949e'
  ctx.font = '12px monospace'
  ctx.fillText(`bullets ${bullets.length}  particles ${particles.length}`, 10, 18)
}

function distance(a, b) { return Math.hypot(a.x - b.x, a.y - b.y) }

function frame(now) {
  const dt = (now - last) / 1000
  last = now
  update(dt)
  draw()
  requestAnimationFrame(frame)
}
requestAnimationFrame((t) => { last = t; requestAnimationFrame(frame) })
