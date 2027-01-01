---
tags: [skill-creator]
max_turns: 25
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

The little canvas shooter in `game/` plays differently on my two machines. On my
144 Hz laptop the player crosses the screen fast and the enemies swarm instantly;
on the 60 Hz work monitor it feels sluggish. Firing rate also changes with the
monitor. Can you make movement, bullets and enemy travel behave the same at any
frame rate, without changing how the game feels at 60?

Input files: game/index.html, game/game.js
