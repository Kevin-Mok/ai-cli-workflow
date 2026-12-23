# Blue Snowball microphone: card profile off, no capture source

- Date: 2026-12-23
- Host: ubuntu-h7 (PipeWire 1.0.5, WirePlumber 1.0.5)
- Status: resolved (verified fix, runtime verification)
- Affected surface: USB microphone capture on PipeWire; OBS Audio Input Capture

## Symptom

The Blue Snowball LED was lit and `lsusb` listed
`Bus 003 Device 006: ID 046d:0ab9 Logitech, Inc. Blue Snowball`. ALSA also
enumerated it as `card 1: Snowball [Blue Snowball], device 0: USB Audio`.

OBS showed no usable capture device. No microphone source existed in the
PipeWire graph.

## Evidence

- `arecord -l` listed the Snowball capture device, so the kernel and ALSA driver
  were healthy.
- `pactl list short sources` and `wpctl status` contained no Snowball source.
  Sources were only the Spotify virtual mic, sink monitors, and the ALC897
  inputs.
- PipeWire did have the device object (63) plus card
  `alsa_card.usb-Blue_Microphones_Blue_Snowball_2044BAA00NJ8-00` (65).
- `pactl list cards` showed `Active Profile: off` for that card. Only the
  profiles `off` and `pro-audio` exist for this USB card.

So the USB and ALSA layers were fine. WirePlumber/PipeWire had the card but
activated the `off` profile, which exposes no sources. The missing device in OBS
was a downstream consequence of that.

## Cause

The card's stored profile had drifted to `off`. With `api.acp.auto-profile`
disabled for this device, nothing switched it back on automatically. PipeWire
therefore published no `alsa_input` source for the microphone.

## Remedy

Activate the capture profile:

```bash
pactl set-card-profile alsa_card.usb-Blue_Microphones_Blue_Snowball_2044BAA00NJ8-00 pro-audio
```

The source `alsa_input.usb-Blue_Microphones_Blue_Snowball_2044BAA00NJ8-00.pro-input-0`
then appeared, and WirePlumber persisted `pro-audio` in
`~/.local/state/wireplumber/default-profile`.

## Verification

- Source present after the profile change and listed as
  `PipeWire s16le 2ch 48000Hz`.
- Live capture probe: `arecord -D pipewire -d 3` produced a 3-second WAV whose
  peak sample amplitude was 746 (non-zero), so the microphone carried real
  signal, not silence.
- OBS already had a PipeWire client attached (`137. OBS`); it only needed to
  refresh the device list or reopen the Audio Input Capture properties to select
  `Blue Snowball Pro Audio`.

## Permanent fix

Registry entry `local-usb-mic-card-profile-off` runs
`scripts/executable_fix-usb-mic-card-profile-off.sh`. The script picks the
Snowball (or the first USB microphone card), reports the active profile, sets
`pro-audio` only when no source is published, and verifies the source appeared.

Reproducer run on this host: profile set to `off` gave 0 Snowball sources; the
script printed `activating pro-audio profile` and `source published:
alsa_input.usb-Blue_Microphones_Blue_Snowball_2044BAA00NJ8-00.pro-input-0`,
exit 0. The rerun reported `source already published` and exit 0, so it is
idempotent. `fix-list` and `fix-search` resolve the entry, and
`check --postmortem` on this report exits 0. The full ledger test file ran 62
tests with one failure unrelated to this change: its default scan roots are
hardcoded to nonexistent `/home/example` paths on this host.

## Limitations

- Runtime evidence covers one host, one USB port and one microphone, and the OBS
  device selection itself was reported by the user rather than re-inspected in
  OBS.
- The probe proves non-zero capture signal, not audio quality, gain accuracy or
  the Snowball's cardioid/omni switch position.
- Only cards that expose a `pro-audio` profile are covered. A card with other
  profiles needs the profile that provides sources.
- Persistence relies on WirePlumber's saved default profile. A reset of
  `~/.local/state/wireplumber` or a policy change can reintroduce `off`.
