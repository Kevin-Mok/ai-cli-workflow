# Dual-jack audio recovery

The desktop plays the same stereo sound through front/top headphones and rear green-jack speakers. Run `~/scripts/set-dual-jack-audio` to restore the mixer switches; `ubs` and i3 startup run it automatically with `--output both`, so both jacks are enabled at every launch. The helper preserves volume and requires `alsa-utils` but no sudo.

## Switch jacks and mix applications

Middle-click the volume block to cycle the output: rear speakers only, then
front headphones only, then the connected Bluetooth speaker (selecting it
becomes the default sink and moves real app streams onto it, so music follows),
and back to the rear speakers. With no Bluetooth sink present the cycle stays
between the two jack states. The jack choice is saved in
`~/.local/state/dual-jack-output` and restored by later plain helper runs, but
the login hook always forces **both** jacks on, so a saved single-jack choice
cannot silence headphones after a reboot. Bluetooth is never saved, and it is
skipped whenever it is not connected. Press `o` in the mixer for the jack-only
swap. To switch back by hand, run
`~/scripts/set-dual-jack-audio --output both` (or `--output headphones` /
`--output speakers`); a plain `~/scripts/set-dual-jack-audio` still restores the
saved value.

The bar volume block shows and adjusts the same hardware-sink master slider as
`volmix`: 50% is unity, 100% is 3x software gain, and each scroll step moves
5%. Gain above 200% clips any material without headroom before the DAC, so
keep loud sources near or below 50%.

To drive a speaker from the headphone jack, run `volmix --power` (default 5x,
or pass a multiplier/percent: `volmix --power 5`, `--power 3x`, `--power 500%`).
It first restores full ALSA hardware gain, then raises the Master top from 300%
to the chosen 150%-1000% software gain (8% per slider point above unity at 5x).
This mode clips loud material sooner, and while it runs the bar block still caps
its display at 100%: scroll the block once and it drops back to 280% gain.

**Super+V** runs `~/scripts/volmix`. Master is the physical output and affects
everything. Desktop is the default output shown on the bar; Spotify bypasses
it. Closed applications stay listed, and a volume set on one applies when it
returns. Each app is a separated vertical dot-matrix meter with a
green-to-yellow-to-red fill, and its percentage sits under the bar (`M` when
muted). Playing apps replace the middle icon row with an animated cava-style
spectrum (`--plain` uses ASCII) so playback is visible at a glance while the
dot bar and percentage keep showing the set volume; number keys set 10× their
digit (press `5` for 50%), Up/Down or the mouse wheel change volume by 5%,
hovering over a column selects it without changing volume, and clicking a bar
sets its volume by vertical position. The
mixer has no daemon, so history and queued volumes update only while it is open.

Master stays pinned on the left. App columns sort currently playing apps first,
newest playback first, then inactive apps by recency, with no fixed app pins.

## Bluetooth speaker pairing

`~/scripts/bt-pair` pairs, trusts and connects a Bluetooth speaker in one
command, using a BlueZ `NoInputNoOutput` agent so no passkey prompt appears. It
finds the device by name substring (default `soundcore Boom 2`, override with
`--name`, `BT_PAIR_NAME`) or by MAC, then reports the audio sink once PipeWire
opens it.

```sh
bt-pair                                  # default target
bt-pair --name "Boom 2" --scan-timeout 30
bt-pair 5C:D1:9C:B0:FD:68                # explicit MAC
bt-pair --list --plain                   # known devices, no pairing
bt-pair --dry-run --json                 # plan only, machine-readable
```

Exit codes are `0` success, `2` usage, `3` runtime failure (not found, pairing
refused, link down), `130` interrupt. `--json`, `--plain`, `--quiet` and
`--details` control output; progress goes to stderr.

After connecting it also sets the Bluetooth sink as the default and moves every
real application stream onto it (`--no-route` leaves routing alone), then prints
the sink name, for example `bluez_output.5C_D1_9C_AE_8D_E6.1`.

Some speakers advertise two identities for the same box: one classic BR/EDR
endpoint that carries A2DP, and one LE endpoint for app control. Pairing the LE
one links without any audio sink. `bt-pair` scores candidates and prefers the
classic audio endpoint, printing `N devices match` when it has to choose;
`bt-pair --list --plain` marks each known device `classic` or `le`.

