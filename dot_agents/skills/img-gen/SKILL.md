---
name: img-gen
description: Use for /img-gen or to hand an image generation job to Gemini with a context dir of pics, plans and prompts.
---

# Image generation handoff

A context dir holds one image job. Keep it flat, with no subfolders, so every
file can be picked at once: `SKILL.md` (copy of this file), `plan.md`
(deliverables, output paths, checkboxes), one prompt `.md` per deliverable group,
and every reference and source image.

## Building the dir

Default location: `prompts/upload-temp/<job>/`. Copy the images, never link them.
Write the plan and prompts with exact output paths and a runnable check where one
exists. Give the user the dir path and this fish command:

    cd <job>; and agy -i "Read SKILL.md and follow it."

Add `--add-dir <folder>` for every folder outside the job that agy must read or
write. A web chat cannot write files or run checks: say so before using one.

## Running the job (image model)

1. Read `plan.md`, then the prompts, and open every image before making
   anything. Use an image in the job dir instead of downloading it again.
2. Edit from the reference pictures. Keep identity, markings, outfit and colours.
   Never redraw a subject from memory.
3. Make stills first. Show a contact sheet (source beside result) and
   wait for approval before batch work or animation.
4. Animate with code from the approved stills, changing only the moving pixels.
   Do not ask the image model for animation frames.
5. Put drafts and scripts beside the outputs, not in the job dir. Add new files only. Never overwrite a source or an existing output.
6. After two off-model tries on one item, show the results and move on.
7. Finish by running the plan's check, viewing every output, ticking the plan and
   listing files made, failures and doubts.
