---
name: game-visual-fidelity
description: >-
  Use when a game scene, prop, character or generated asset looks flat, plastic or washed out. Covers PBR response, normal maps, weathering, decals, HDRI, contact shadows, AO, rim light, subsurface, micro-bevels, panel seams, silhouette, clutter, ACES, fog, bloom, DOF, plus prompts for textures, models and renders. Not gameplay feel (browser-game-feel) or frame budget (web-fps).
---

# Game Visual Fidelity

Flatness is missing *response*, not missing detail. A perfectly modelled crate
still reads as a toy when its roughness is one constant, nothing touches the
floor, no light wraps its edges, and the frame has no depth. Twenty-one levers
fix that; four groups: materials, lighting, geometry, camera and post.

The order matters. Material and grounding fixes are cheap and visible; post
effects are the expensive way to hide them, and they cannot. Never reach for
bloom to fix a dead highlight.

## Route the complaint

| What the user says | Lever | Group |
| --- | --- | --- |
| "looks like plastic / like a toy" | roughness variation, normal map | Materials |
| "everything looks the same, seams repeat" | imperfections, decals, clutter | Materials, Geometry |
| "objects float / pasted on" | contact shadows, AO | Lighting |
| "lighting is dead / no shape" | HDRI, bounce, rim | Lighting |
| "flat, no depth, everything in focus" | fog, DOF, silhouette | Camera, Geometry |
| "washed out or clipped highlights" | ACES exposure | Camera |
| "mesh reads low-poly at the edges" | micro-bevels, panel seams | Geometry |
| "skin/wax/foliage looks grey rubber" | subsurface scattering | Lighting |
| "reads fine in engine, weak in the thumbnail" | silhouette detail, rim, contrast | Geometry, Lighting |

## Fix order

1. **Material response** — roughness must vary and normals must exist. This is
   the largest visual win per minute.
2. **Grounding** — contact shadow and AO under everything. Floating props are
   read as bugs.
3. **Light shape** — HDRI for ambient and reflections, one bounce fill, rim.
4. **Silhouette** — bevels, seams, protrusions readable at thumbnail size.
5. **Camera and post** — tone map, fog, bloom, DOF, last and light.

## Materials

**PBR response.** Albedo is measured reflectance, not colour choice. Dielectrics
sit around 0.04 (charcoal) to 0.9 (snow); pure 0 or 1 is a bug. Metals use base
colour as their specular tint (roughly 0.6-1.0) and take their look from
roughness. Keep metallic at 0 or 1; fractional metal is only for dirt, paint
edges and transitions. Roughness must never be exactly 0 — a perfect mirror
reads as a rendering error; about 0.05 is the floor.

The map names are stable across engines: `map`/`baseColor`, `metalness`,
`roughness`, `normalMap`, `aoMap` in three.js `MeshStandardMaterial`; Unity URP
Lit, Godot `StandardMaterial3D` and Blender Principled use the same concepts.
Wire the maps, then judge the result under moving light.

**Normal maps.** Encode direction, not height: tangent-space normals tilted
from the face normal, strength around 0.5-1.0. They cannot change a silhouette;
if the edge still reads flat, that is geometry, not a stronger normal map. Match
the renderer's green-channel convention — a flipped Y reads as bumps that
invert when the light moves, the classic "normal map looks wrong" report.

**Surface imperfections.** The plastic tell is one roughness value everywhere.
Vary roughness at three scales: macro wear zones, meso smudges and streaks,
micro grain. A smudge or dust mask at 5-15% opacity breaks tiling better than
more texture resolution. Same for albedo: dirt is never uniform.

**Weathering.** Add a cause, then a direction. Water streaks run down, dirt
collects in cavities (mask by inverted AO or curvature), sun bleaches tops,
edges abrade. Two or three layers beat one full-coverage grunge layer.

**Edge wear.** Mask by curvature or inverted AO, not by an outline. Keep it
faint and thin (roughly 1-3 px at 1080p), colour it like the material beneath
(bare metal, lighter wood), and let only exposed edges wear. A white rim around
every edge reads as a sticker.

**Decals.** Give decals their own normal and roughness, or they look painted
flat. Project with polygon offset or a decal pass to avoid z-fighting; fade
alpha at the border; keep total coverage around 10-30% so it reads as use, not
camouflage.

## Lighting

**HDRI lighting.** One HDRI supplies diffuse ambient, sky colour and
reflections with no lights to place. Rotate it to put the bright patch where the
key would be, and avoid stacking a same-direction key light on top, which
doubles the highlight. Low-resolution IBL plus baked AO keeps the cost sane.

**Contact shadows.** A tight shadow where geometry meets ground. Screen-space
contact shadows or a short AO ray do this; on a tight budget a dark blob under
the base works for a distance. Without it, everything floats.

