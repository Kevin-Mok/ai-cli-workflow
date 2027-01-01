# Game design field notes: source and claims

Eight technique cards, captured 2027-01-01 from the Discord unfurl of
<https://x.com/wojakcodes/status/2139006227896291672> by
[@wojakcodes](https://x.com/wojakcodes), posted 2027-01-01 14:30 UTC. The post
text: "I'm begging you to learn these engineering & game dev techniques that turn
your slop browser demos into awesome playable games".

Discord message `1588613495078002702` in channel `1555750085101494272`
(`「🤣」twitter-b`), replying to `1588613490380111893` which carried the X link.

The cards are images, not text, so the tables below are the substance extracted
from each card plus what this skill adds. Image numbers match
`assets/field-notes/NN.jpg` and the original URLs in `images.txt` beside them.

## Claims per card

| Card | Technique | Claim on the card | Numbers on the card | What this skill adds |
| --- | --- | --- | --- | --- |
| 01 | Object pooling | Reuse objects instead of creating and destroying them constantly to avoid frame spikes. | none | Release-time field reset, warm preallocation, live-count iteration |
| 02 | Fixed timestep | Run physics at a constant rate so movement stays consistent when frame rate drops. | 16 ms step, accumulator | Frame-rate-safe convergence, step cap, input snapshot |
| 03 | Screen shake | A short decaying camera offset on impact makes hits feel powerful without changing gameplay. | 100-300 ms, exponential decay | Per-second decay form, `prefers-reduced-motion`, force scaling |
| 04 | Smooth camera follow | Lerp the camera toward the player so movement feels fluid instead of locked or jittery. | factor 0.1, deadzone | Per-second smoothing, look-ahead cap, bounds clamp order |
| 05 | Spatial partitioning | Only check collisions against nearby objects instead of every object in the world. | grid or spatial hash | Cell sizing, per-tick rebuild, pair dedupe |
| 06 | State machine | Organise character behaviour into clear states so transitions stay predictable and bugs are easier to find. | Idle/Run/Jump/Attack | Transition allowlist as data, enter/exit hooks, transition ring buffer |
| 07 | Predictive aiming | Aim where the target will be, not where it is now, so projectiles actually hit. | first-order lead | One refinement iteration, no-solution clamp, acceleration note |
| 08 | Sound variation | Play the same sound at slightly different pitches so repeated actions never feel identical or robotic. | 0.9-1.1 pitch | Gain variation, one buffer per class, density rate-limit |

## Failures the cards warn about

- 01: not resetting velocity or position, so pooled objects spawn with leftover
  data.
- 02: using raw delta time for physics, so the game feels different at different
  frame rates; the card draws a 30 fps jump that is taller than the 144 fps one.
- 03: constant or too-long shake, which reads as motion sickness.
- 04: too high a lerp factor, which makes the camera feel sticky or laggy.
- 05: not updating the spatial structure when objects move.
- 06: all logic in one giant update function with `if`-else spaghetti; the card
  shows attack-input locked during jump.
- 07: ignoring acceleration or variable target speed.
- 08: randomising too extremely, so the sound becomes unrecognisable.

## Scope

These are gameplay feel systems for any browser game loop (canvas 2D, WebGL,
WASM). Frame-rate measurement, quality presets and GPU attribution are not here;
`web-fps` owns them and this skill links to it instead of restating the ladder.
