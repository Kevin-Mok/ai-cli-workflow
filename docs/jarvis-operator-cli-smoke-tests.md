# Jarvis operator CLI smoke tests

Run these terminal checks as `kevin` after `rf`. For live Discord message checks,
use [Jarvis Discord bridge smoke tests](jarvis-smoke-tests.md).

- Action: Run `/remind smoke timer 1m` (and `!remind smoke timer 1m` in a DM), then check `~/.local/state/jarvis/reminders.json` and the chat after the delay.
  Expected: Confirmation names the due local date/time; `reminders.json` is mode 0600; the due reminder posts to the same chat with the owner mention (guild) and is removed from the file.
- Action: Run `jarvis --help`, `jarvis doctor --plain`, and `jarvis doctor` in a terminal after `rf`.
  Expected: Help lists `doctor`, `test`, `logs`, `sessions`, `approvals`, and `ping`. Healthy doctor checks report every item `OK` with GET-only webhook checks and exit 0; default output has emoji and ANSI color only on a TTY (disabled by `NO_COLOR`), and all lines stay within 120 columns.
- Action: Run `jarvis sessions --plain`, `jarvis approvals --plain`, and `jarvis logs --plain`; then reset one throwaway chat with `jarvis sessions --reset <chat> --plain` only if a disposable session exists.
  Expected: Sessions and approvals tables match state JSON with pending/used/expired statuses; reset removes only that chat, writes mode 0600, and warns to restart an active bridge. Logs wrap `journalctl --user -u jarvis-bridge.service`.
- Action: Run `jarvis ping quota --plain`, then `jarvis test opencode --plain` (and `jarvis test claude --plain` when checking Claude).
  Expected: Ping posts a test line through the privacy-filtered webhook path. Test shows progress on stderr, two scoped-profile turns with session resume, an allowed project edit (probe file created), a denied `sudo` probe, and `PASS` with exit 0.
