# web-fps quality push and applier

Date: 2026-12-28

## Lookup record

Query: `fps frame rate jank 60fps` and `web performance render quality` via
`postmortem_memory.py`. No matching knowledge; the helper also reports a
pre-existing duplicate report hash
`2bdbeb1d8543a3e7d53df65156c519f4e0f3a6390a589df750cef39e95952c15` in the
tracked ledger. Applicability: none. Remediation therefore starts from the
shipped `web-fps` skill and a fresh reproducer, not a stored fix.

## Symptom class

Sites that render continuously (games, charts, tiling dashboards) do not just
need a defence against dropping below 60; they benefit from spending any spare
frame budget on quality. A controller that only steps down leaves the device
underused, and one that treats a 17.25 ms delta as "late" freezes Auto at a low
level on ordinary 60 Hz jitter.

## Fix

1. `assets/web-fps.mjs` and `assets/web-fps-page.mjs` estimate the display
   refresh from the smallest stable delta, count misses over 1.35× that
   interval, and step two levels at half rate.
2. Both controllers probe an `overscale` multiplier (1.0 → 1.5 in 0.1 steps)
   once the page holds its top level cleanly. A miss lowers overscale before
   dropping a preset, and every failed probe doubles the next wait to 60 s.
   `bufferSize(w, h, dpr, level, overscale)` applies it to the real buffer.
3. `scripts/executable_web-fps-apply` installs the meter, the quality select,
   the assets and the Tier A scaffold on plain-HTML and Vite sites. Next, Hugo
   and other framework sites are reported with their mount point instead of
   editing generated output.
4. `assets/web-fps-page.mjs` exposes `--fps-render-scale` and
   `data-fps-quality` so canvas-bearing static pages can honour the same
   ladder, and `assets/web-fps-auto.mjs` makes the whole Tier B case one
   module tag.

## Evidence

- Controller simulation: clean 16.6 ms device climbs Epic overscale
  1 → 1.1 → … → 1.5; half-rate 33.4 ms settles Low at overscale 1.
- `python3 -m unittest tests/test_web_fps_apply.py` passes 6/6 (tier
  detection, idempotency, dry run, exit codes, JSON, glyph-free output).
- `python3 -m unittest discover -s tests -p test_skill_admissions.py` passes
  7/7 with the updated measured costs.
- Routing gate still 76/84 exact; skill file 227 lines, 248-byte description.

## Residual risk

Overscale cannot prove headroom from rAF alone on a 60 Hz display; only the
"still 60" probe is honest. Thermal throttling and battery saving can make a
probe pattern noisy, so failed probes back off and never force sustained load.
Framework mounting and per-site knob mapping remain manual work tracked in
`plans/web-fps-all-sites.md`.
