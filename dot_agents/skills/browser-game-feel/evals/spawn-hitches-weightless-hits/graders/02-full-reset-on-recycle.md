---
type: llm
focus: trace
weight: 1
---

Every mutable field of a recycled object is reset on acquire or release (position, velocity, lifetime, hit flags), so pooled objects cannot spawn with leftover state.
