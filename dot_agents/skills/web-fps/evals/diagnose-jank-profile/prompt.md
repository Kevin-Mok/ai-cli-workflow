---
tags: [skill-creator]
max_turns: 25
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

My WebGL game sits at a flat 31fps on my MacBook Air with a 1440p external
display — it isn't stuttery, it's just exactly half rate, which smells like the
display refresh sync. Chrome's performance panel shows almost no JavaScript
self time, the GPU row is packed edge to edge, and the canvas backing store is
3840 × 2160. I already have Low/Medium/High/Epic presets and they barely move
the number. Write `diagnosis.md` with the most likely cause, the exact change
order, and how I verify the fix on this machine versus a phone. Don't rewrite
the renderer on a hunch.