The bar volume block now follows that sink: while a Bluetooth sink is running,
has an application stream parked on it, or is the default, it shows the `📶`
symbol and its volume, and clicks and scrolls control the Bluetooth sink.
Middle click cycles rear speakers, front headphones, then the connected
Bluetooth sink and back to the rear speakers. `volmix` picks the same sink for
its
Master column, so a connected speaker is what Super+V adjusts; the hardware jack
reappears as Master as soon as the speaker stops and is no longer default.

`bt-volume` reads that speaker volume straight from PipeWire without changing
anything:

```sh
bt-volume                                # default target
bt-volume --name "Boom 2" --details      # per-channel dB and codec
bt-volume 5C:D1:9C:AE:8D:E6 --json       # by MAC, machine-readable
bt-volume --list --plain                 # every Bluetooth sink and its volume
```

It prints the percent, mute and default-sink flags, codec and connection state,
and exits `3` with the `bt-autoconnect` hint when the speaker is not connected.

To send Spotify back to its own cable, move its stream by index:

```sh
pactl move-sink-input "$(pactl list short sink-inputs | awk '/Spotify/{print $1}')" spotify_cable
```

### Reclaim the speaker automatically

`bt-autoconnect.service` keeps `bt-pair` running in the background. While the
speaker is connected it only re-checks every 30 s; while it is disconnected it
scans every ~12 s and claims the speaker as soon as it advertises, which is what
the speaker does when you press its pairing button to switch away from a phone.
A connected phone is not discoverable, so the desktop does not steal a playing
link. Check or steer it with:

```sh
systemctl --user status bt-autoconnect
journalctl --user -u bt-autoconnect -n 20
systemctl --user stop bt-autoconnect      # stop reclaiming on purpose
bt-autoconnect --once --plain            # one manual cycle
```

Verify a reclaim by disconnecting and watching the journal: the service
reports `✅ connected soundcore Boom 2` and the `bluez_output` sink returns
within about half a minute.

A connected speaker is not enough for sound: each app stream has its own sink.
Spotify stays on `spotify_cable` by design, so a speaker that is connected and
default can still be silent. Middle-click the volume block to cycle onto
Bluetooth, or move the stream by hand:

```sh
pactl move-sink-input "$(pactl list short sink-inputs | awk '/Spotify/{print $1}')" \
  "$(pactl list short sinks | awk '$2 ~ /^bluez_output\./ {print $2; exit}')"
```

`set-dual-jack-audio --cycle-output` does the same switch and also moves every
other real app stream, leaving the dual-jack loopbacks in place.

The `soundcore Boom 2` has no 3.5 mm AUX and its USB-C port carries no audio, so
Bluetooth is the only route. Because the speaker advertises SBC only, expect
roughly 150-250 ms latency: fine for music, visibly late for video. A USB
Bluetooth dongle sold as a "receiver" (3.5 mm in, wireless out) does not help;
this PC's built-in adapter already exposes the Audio Source profile.

## Cava replacement

The distro `/usr/bin/cava` 0.7.4 segfaults on this PipeWire/PulseAudio host.
`~/.local/bin/cava` from this repo shadows it and provides `cv`/`cava` as a
Python curses spectrum visualizer. It captures the default sink monitor with
`parec` (override with `--source <monitor>`), computes log-spaced FFT bands
with numpy, and draws a bar graph with eighth-block partial tops. Bar colors
follow the active wallpaper's pywal palette: for wallpapers recorded in
`~/.cache/wal/colors.json`, cava uses `color1` through `color6` from the
matching raw scheme in `~/.cache/wal/schemes/` (the readable-theme pass in
`colors.json` intentionally keeps its ANSI accents nearly static across
wallpapers). If no raw scheme matches, cava falls back to `color1`–`color6`
in `colors.json`, and uses the legacy green-to-yellow-to-red gradient when the
palette is missing or malformed. Set `CAVA_PYWAL_COLORS` to override the
palette path for diagnostics. Running `cava` watches the palette file,
repaints its bars, and updates colors within half a second after an i3
wallpaper change rewrites the pywal theme. Restart any cava process that was
already running before this watcher was deployed.

