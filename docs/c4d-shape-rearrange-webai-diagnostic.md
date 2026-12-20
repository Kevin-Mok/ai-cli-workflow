# Rearrange Tangled C4D Wallpaper Shape: Web AI Image-Edit Handoff

Paste this whole document and attach `01-c4d-red-black.webp` (from the temporary attachment directory) into a web AI image editor to get a concrete, minimal edit plan that rearranges the tangled 3D shape into a cleaner intentional composition while preserving the original style.

## Question

1. How should the shape in Image 1 be rearranged into a cleaner, intentional composition while preserving its dark red/black palette, glossy liquid-metal ribbons, honeycomb orb, glowing molten core, droplets, lighting and cinematic 3D render finish?

## Constraints

- Treat Image 1 as the only source image and the visual ground truth. Do not invent a different subject, palette, camera angle or render style.
- Preserve the existing dark red/black palette, near-black background, red-orange glow, glossy metal/glass filigree, honeycomb-cell sphere, droplets, and cinematic 3D finish.
- Fix the parts that read as "haywire": the dense tangled cluster at the upper right, the overlapping/knotted central ribbons, malformed, broken, twisted or stray fragments, and cluttered small debris around the main forms.
- Prefer a clean, readable, intentional composition: separate and untangle the main forms, sweep ribbons in smooth coherent curves around the glowing honeycomb orb, open negative space on the left, and balance the right side.
- Keep natural-looking droplets and small glowing accents where they support the composition; remove only broken, duplicated or distracting fragments.
- Output should remain a 16:9 desktop wallpaper at or above the source resolution, with no text, logos, watermarks, borders or UI chrome.
- Use the web AI's own editing tools (inpainting, regional edit, prompt-to-image options) as available. Verify current model/tool capabilities and terms on the web and cite URLs with the date read; mark gaps unverified instead of filling them from memory.

## Files to attach for context

Attach the single ordered copy from the temporary attachment directory [`/tmp/web-handoff-c4d-shape-rearrange-wPzw2J`](file:///tmp/web-handoff-c4d-shape-rearrange-wPzw2J); do not attach extra files or secrets.

| # | Attachment filename | Source local file | What it shows / why attach it |
| --- | --- | --- | --- |
| 1 | `01-c4d-red-black.webp` | `/home/kevin/c4d-red-black.webp` | Image 1, the original 1344x756 dark red/black 3D render whose tangled shape should be rearranged. |

## Current setup

Snapshot timestamp: 2026-12-20 18:13:50 EST (-0500). Facts below were measured locally at or just before that time.

### Source image

| Item | Measured value |
| --- | --- |
| Path | `/home/kevin/c4d-red-black.webp` |
| Format / mode | WebP RGB, 8-bit per channel |
| Dimensions | 1344x756 (16:9) |
| Size | 177,582 bytes |
| Modified | 2026-12-20 17:25:38 EST (-0500) |
| Mean RGB | (47.4, 13.3, 13.1) |
| Luminance p10 / p25 / p50 / p75 / p90 / p99 | .010 / .021 / .044 / .109 / .195 / .439 |

Luminance percentiles were computed on a 160x90 downsample using `0.2126*R + 0.7152*G + 0.0722*B` normalized to 0–1.

### Visual composition observed

| Region | Observed problem / opportunity |
| --- | --- |
| Left third | Mostly near-black negative space with sparse droplets; keep this clean and open. |
| Center | Glossy metal/glass ribbon forms loop and cross over each other and the honeycomb orb; the crossings read as tangled. |
| Upper right | Dense cluster of overlapping curved shells, tendrils and thin glowing lines; the busiest and most "haywire" area. |
| Core | Honeycomb-cell sphere/rings with a strong red-orange molten glow; keep as the focal point. |
| Lower center | Smaller glowing cell cluster/ring with droplets; can be simplified or partially calmed. |
| Edges | Scattered droplets and faint streaks; keep only those that do not look like broken fragments. |

### Why this handoff exists

- A local image-edit attempt could not run because the available local image provider had no active image model/credit for this session. This document prepares the same edit for an external web AI image editor instead.

## What to calculate

- Identify the smallest set of edit regions (masks/boxes) that removes the haywire read while keeping the strongest focal elements and the original lighting.
- Propose a clear composition layout for the rearranged forms (for example: honeycomb orb slightly right of center, ribbons sweeping in clean arcs around it, calm upper-right cluster, open left negative space).
- Decide which elements should be regenerated/inpainted versus preserved from Image 1, and specify edits that avoid seams, duplicated ribbons, style drift or altered glow color.
- Give a concrete edit prompt and negative prompt tailored to a region-aware image editor, plus suggested strength/denoise or equivalent settings where the tool supports them.
- Describe what a successful rearranged result should preserve and what may change, and how to check for leftover malformed fragments.

## Ask

1. Analyze Image 1's composition and list the specific regions and shapes that make it read as tangled or haywire, using the file and measured observations above. Mark anything you cannot determine from the image as unverified.
2. Recommend the single cleanest rearrangement direction that fixes the tangled shape with the least change to the original style and palette, and explain why it beats more aggressive re-renders.
3. Give a paste-ready regional edit prompt (with negative prompt if useful) for a web AI image editor, including exact region priorities and what to keep untouched. If the tool supports masks or strength controls, give concrete suggested values.
4. Provide a short verification checklist for the edited output: composition readability, absence of broken/duplicated fragments, preserved palette/lighting/honeycomb/ribbon style, 16:9 framing and no text/watermarks.
5. State any missing measurements, tool limitations or assumptions explicitly rather than filling them from memory.

## Falsifier

If the source image is not actually 1344x756 with the measured dark red/black stats (for example, if the attached image is a different crop or version), the region guidance and edit plan may not match the file the web AI sees.

## Reuse boundaries

- This snapshot is tied to 2026-12-20 18:13:50 EST and the measured `/home/kevin/c4d-red-black.webp` file above.
- If a web AI result is produced and then refined, append a new timestamped snapshot or create a new doc for that later decision instead of silently overwriting this evidence.
- Keep secrets, account IDs, tokens and unrelated personal context out of any future appended snapshot.
