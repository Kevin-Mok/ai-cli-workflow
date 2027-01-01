---
name: browser-game-feel
description: >-
  Use when a browser game feels stiff, floaty or like a demo: object pooling, fixed-timestep gameplay, screen shake, camera lerp with deadzone, spatial-hashed collisions, state-machine enemies, predictive aiming, pitch-varied sound. Also for frame-rate-dependent movement, weightless hits, jittery camera, collision scaling, or stutter under load. Not frame-rate or quality presets: see web-fps.
---

# Browser Game Feel

A demo and a game differ by systems, not by effects. Eight systems cover most of
the distance: pooling, fixed-step gameplay, impact shake, camera follow, spatial
hashing, state machines, predictive aiming, sound variation.

Fix the cause, not the symptom. If hits feel weak, add shake with a decay
curve; do not add more particles.

## Route the complaint to a system

| What the user says | System | Section |
| --- | --- | --- |
| "it stutters when lots of stuff spawns" | object pooling | 1 |
| "jump height depends on monitor / fps" | fixed timestep | 2 |
| "hits have no weight" | screen shake | 3 |
| "camera is glued / jittery / swims" | camera follow | 4 |
| "collision checks kill fps with many entities" | spatial hash | 5 |
| "animation and attack logic overlap / buggy" | state machine | 6 |
| "bullets miss moving enemies" | predictive aim | 7 |
| "effects sound robotic / same every time" | sound pitch | 8 |

Order of work: 2 (timestep) first, then 1 and 5 (scale), then 6 (behaviour),
then 4, 3, 7, 8 (feel). Skipping timestep makes every other tuning number lie,
because it changes with frame rate.

## 1. Object pooling

Creating and destroying objects every shot causes allocation spikes and GC
pauses that read as hitches.

```js
const pool = [] // preallocated at load
function acquire() {
  const o = pool.pop() ?? makeProjectile()
  o.alive = true
  return o
}
function release(o) {
  o.alive = false
  resetProjectile(o) // position, velocity, lifetime, animation, owner, damage
  pool.push(o)
}
```

- Preallocate warm at start (`for (let i = 0; i < 256; i++) pool.push(make())`),
  then grow on demand. Growing mid-fight is better than a hard cap.
- Reset every field on release. A recycled bullet that keeps its old velocity or
  position spawns from the wrong place with the wrong speed; that broken reset is
  the usual bug, not the pool.
- Pool what repeats: bullets, particles, debris, damage numbers, hit sounds.
  Do not pool the player, the level or anything whose lifetime is the level.
- Use one `alive` flag and iterate a fixed array with a live count, so the hot
  loop never allocates a filtered copy.

## 2. Fixed timestep

Tie physics and gameplay to constant steps, and let rendering interpolate.

```js
const STEP = 1 / 60
let acc = 0, last = 0
function frame(now) {
  const dt = Math.min((now - last) / 1000, 0.1); last = now
  acc += dt
  while (acc >= STEP) { step(STEP); acc -= STEP }
  render(acc / STEP) // previous state -> current state alpha
}
requestAnimationFrame(frame)
```

- Clamp `dt` (100 ms is a common ceiling). A tab-switch stall must not run
  thousands of steps and teleport the player through walls.
- Never pass raw frame delta into physics. At 30 fps a jump gets a doubling of
  impulse and reaches a different height than at 144 fps. That is the "feels
  different on my monitor" bug.
- Keep accumulator steps bounded even with the clamp: cap steps per frame to
  about 5, and drop leftover time instead of spiralling.
- For input, sample once per frame and let the step consume a snapshot; reading
  live key state mid-loop makes replays and tests non-deterministic.
- Rendering needs interpolation only when motion visibly staircases at 30 fps.
  Store previous and current transform; do not interpolate discrete state.

`web-fps` owns the frame clock, the quality ladder and GPU cost. Read it when the
fixed loop is correct but the page still misses 60.

## 3. Screen shake

A short offset with decaying amplitude sells impact without touching gameplay.

```js
let shake = 0
function hit(force) { shake = Math.max(shake, Math.min(force * k, MAX)) }
function cameraOffset(dt) {
  shake *= Math.pow(DECAY, dt * 60) // ~0.85 per frame; 0.9+ feels endless
  if (shake < 0.5) { shake = 0; return [0, 0] }
  const a = Math.random() * Math.PI * 2
  return [Math.cos(a) * shake, Math.sin(a) * shake]
}
```

- Scale intensity by the hit's force: a light tap shakes less and stops sooner
  than a heavy punch. Constant shake for every event is the mistake.
- Decay exponentially (frame-rate independent via the `pow` form), and snap to
  zero under the threshold so it never drifts.
- Keep total travel small, roughly 2-8 px for UI-scale shake, and stop inside
  100-300 ms. Long or large shake causes motion sickness.
- Offset the camera only. Never move the player, colliders or the world grid.
- Add a settings switch and honour `prefers-reduced-motion`; comfort beats
  punch when they conflict.

## 4. Camera follow

Lerp toward a target ahead of the player, plus a deadzone.

