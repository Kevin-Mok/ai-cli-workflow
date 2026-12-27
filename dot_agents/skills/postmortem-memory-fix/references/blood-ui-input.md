# Blood UI input modifiers

Use these reviewed findings when a Blood GUI reads pointer modifiers and the press means the wrong
thing, or when a drag carries fewer files than the visible marks.

## bond-linux-pointer-ctrl-bit

- Status: **verified_fix**; root-cause confidence: **confirmed**; verification scope: **runtime**.
- Symptoms: Ctrl+click in Bond's photo grid selects a file instead of marking it; dragging a tile
  after Ctrl+click offers one `text/uri-list` entry, so a browser receives one file; Ctrl+A and
  Ctrl+wheel still work.
- Applicability: Blood apps on X11 whose pointer handlers read `Mods.ctrl` directly for Ctrl
  gestures, while the same app's key path already uses `Mods.cmd`.
- Diagnostic checks: Run `spike-host --mode buttons` (or log `HostEvent.mods`) and compare a plain
  press with a Ctrl press; the X11 host reports Ctrl as `MOD_PRIMARY`, which `ui.engine.mac_mods`
  decodes as `cmd`. Confirm `key_press` folds `ctrl: mods.cmd` in the app while press handlers do
  not.
- Remedy: Fold the bit once for pointer paths, e.g. `ctrl_held(mods) = mods.cmd || mods.ctrl`, and
  use it in tile press actions, raw pointer press decoding and the drag box's add flag.
- Verification evidence: A before/after A/B on a private Xvfb with a cooperative XDND target
  offered `b.jpg` before and `b.jpg` plus `a.jpg` after for two Ctrl+clicks and one drag; a real
  Chrome drop page received both files.
- Limitations: Only X11 was exercised; the drag box's Ctrl add has a unit test but no real-window
  test. A plain click followed by Ctrl+click marks both by design (`mark_picked`), not because of
  this defect.
- Sources:
  - [2026-12-26-ctrl-mark-on-linux.md](/home/kevin/coding/blood/bond/docs/postmortem/2026-12-26-ctrl-mark-on-linux.md) (SHA-256 `dc1726d250e5`; 1 alias(es), all retained in [sources.json](../sources.json)).
