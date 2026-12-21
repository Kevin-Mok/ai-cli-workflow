---
name: img-gen
description: Use for /img-gen or to hand an image generation job to Gemini with a context dir of pics, plans and prompts.
---

# Image generation handoff

A context dir holds one image job:

```
<job>/SKILL.md     copy of this file
<job>/pics/        every reference and source image
<job>/plans/       plan.md: deliverables, output paths, checkboxes
<job>/prompts/     one prompt file per deliverable group
<job>/out/         drafts, contact sheets, build scripts
```

## Building the dir

Default location: `prompts/upload-temp/<job>/`. Copy the images, never link them.
Write the plan and prompts with exact output paths and a runnable check where one
exists. Give the user the dir path and this fish command:

    cd <job>; and agy -i "Read SKILL.md and follow it."

Add `--add-dir <folder>` for every folder outside the job that agy must read or
write. A web chat cannot write files or run checks: say so before using one.

## Running the job (image model)

1. Read `plans/`, then `prompts/`, and open every file in `pics/` before making
   anything. Use a file in `pics/` instead of downloading it again.
2. Edit from the reference pictures. Keep identity, markings, outfit and colours.
   Never redraw a subject from memory.
3. Make stills first. Show a contact sheet (source beside result) in `out/` and
   wait for approval before batch work or animation.
4. Animate with code from the approved stills, changing only the moving pixels.
   Do not ask the image model for animation frames.
5. Add new files only. Never overwrite a source or an existing output.
6. After two off-model tries on one item, show the results and move on.
7. Finish by running the plan's check, viewing every output, ticking the plan and
   listing files made, failures and doubts.
