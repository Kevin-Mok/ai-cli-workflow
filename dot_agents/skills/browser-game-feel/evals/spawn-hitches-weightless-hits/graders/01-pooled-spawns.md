---
type: llm
focus: trace
weight: 1
---

Bullets and particles are acquired from a preallocated pool and returned on death, so spawning a shot or a burst no longer constructs new objects in the hot path.
