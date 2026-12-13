# Both analog jacks silent after reboot: ALC897 output never created

**Symptom:** after the 18:33 boot, no audio from the front headphone jack or rear green jack.

**Evidence:** `pipewire` logged `'hw:3,0': playback open failed: Device or resource busy` at 18:33:47.
The card reported the `pro-audio` profile, but `alsa_output.pci-0000_30_00.6.pro-output-0` did not exist.
Both `alc897_dual_*_playback` loopbacks had linked back into `alc897_dual_output` instead of the hardware.

**Unknown:** what held the device during startup. Not shown to be the cause of earlier front-jack reports.

**Fix:** `set-dual-jack-audio` now cycles the card profile (off, pro-audio) until the sink exists,
and `ubuntu-start` (`ubs`, run by i3 at login) already calls it. The loopbacks relinked on their own. `--restore-headphone-gain` returned
hardware Master from raw 56 to 87.

**Prevention:** `tests/test_dual_jack_audio.py` covers recovery and unrecoverable cases.

**Not verified:** a reboot with the login hook; physical listening.

**Rerun by hand:** `~/scripts/set-dual-jack-audio`
