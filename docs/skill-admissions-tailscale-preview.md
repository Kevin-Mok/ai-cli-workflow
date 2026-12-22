# `tailscale-preview` phone-preview skill — PASS (2026-12-21)

Explicit user request: in `lc`, always create a Tailscale-deployable web server
for web apps so a site preview is reachable from the phone browser. Proven
command from the card repo: `HOST=0.0.0.0 PORT=8080 node scripts/serve-static.mjs`
returned 200 on `http://<tailnet-ip>:8080` and on localhost. Description 303B,
body 4233B; value 4, uniqueness 2, cost 181.575, score 5.507. Closest:
`existing:smoke-test-capture` (manual verification actions and expected results)
and `existing:playwright` (local browser-driven app verification); neither owns
bind host/port selection, Tailscale URL discovery or phone reachability.
Bundled helper picks a free port from 8080, binds `0.0.0.0`, detects static
export / Next / Vite / Astro / own runner / plain HTTP / Docker, supervises
the child through SIGTERM, and verifies the tailnet URL.
Frozen trigger case `tailscale-preview-phone` added.
