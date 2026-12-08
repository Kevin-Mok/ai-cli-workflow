# ALC897 analog playback and desktop audio probes

The user reported no sound from either analog output and intermittent silence from the speaker when it previously used the front jack. The user later heard the two-jack test steadily and confirmed Disney+ audio at the rear. The historical intermittent silence remains unresolved.

The initial sandbox probes could not connect to PipeWire or enumerate ALSA devices. A scoped host probe recovered access and found the ALC897, the active four-channel PipeWire output, and both Spotify loopback pairs. The mute finding from the lookup `PipeWire silent front headphone rear line out dual jack` did not apply. Master, both output pairs and the PipeWire sink were unmuted. The established November desktop-access workaround applied.

A PulseAudio-compatible monitor probe showed only zeros, so it was inconclusive. Native PipeWire monitor links showed a known signal on AUX0/AUX1 and AUX2/AUX3 during the respective portions of a test, bypassing the PulseAudio-compatible recording path. An ALSA control listing detected the rear plug and did not detect a front plug at the time of the snapshot. Read the controls by numeric ID when a name-only query fails. The audio journal held three earlier converter buffer warnings and recorded no new messages during the short stereo probes.

Direct stereo reproduced a missing rear pair in the native monitor. A separate stereo default sink with explicit front and rear loopbacks restored all four channels in 110 consecutive 100 ms windows after reloading the drop-in. Chrome remained unmuted and sent Disney+ to that sink. The new sink initially added −17 dB of attenuation. After removing both software attenuations (−17 dB and −8.92 dB) and raising hardware Master from −23.25 dB to −15 dB, the user confirmed the rear played the film. Front movie audibility remains unverified.

During a brief active Chrome sample the analog count held at 25 and Chrome's error count rose from 17 to 19. Neither new loopback accumulated an error. This establishes a browser-stream error during observation but does not identify the trigger or tie it to the historical front-jack dropout. Stop active troubleshooting per user request. The hardware-specific drop-in and rollback details are saved with the plan.

The monitor runner initially blocked while waiting for a recorder with unread stdout. Closing the pipe before stopping the recorder and using bounded waits recovered the test. The check used signal levels and did not retain user audio.
