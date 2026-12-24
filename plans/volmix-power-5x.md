# Add `--power` 5x gain mode to volmix

## Goal

`volmix --power` raises the Master slider top from 300% to 500% software sink
gain so headphones can drive a line-level speaker louder. An optional value
accepts a multiplier or percent (`--power 5`, `--power 3x`, `--power 500%`),
clamped to 150%-1000%. Slider mapping stays 0-100 display with 50% unity; below
unity is unchanged. Persistent default ceiling stays 300%, so the i3blocks block
and plain volmix keep their current mapping.

## Mapping

- Default: 0-50 display -> 0-100% gain; 50-100 display -> 100-300% gain (4 per point).
- Power: 0-50 display -> 0-100% gain; 50-100 display -> 100-500% gain (8 per point).
- Inverse floors at the same step so display and mixer agree.

## Clean-first behavior

`--power` first runs `~/scripts/set-dual-jack-audio --restore-hardware-gain`
(best effort) so ALSA Master sits at 0 dB headroom before software gain rises.
Failure is ignored; the mixer still opens.

## Scope

- `scripts/executable_volmix`: `POWER_MAX`, `power_ceiling()` parser, `POWER` ceiling, `gain_ceiling()` helper,
  `--power` argument, mapping helpers read the ceiling.
- `tests/test_volmix.py`: power mapping, inverse, clamp, and `change` cases.
- `docs/audio/README.md`, `docs/smoke-tests.md`: flag usage and clipping note.

No change to app columns, state file format, or the i3blocks default mapping.

## Risks

- 500% software gain clips loud material before the DAC.
- While `--power` is on, volmix display and the block can disagree: the block
  clamps above-300% gain to 100% and scrolling it jumps down to 280%.

## Verification

- `python3 -m unittest tests.test_volmix`
- `python3 -m py_compile scripts/executable_volmix`
- `python3 -m pytest tests/test_i3blocks_volume.py`
- Installed copy check after `refresh-config`: `cmp -s ~/scripts/volmix scripts/executable_volmix`
- Live: `pactl get-sink-volume` after a power-mode change.

## Rollback

Revert the focused commit; re-apply scripts.
