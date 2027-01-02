# Boom 2 connected but the PC played nothing through it

## Symptom and impact

The `soundcore Boom 2` showed as connected (BlueZ `Connected: yes`, default
sink `bluez_output.5C_D1_9C_AE_8D_E6.1`, A2DP/SBC), yet nothing came out of it.
Earlier the user reported the PC "not connecting" to the speaker at all. No
sound was reachable from the bar, and middle-clicking the volume block only
swapped the two 3.5 mm jack states, so the Bluetooth sink could not be chosen
from the bar.

## Evidence (2027-01-02, live)

- `bluetoothctl info 5C:D1:9C:AE:8D:E6` reported `Connected: yes`,
  `Paired/Trusted: yes`; `bluetoothctl devices Connected` listed only that device.
- `pactl get-default-sink` already returned
  `bluez_output.5C_D1_9C_AE_8D_E6.1`; `pactl list short sinks` showed it
  `SUSPENDED` and the analog ALC897 sink `RUNNING`.
- `pactl list short sink-inputs` showed six module loopbacks from the dual-jack
  drop-in on the analog sink plus one real stream: Spotify on `spotify_cable`.
  No application stream was on the speaker.
- `paplay -d bluez_output.5C_D1_9C_AE_8D_E6.1 /usr/share/sounds/alsa/Front_Left.wav`
  drained with no error, so the speaker path itself worked.
- `journalctl --user -u bt-autoconnect` logged
  `❌ paired, but the link did not come up: org.bluez.Error.Failed` every 44 s
  while the speaker was off, then `✅ connected soundcore Boom 2` once it
  advertised. The same cycle produced the bluetoothd
  `Unable to get Hands-Free Voice gateway SDP record: Host is down` lines.

## Cause

Two separate owners failed:

1. Connection: the speaker is only connectable while it advertises, so the
   `bt-autoconnect` retry loop needs the speaker switched on. While it was off
   every attempt failed; the existing loop then claimed it correctly.
2. Routing: Spotify keeps its own `spotify_cable` sink by design, and no other
   app stream existed. Being the default sink does not move per-app streams,
   so a connected, default Bluetooth speaker stayed silent.

The middle-click cycle had no Bluetooth state at all, which is why the bar could
not recover the routing.

## Remedy

- Moved the playing stream by hand:
  `pactl move-sink-input 468476 bluez_output.5C_D1_9C_AE_8D_E6.1`; the speaker
  sink went `RUNNING` and the tone test confirmed the path.
- Added `set-dual-jack-audio --cycle-output`, which walks
  `speakers -> headphones -> bluetooth -> speakers` (Bluetooth skipped when no
  `bluez_output.*` sink exists), sets the default sink, moves every real app
  stream (loopbacks excluded), and rewrites the saved jack choice only for jack
  targets. The bar volume block middle click now runs it.
- Documented the routing rule in `docs/audio/README.md`.

## Verification

- `python3 -m pytest tests/test_dual_jack_audio.py tests/test_i3blocks_volume.py -q`
  passed 29 tests with 28 subtests after RED failures on the new cycle cases.
- Live run of `./scripts/executable_set-dual-jack-audio --cycle-output` three
  times printed `speakers`, `headphones`, `bluetooth`; the default sink followed
  each switch and the Spotify stream index moved from `46` back to `468347`
  (the Boom 2 sink) on the Bluetooth step.
- A tone played through the Bluetooth sink without error.

## Limits and follow-up

- Actual listening was not confirmed by the user; the sink reported `RUNNING`
  and the stream moved, which proves delivery, not audibility.
- The `org.bluez.Error.Failed` retry noise while the speaker is off remains;
  it is expected for an unreachable device and was not changed.
- Cycling to Bluetooth is not persisted; after the speaker disconnects the
  default sink falls back, and the saved jack choice is untouched by the cycle.
- The block icon and volume keep following the running/parked/default Bluetooth
  sink as before.