Use `--plain` for ASCII, `-b/--bars`, `-f/--framerate`, and `-S/--sensitivity`
to override settings, or `-p/--config` to read the basic `bars`, `framerate`,
`sensitivity`, and `input` `source` options from a cava-style INI file. In the
TUI, `q`/Esc quits, Up/Down changes sensitivity, Left/Right changes bar count,
and `r` reloads the config and pywal palette immediately.

## Saved boot mapping

`alc897-dual-jack.fw` is the working HDA retask firmware snapshot for codec `0x10ec0897`, subsystem `0x14629c95`. It was already installed at `/lib/firmware/hda-jack-retask.fw`; `/etc/modprobe.d/hda-jack-retask.conf` already loads it with:

```text
options snd-hda-intel patch=hda-jack-retask.fw,hda-jack-retask.fw,hda-jack-retask.fw,hda-jack-retask.fw
```

Pins `0x1b` (front/top) and `0x14` (rear green) share output association 1. The mixer names are `Front` and `Surround`, respectively; `Surround` here carries the same stereo stream, not separate surround content. The helper discovers the card number instead of assuming card 3, unmutes Master/Front/Surround, and does not alter pin assignments or PipeWire routing.

This snapshot is recovery evidence, not an automatic system installer. Reinstalling boot firmware on this exact motherboard needs administrator access and a reboot; do not apply it to other hardware. No system firmware or module configuration was changed in this task.

## Restore headphone volume

Select **Front and Rear Analog** in the desktop audio settings. With the
[ALC897 PipeWire drop-in](60-alc897-dual-output.conf) loaded, this output plays
ordinary stereo through both jacks. To restore the drop-in on this ALC897
desktop, open a terminal in the repository, pause playback, and run:

```sh
install -Dm644 docs/audio/60-alc897-dual-output.conf ~/.config/pipewire/pipewire-pulse.conf.d/60-alc897-dual-output.conf
systemctl --user restart pipewire-pulse
pactl set-default-sink alc897_dual_output
```

If both jacks are quiet at a high desktop
volume, read the shared hardware Master and the default sink first.

```sh
amixer -c Generic_1 sget Master
pactl get-default-sink
```

On this host, both jacks were quiet with the desktop slider at 88% and
hardware Master at −15 dB. If the default sink is `alc897_dual_output` and
the hardware Master shows the same attenuation, pause playback and lower
the desktop slider before setting the hardware Master to unity.

```sh
./scripts/executable_set-dual-jack-audio --restore-headphone-gain
```

`ubs` runs the helper with `--restore-hardware-gain`, so each login puts the
hardware Master back at 0 dB and leaves desktop volume where it was. That is
the clean loudness path: ALSA resets this card's Master to raw 56
(−23.25 dB) on boot, and software sink gain above unity only adds clipping,
audible as static on loud material. Raise desktop volume first; keep
software Master at or below 50% in `volmix` for distortion-free playback.

Use the desktop slider to raise volume gradually. The user confirmed a
comfortable listening level after this adjustment. Spotify Cable uses its
own playback route and may play louder, so start Spotify at a low app volume.
No sudo is required. To undo this specific adjustment, set Master to raw 67
before restoring the previous desktop volume. Mixer gain after reboot is
still unverified.

## Verification and rollback

Run the helper, then use `paplay` with the system front-left and front-right samples and listen to both devices. Repeat after a fresh i3 login. Both speakers must be powered and the rear cable must use the green output jack. Actual listening establishes audible output; an unmuted mixer alone does not.

To stop automatic unmuting, remove the `set-dual-jack-audio` call from tracked `scripts/executable_ubuntu-start` and apply that script. This leaves the existing boot mapping and volume untouched. Existing `fix-aux-speaker-audio` remains available for separate PipeWire sink-mute/routing problems.

## Silent jacks with a busy audio stack

If both jacks go silent while players still report output, run the registered wedge repair before touching the mixer or the saved jack choice:

```sh
python3 ~/.agents/skills/postmortem-memory-fix/scripts/postmortem_memory.py fix-run local-alc897-boot-audio-wedge
```

It stops the user audio stack, pokes the ALC897 codec with a 1 s raw tone, restarts the stack, and unmutes both jacks. `--check` inside the script only reports the boot device-busy signature.
