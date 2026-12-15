# Volume block jack toggle and `volmix` mixer

Middle-click on the volume block switches rear speakers and front headphones.
Super+V opens a per-application terminal mixer instead of `alsamixer`.

## Decisions

- Mute ALSA `Front` or `Surround`; leave PipeWire routing alone.
- Custom curses TUI: wiremix, pulsemixer and pipemixer document no recent-apps list.
- No daemon: history and queued volumes update only while the mixer is open.

## Progress

- [x] Tests written and seen failing, then passing.
- [x] Helper, block, mixer, i3 binding and docs.
- [ ] Listening check at each jack.

Milestone: feat(audio): toggle jacks from the bar and add volmix mixer
