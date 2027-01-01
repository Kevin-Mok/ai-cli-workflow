---
tags: [skill-creator]
max_turns: 25
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Two problems in the canvas shooter under `game/`. First, once I bumped the enemy
count up the frame rate tanks — I think it is the bullet-versus-enemy collision
loop. Second, chasers run straight at where I am right now, so they whiff when I
move, and all their behaviour lives in one big if-chain that I can't extend
without breaking something. Can you fix the scaling, make chasers actually lead
me, and give the enemies clean states I can add to?

Input files: game/index.html, game/game.js
