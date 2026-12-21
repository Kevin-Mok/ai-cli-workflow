# Explode Red/Black C4D Shape into Hydrogen-Bomb-like Particles: Web AI Image-Edit Handoff

Paste this whole document and attach `01-c4d-red-black-explode.webp` (from the temporary attachment directory) into a web AI image editor to turn Image 1's tangled red/black 3D sculpture into a hydrogen-bomb-style explosion of many particles while keeping the original palette and render finish.

## Question

1. How should Image 1 be edited so the central red/black 3D form explodes outward into far more particles, debris and shock-front energy like a hydrogen bomb, while preserving the dark red/black palette, near-black background, glossy liquid-metal ribbons, honeycomb orb, glowing molten core, droplets, lighting and cinematic 3D render finish?

## Constraints

- Treat Image 1 as the only source image and the visual ground truth. Do not swap in a different subject, palette, camera angle or render style.
- Preserve the existing dark red/black palette, near-black background, red-orange glow, glossy metal/glass filigree, honeycomb-cell sphere, molten core, and cinematic 3D finish.
- The requested change is an explosion: break the main ribbons, honeycomb shells and orb apart into a large cloud of fragments, glowing sparks, droplets, shards, embers and fine particles radiating from the core, with a bright fireball center, expanding shock sphere/ring, and outwards motion. It should read as a controlled cinematic VFX blast, not gore or a literal war photo.
- Increase particle count and radial energy dramatically, but keep the composition readable: bright core near center-right, particles and streaks spreading outward, some negative space still visible on the left so the 16:9 wallpaper does not become noisy mush.
- Preserve recognizable remnants of the original honeycomb orb and glossy ribbons mid-disintegration so the edit still looks like Image 1 exploding.
- Output should remain a 16:9 desktop wallpaper at or above the source resolution, with no text, logos, watermarks, borders or UI chrome.
- Use the web AI's own editing tools (inpainting, regional edit, prompt-to-image options) as available. Verify current model/tool capabilities and terms on the web and cite URLs with the date read; mark gaps unverified instead of filling them from memory.

## Files to attach for context

Attach the single ordered copy from the temporary attachment directory [`/tmp/web-handoff-c4d-explode-particles-l8aXtA`](file:///tmp/web-handoff-c4d-explode-particles-l8aXtA); do not attach extra files or secrets.

| # | Attachment filename | Source local file | What it shows / why attach it |
| --- | --- | --- | --- |
| 1 | `01-c4d-red-black-explode.webp` | `/home/kevin/c4d-red-black-explode.webp` | Image 1, the 1344x756 dark red/black 3D render to edit into a particle-heavy hydrogen-bomb-style explosion. |

## Current setup

Snapshot timestamp: 2026-12-20 19:05:03 EST (-0500). Facts below were measured locally at or just before that time.

### Source image

| Item | Measured value |
| --- | --- |
| Path | `/home/kevin/c4d-red-black-explode.webp` |
| Format / mode | WebP RGB, 8-bit per channel |
| Dimensions | 1344x756 (16:9) |
| Size | 164,772 bytes |
| Modified | 2026-12-20 18:55:09 EST (-0500) |
| Mean RGB | (35.0, 9.6, 9.5) |
| Luminance p10 / p25 / p50 / p75 / p90 / p99 | .006 / .015 / .034 / .063 / .142 / .416 |

Luminance percentiles were computed on a 160x90 downsample using `0.2126*R + 0.7152*G + 0.0722*B` normalized to 0–1.

### Visual composition observed

| Region | Observed content / opportunity |
| --- | --- |
| Left third | Near-black negative space with sparse droplets and faint particles; can hold expanding debris while staying calmer than the core. |
| Center-right | Glossy metal/glass ribbons loop around a honeycomb-cell sphere with a bright red-orange molten core; this is the blast origin and should fracture outward. |
| Upper right | Overlapping curved ribbons, tendrils and thin glowing lines; good source material for flying shards and sparks. |
| Core | Honeycomb orb and red-orange glow; keep a bright fireball/shock center here with a shrinking crushing remnant of the sphere. |
| Lower center | Smaller loops and droplets; can scatter into trailing debris and embers. |
| Edges | Current sparse droplets and faint specks; replace with a wider density gradient of particles, streaks and embers radiating outward. |

### Why this handoff exists

- The user asked for Image 1 to be altered so the form explodes into many more particles like a hydrogen bomb. This document packages that edit as a paste-ready prompt for an external web AI image editor.

## What to calculate

- Identify the blast origin, the shock-front radius, and the particle density gradient that reads as a hydrogen-bomb-style explosion without turning the frame into uniform noise.
- Propose which parts of Image 1 to fracture outward (ribbons, honeycomb shells, orb rim, droplets) and which to keep as recognizable mid-disintegration remnants.
- Decide how much to preserve of the original dark-left negative space and how to keep the composition 16:9 wallpaper-readable.
- Give a concrete paste-ready edit prompt and negative prompt tailored to a region-aware image editor, plus suggested strength/denoise or equivalent settings where the tool supports them.
- Describe what a successful explosion result should preserve from Image 1 and how to check for seams, duplicated shapes, muddy particle noise, or palette drift.

## Ask

1. Analyze Image 1's composition and name the specific regions and elements to convert into the explosion, using the file and measured observations above. Mark anything you cannot determine from the image as unverified.
2. Recommend the single clearest explosion direction that maximizes "hydrogen-bomb particle burst" impact while preserving the original palette, core glow, honeycomb/ribbon identity and 16:9 composition.
3. Give a paste-ready regional edit prompt (with negative prompt if useful) for a web AI image editor, including exact region priorities, particle-density guidance and what to keep untouched. If the tool supports masks or strength controls, give concrete suggested values.
4. Provide a short verification checklist for the edited output: strong radial blast read, much higher particle count, recognizable mid-disintegration honeycomb orb/ribbons, preserved palette/lighting, readable 16:9 framing and no text/watermarks.
5. If the current web tool cannot reliably do this whole-frame transformation, say so and propose the best fallback workflow (for example region-by-region inpainting passes or a reference-guided regenerate) instead of guessing.

## Falsifier

If the attached image is not actually 1344x756 with the measured dark red/black stats (for example, if it is a different crop or version), the region guidance and explosion plan may not match the file the web AI sees.

## Reuse boundaries

- This snapshot is tied to 2026-12-20 19:05:03 EST and the measured `/home/kevin/c4d-red-black-explode.webp` file above.
- If a web AI result is produced and then refined, append a new timestamped snapshot or create a new doc for that later iteration instead of silently overwriting this evidence.
- Keep secrets, account IDs, tokens and unrelated personal context out of any future appended snapshot.
