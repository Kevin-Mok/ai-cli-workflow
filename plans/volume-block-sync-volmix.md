# Sync i3blocks volume block with volmix

## Purpose
Fix i3blocks volume block scroll/display so it controls the same master sink
slider as `scripts/executable_volmix`: hardware sink
`alsa_output.pci-0000_30_00.6.pro-output-0` with fallback to the default sink,
0-100% display mapped onto 0-200% PipeWire gain, and 5% scroll steps.

## Context And Scope
- `dot_config/i3blocks/scripts/executable_volume` reads and changes ALSA
  `amixer` default Master; on this host that is not the volmix hardware sink.
- `scripts/executable_volmix` works through `pactl` on the hardware sink, maps
  50% to unity (100% sink gain), and steps 5%.
- Update the block triggers/display, its tests, README and audio smoke text.
- Preserve left-click unmute, right-click mute, middle-click jack toggle,
  device/jack emoji, and the `--plain`/format options. Do not change volmix.
- Protected pre-existing dirty state is kept untouched; only files listed
  here are edited.

## Checklist
- [x] Record initial status and relevant audio evidence.
- [x] Define scope and assumptions.
- [x] Update `tests/test_i3blocks_volume.py` to specify pactl master behavior; observe RED (14 failures).
- [x] Implement matching pactl read/mute/scroll logic in `executable_volume`; observe GREEN.
- [x] Update README, docs/audio/README.md and docs/smoke-tests.md.
- [x] Run focused and related tests, apply live config with `refresh-config`.
- [x] Record final evidence and review notes.

## Verification
- Focused: `python3 -m pytest tests/test_i3blocks_volume.py`
- Related: `python3 -m pytest tests/test_volmix.py tests/test_dual_jack_audio.py`
- Manual/observable: mock checks cover sink selection, 50% unity mapping,
  mute, 5% scroll with 2x sink gain, clamping and fallback. Live config check
  confirms installed block matches repo source.

## Progress And Evidence
- Initial dirty tree captured with `git status --short`; unrelated changes
  present and excluded.
- Live evidence: default sink is `alc897_dual_output`; volmix hardware sink is
  130% PipeWire gain; ALSA default `amixer get Master` reported a different
  mixer, explaining block/volmix divergence.
- `fish -c 'refresh-config'` completed, but `~/.config/i3blocks/scripts/volume`
  is a migration-preserved target outside normal chezmoi management and stayed
  at the old HEAD version. Live file matched initial HEAD, so no local edits
  needed preserving; copied repo script to live path and verified `cmp` matches.
- Focused/related tests: `python3 -m pytest tests/test_i3blocks_volume.py
  tests/test_volmix.py tests/test_dual_jack_audio.py -q` -> `35 passed, 20
  subtests passed`.
- `bash -n dot_config/i3blocks/scripts/executable_volume` passed. Live script
  output matched `volmix --list`: block showed `🎧65%` / `🎧65`, volmix Master
  showed `65%`.

## Review Notes
- Rollback: restore README, docs/audio/README.md, docs/smoke-tests.md, the
  volume script and its test file to HEAD; copy the previous script back to
  `~/.config/i3blocks/scripts/volume` if reverting live behavior. No state
  migration or volmix change required.
- Material risk: live apply needs manual copy for this path because
  `refresh-config` preserves it, so future source edits must repeat the copy.
