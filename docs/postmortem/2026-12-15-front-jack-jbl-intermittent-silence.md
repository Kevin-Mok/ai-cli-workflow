# Front jack to JBL: intermittent silence while Chrome plays

## Symptom and impact

Front 3.5 mm jack cabled to a powered-on JBL speaker. Audio plays less than half the time; a Kick stream in unmuted
Chrome was audible for about 30 s, then silent. Static also reported, especially with mpv.

## Evidence (2026-12-15, live)

- Chrome stream: unmuted, uncorked, 100%, linked to `alc897_dual_output`.
- Both loopbacks linked to `pro-output-0`; ALSA Master/Front 0 dB and unmuted.
- `Line Out Front Jack` read plugged for 30 of 30 one-second samples.
- `alc897_dual_output` volume 31% (-30.5 dB).
- Front AUX0 monitor on the hardware sink: -59 to -71 dBFS RMS. Signal present but very quiet.
- `pipewire-pulse` still logs `out of buffers` despite `mpv` `audio-buffer=1.0`.
- A `bluetoothctl` probe blocked and was stopped; the PC side of this path is analog.

## Status

Verified workaround (user confirmed "it works now"). The desktop sink was raised from 31% to 70%
(`pactl set-sink-volume alc897_dual_output 70%`) and the user was asked to turn the JBL up.
Jack-side peak went from about -46 to -35 dBFS (live content, so only roughly comparable).
At commit time the sink read 46% (-20.2 dB), so the working level may be lower than 70%.

## Cause

Likely a line level too low to hear on this speaker. Not proven: the user's own steps after the change
(JBL volume, input mode, cable) were not reported.

## Limits and follow-up

- Volume persistence across reboot is unverified.
- Static in mpv and earlier intermittent dropouts were not retested.
- If it recurs, play a phone through the same cable and JBL. A dropout there means cable or speaker.