**Ambient occlusion.** Occlusion darkens crevices and joins; keep it a
shading input, not baked into albedo, unless the lights will never move. Radius
should be small and physical (a few centimetres on a crate, larger on a room);
big soft AO everywhere just greys the model.

**Bounce light.** Fill the shadow side with the colour of what would bounce —
floor colour from below, wall colour from the side. One or two low-intensity
fills, no shadow casting, is enough. Black shadow sides read as cut-outs.

**Rim lighting.** One thin light behind the subject traces the silhouette,
roughly 10-25% of key intensity. It is the cheapest way to separate a dark
character from a dark background. Keep it off surfaces you want to stay dark.

**Subsurface scattering.** Skin, wax, leaves, marble and paper carry light
inside. Use a thickness map, a scattering radius scaled to the object (millimetres
to about a centimetre for skin — check against a reference photo), and a red
shift on the transmitted side. Uniform glow is worse than none; the tell is a
terminator that stays warm and soft, not a glowing blob.

**Volumetric light.** One or two shafts through fog, dust or a window, with
density low enough that the scene stays readable. Fake it with textured
billboards or a cone mesh when real volumetrics cost too much. Light shafts
through every opening read as smoke.

## Geometry

**Micro-bevels.** A bevel of roughly 0.5-2% of the edge length, on every hard
edge, catches a highlight and defines the form. Add it as a modifier or bevel
weight rather than modelling it; it is the cheapest upgrade for "low-poly toy"
edges.

**Panel seams.** Break large flat faces with two or three scales: big panels,
medium seams (slightly inset, darker roughness), small screws and vents. Inset
geometry reads better than a painted line because it changes the silhouette and
catches shadow.

**Silhouette detail.** Judge the asset at thumbnail size. Protrusions, handles
and asymmetric shapes must exist on the outline; detail that lives only inside
the outline disappears at distance. Vary the outline, not only the surface.

**Procedural clutter.** Scatter props with variation in rotation, scale, colour
and damage. Cluster where activity would happen — along walls, at entrances,
near work areas — not uniform noise. Keep it out of player paths and colliders,
and never let clutter steal the read of the important object.

## Camera and post

**ACES tone mapping.** Map linear HDR to display through ACES (ACEScg/ACEScct
for renders, the ACES filmic curve or LUT in engine), set exposure so mid-grey
lands near 0.18, and tone map once. Two stacked tone maps are the usual cause of
muddy, desaturated output. Highlights should roll off, not clip to white.

**Depth fog.** Exponential distance fade toward a scene-tinted colour gives
aerial perspective and separates layers. Keep it subtle (around 5-20% at the
far plane) and colour it from the sky, not grey, or the far field looks dirty.

**Subtle bloom.** Threshold just above the brightest diffuse white, small
radius, low intensity. It sells lamps and emissive accents; applied broadly it
smears the image and reads as a cheap glow filter.

**Depth of field.** Focus on the subject, aperture matched to the intended lens,
and near/far limits so the world stays legible. Blur never touches UI, text or
the silhouette you just built. A focus pull during a shot is a camera decision,
not a post default.

**Order.** Fog belongs in the scene pass before tone mapping. Then DOF, bloom,
tone map, grade. Match the engine's pipeline rather than adding a second copy of
any stage; when in doubt, remove a stage and see whether the image improves.

## When the output is a prompt, not a scene

For textures, models, HDRI and stills, the prompt carries the same levers. Name
the material and its failure, not just the subject:

- material and physical scale ("weathered oak, 1 m crate, 40 cm planks")
- the cause of wear ("salt air, dragged on concrete, edges abraded")
- map set requested, separately: albedo, roughness, normal, AO, height
- lighting ("overcast HDRI, single soft key from upper left, warm bounce")
- camera and lens ("35 mm, f/5.6, three-quarter view, camera at 1.4 m")
- post ("ACES, light haze, no bloom") and the target engine

"4K photorealistic, masterpiece" contributes nothing; material response and
lighting do. Ask for separate maps so the game can vary roughness and normal
strength per surface instead of shipping a single flattened image.

## Verify before claiming it looks better

- Screenshot at the game camera and at thumbnail width (about 400 px) before and
  after; the thumbnail is where detail claims fail.
- Albedo has no 0/1 patches; roughness varies; normal green channel matches the
  renderer; AO is a map, not baked into albedo.
- Contact shadow under every grounded object, nothing floats, and the shadow
  side carries bounce colour.
- Highlight histogram rolls off without clipping; only one tone map in the
  chain.
- Cost check: each extra map and light costs fill rate. Read `web-fps` when the
  frame budget, not the look, is the problem.
- If it still looks flat after this pass, delete post and fix material and
  lighting instead of adding another effect.