```js
const targetX = player.x + player.vx * LEAD // 0.1-0.3 s of look-ahead
camX += (targetX + deadzone(targetX - camX) - camX) * (1 - Math.pow(0.001, dt)) // frame-rate safe lerp
```

- Express smoothing as "fraction remaining per second", not a raw per-frame
  `0.1`. A fixed `0.1` gets tighter as fps rises, which is why the camera feels
  different on a 144 Hz screen.
- Look ahead in the movement direction so the player sees where they are going.
  Cap the lead so a dash does not whip the screen.
- Add a deadzone (roughly 10% of the viewport): small movements should not move
  the camera at all, or it feels seasick.
- Clamp the camera to the level bounds before smoothing, not after, or the view
  shows out-of-bounds edges when the player pushes into a wall.
- For a shooter, follow a damped aim direction instead of velocity.

## 5. Spatial hash

Test collisions only against neighbours, not every pair.

```js
const CELL = 64
function key(x, y) { return `${Math.floor(x / CELL)},${Math.floor(y / CELL)}` }
function rebuild(list) {
  for (const c of cells.values()) c.length = 0
  for (const o of list) cellAt(o.x, o.y).push(o) // insert into every cell it overlaps
}
```

- Build the grid once per tick, then query one cell plus its neighbours for
  each pair. Thousands of bullets against a handful of enemies becomes local.
- Size the cell to about twice the average collider; too small multiplies
  insertions, too large degenerates into brute force.
- Rebuild after movement every tick. Forgetting to update the structure when an
  object moves is the classic bug: collisions miss, or hit things that left.
- Keep a pair pass for wide objects that span cells, and deduplicate pairs with
  an index comparison (`if (a.id > b.id) return`) so one overlap is not reported
  twice.
- Route buckets as plain arrays reused across ticks; the hash is pure geometry,
  not a storage layer.

## 6. State machine

Make behaviour explicit: named states, allowed transitions, logic per state.

```js
const machine = {
  idle: { to: ['run', 'jump'], update: idleUpdate },
  run:  { to: ['idle', 'jump', 'attack'], update: runUpdate },
  jump: { to: ['idle', 'fall'], update: jumpUpdate },
}
function setState(next) {
  if (!machine[state].to.includes(next)) return
  exit(state); state = next; enter(next)
}
```

- Define states as data, with a transition allowlist. An attack that must not be
  cancelled by jump is a policy, not an `if`.
- Keep entry and exit hooks. Timers, animation, invulnerability and audio belong
  there; scattering resets across `update` causes stale-state bugs.
- One `update` per state. A single giant `update` with nested branches is the
  spaghetti the diagram replaces.
- Log the last transitions in a debug ring buffer; behaviour bugs become a short
  ordered trace instead of guesswork.

## 7. Predictive aiming

Aim at the future position, not the current one.

```js
function lead(target, from, speed) {
  const t = distance(target, from) / speed     // first-order estimate
  const px = target.x + target.vx * t
  const py = target.y + target.vy * t
  const t2 = distance(target, { x: px, y: py }) / speed // one refinement
  return { x: target.x + target.vx * t2, y: target.y + target.vy * t2 }
}
```

- Solve time-to-impact from the distance and projectile speed, then re-solve once
  with the predicted distance. Two iterations are enough for slow projectiles.
- Clamp when there is no solution, or when the target outruns the projectile;
  aiming at a point the bullet cannot reach looks broken.
- Account for acceleration when the target curves, or the lead lags on turns.
  Skipping it is the common mistake.
- Give the turret a turn-rate limit and a max lead time so it does not snap
  backwards at spawn.

## 8. Sound pitch variation

One base sample, small random variation per play.

```js
function play(buf, { pitch = 1 } = {}) {
  const src = ctx.createBufferSource()
  src.buffer = buf
  src.playbackRate.value = pitch * (0.9 + Math.random() * 0.2) // 0.9-1.1
  src.connect(gainOf(buf)); src.start()
}
```

- Keep pitch inside 0.9-1.1 and vary gain by a few percent. Wider ranges make the
  sound unrecognisable, which is worse than robotic.
- Reuse one buffer per sound class. Do not ship ten footstep recordings; the
  variation is the win, not the art.
- Create a source node per play and let it be collected; never restart one.
- Duck or rate-limit dense repeats. Pitch variation does not fix a mix that
  fires a hundred sounds in one frame.

## Verify before claiming it feels better

- Play at 30 and 144 fps (Chrome DevTools rendering throttle) and confirm the
  same jump height, the same camera tightness, and the same shake duration.
- Spawn the heavy case (hundreds of bullets, many enemies) and confirm no frame
  spike with the profiler and the `web-fps` meter.
- Check the common mistakes above against the diff: reset on release, clamped
  delta, shake scale by force, smoothing per second, hash rebuilt per tick,
  transition allowlist, refined lead, pitch inside range.
- Ask for comfort: reduce shake and disable it under `prefers-reduced-motion`.

The eight source cards, their provenance and what each one claims are in
`references/field-notes.md`. Read it when the user asks why a number is what it
is, or when a technique here is disputed.
