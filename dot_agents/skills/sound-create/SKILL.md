---
name: sound-create
description: Use when composing original beats, scoring animation or rendering MIDI and sound effects with blood-sound.
---
# Sound Create

Use [blood-sound](https://github.com/anomalyco/blood-sound) offline. Match Blood to workspace.blood. Set BLOOD_BIN to that executable and prepend its directory to PATH for child builds. Run from the checkout with absolute media paths.

- For beat grids, write original MIDI with a tempo event and percussion on channel 10. Use `scripts/sounds render-midi INPUT.mid OUTPUT.wav --sr 48000 --beat-map MAP.json`.
- For timed hits, use `scripts/sounds render-cues CUES.json OUTPUT.wav --sync-out MAP.json`. Check the checkout's skills/blood-sound for current cue fields and kit choices.

Cut loops to round(sampleRate × beats × 60 / BPM) frames. Check decoded output for padding, clipping and seam clicks. Anchor a visible pose to an accent and check it again after two loops. Drive motion from audio time, seeking late loads to the current phase. Keep a silent clock for unavailable audio.
