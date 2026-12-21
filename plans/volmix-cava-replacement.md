# Volmix ordering and system Cava replacement

## Summary

Keep Master pinned to the left of `volmix`. Application columns order by what
is playing first (newest playback first), then inactive apps by recency, with
no fixed app pins. Replace
the broken distro `cava` 0.7.4 TUI, which segfaults on this
PipeWire/PulseAudio host, with a Python `cava` command in `~/.local/bin` that
reads the default sink monitor with `parec`, computes an FFT spectrum, and draws
a cava-style colored terminal visualizer.

## Decisions

- `volmix` pins Master first, then orders apps by playing state and
  playback-recency; fixed pins for Chrome, Spotify, and mpv were removed so
  apps track playback start time only on transitions and sort most recently
  started playing first.
- New script `dot_local/bin/executable_cava` installs as `~/.local/bin/cava`,
  which shadows `/usr/bin/cava` and makes `cv` (`cava`) work.
- Use system `parec` + `pactl` + Python `numpy`; no external cava process.
- Support `--plain`, `--source`, `--bars`, `--framerate`, `--sensitivity`,
  `-p/--config` basic INI parsing, and keyboard controls q/up/down/left/right.
- Keep `cava` stdout a live curses TUI; render partial eighth-block tops with a
  green-to-yellow-to-red vertical gradient.

## Checklist

- [x] Add failing tests for volmix playing-order and cava spectrum/render/source logic.
- [x] Implement volmix ordering and `dot_local/bin/executable_cava`.
- [x] Update docs, smoke tests, i3 binding comment, and apply via `refresh-config`.
- [x] Run focused tests, compile checks, live PTY smoke run, and clean diff review.

## Verification

- `python3 -m unittest tests.test_volmix tests.test_cava` — 33 tests passed.
- `python3 scripts/executable_volmix --list --plain` — Master, then playing apps newest-first, then inactive apps by recency.
- `python3 -m py_compile dot_local/bin/executable_cava scripts/executable_volmix` — passed.
- `timeout 5 bash -c "printf 'q' | script -qec 'dot_local/bin/executable_cava --plain' /tmp/opencode/cava-pty.log"` — exit 0 after rendering and quitting.
- Installed `~/.local/bin/cava` matches `dot_local/bin/executable_cava`, and the default sink monitor is discoverable via `pactl`/`parec`.

## Progress

Complete. Milestone `feat(audio): pin Chrome Spotify and mpv order in volmix`.
Follow-up removed fixed app pins so playing/newest-recency order controls app columns.
