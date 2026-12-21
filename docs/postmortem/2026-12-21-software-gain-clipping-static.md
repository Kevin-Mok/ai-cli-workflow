# Static during loud Spotify playback from software sink gain

Raising `volmix` Master past software unity squared loud peaks ahead of the
ALC897 DAC, which the user heard as static. The card had 23 dB of unused
hardware headroom, so the clean fix was hardware gain at login and keeping
software gain at or below unity.

- Symptom: Static and distortion during loud Spotify playback with `volmix`
  Master at 85; the same material is clean when Master is lowered.
- Impact: Listening above roughly 200% software sink gain was unusable on the
  ALC897 front and rear jacks.
- Evidence: The new 0-300% curve mapped slider 85 to 240% sink gain
  (+21.6 dB) on top of an 85% Spotify stream. The measured hardware sink read
  `aux0: 111411 / 170% / 13.83 dB` during the report. ALSA showed
  `Master Playback Volume` raw 56 (−23.25 dB, 0.75 dB steps) with `Front` and
  `Surround` at unity, so the card was attenuating in hardware while the
  desktop was boosting in software. A 5 s `astats` capture of
  `spotify_cable.monitor` with Spotify playing returned `Peak level: -inf`
  (no signal in that monitor at test time), so it did not establish program
  peak level; the audible comparison and mixer readings carried the diagnosis.
- Cause: Software sink gain above 100% multiplies already-mastered material.
  Loud peaks reach and exceed 0 dBFS and clip before the DAC; in Spotify's
  case the player was also at 85%. Hardware `Master` was 23 dB down, so volume
  was being recovered in the one stage that cannot exceed full scale.
- Remedy: Restore the card's hardware Master to 0 dB and take loudness from
  hardware headroom. `scripts/executable_set-dual-jack-audio
  --restore-hardware-gain` sets ALSA `Master` to raw 87 without touching
  desktop volume and still restores the saved jack choice; `ubs`
  (`scripts/executable_ubuntu-start`) now runs it at every login because ALSA
  resets this card to raw 56 on boot. Both `volmix` and the i3blocks volume
  block keep a 0-100 slider over a 0-300% sink range with 50% unity, and use
  the same floored inverse (`gain // 2`, `50 + (gain - 100) // 4`) so the two
  readouts agree. Keep Master at or below 50 for distortion-free playback.
- Verification: Live tests before and after the hardware change: sink 100%
  was quiet but clean, the hardware Master raised to 87 with software lowered
  to 41% (−23.23 dB) preserved loudness and stayed clean, and the user then
  reported Master 60 with Spotify 70 sounding clean. Offline:
  `python3 -m unittest tests.test_volmix tests.test_dual_jack_audio` passed 37
  tests, `python3 -m pytest tests/test_i3blocks_volume.py` passed 7 tests and
  18 subtests, and `py_compile`/`bash -n` passed. Installed copies matched the
  sources after `chezmoi apply` and the scoped i3blocks install; live
  `amixer -c 3 sget Master` read `87 [100%] [0.00dB]`.
- Limitations: The 300% ceiling is unchanged, so software gain above unity
  can still clip loud material; the fix moves loudness to hardware rather than
  adding a limiter. No limiter or compressor plugin was available. Only the
  ALC897 dual-output path was covered; other sinks and USB or HDMI outputs
  keep their own gain structure. The clean-at-60 report came from the user,
  not a measured level, and `spotify_cable.monitor` was silent whenever the
  peak measurement was attempted.
