# Weekly Lavish updates

Use the setup script to validate and enable a weekly user timer. The timer checks that Lavish is idle, runs its built-in updater, and records progress/results in your systemd journal. No model session or E2E test is started automatically.

## Enable from your normal host terminal

Keep this checkout at `~/linux-config`. You need working `lavish-axi`, Node/npm, and a systemd user session. No sudo is needed. These commands install only the Lavish timer/service and their Node PATH drop-in; they do not apply other dotfiles.

/home/kevin/linux-config/scripts/executable_setup-lavish-update-timer --check

/home/kevin/linux-config/scripts/executable_setup-lavish-update-timer --enable

The helper validates the units before writing anything. Unknown existing files or symlinks are preserved and reported as conflicts. A generated drop-in captures the currently active Lavish binary directory, so the service uses the corresponding Node/npm installation even when fnm's default version has no Lavish package.

## Schedule and idle behavior

- Sundays at 05:00 local time, with up to 30 minutes randomized delay.
- A missed scheduled run is caught up when your user manager next starts, normally at login.
- Any same-user Lavish CLI/server/poll process defers the update, regardless of port. This deliberately protects browser-only reviews too; stale stored open-session records alone do not block it.
- A skipped run waits until the next scheduled attempt. When idle, you can request an earlier retry with the service command below.
- Unknown process-inspection failures fail closed. Updates have a ten-minute limit and print elapsed progress every five seconds while waiting.

Run the helper on the host, not inside an isolated PID namespace: a sandbox cannot reliably inspect host processes. Idle is checked before installation; avoid starting a new review during the brief update. The script never stops a review or restarts the Lavish server.

## Inspect and retry

systemctl --user list-timers --all lavish-update.timer

journalctl --user -u lavish-update.service -n 30 --no-pager

The journal contains concise start/progress/defer/success/failure messages. For upstream package-manager diagnostics, run the update helper with `--details` from an idle host terminal. `--plain` gives ASCII output; `--check` checks CLI availability and idle state without installing or contacting npm.

/home/kevin/linux-config/scripts/executable_update-lavish --check

The following command can perform a real package update if Lavish is idle:

systemctl --user start lavish-update.service

After a version update, the existing `scripts/executable_lavish-connection-test` can be run manually to validate the new release. It is not part of the weekly timer because it spends a Codex session.

## Disable and maintenance

/home/kevin/linux-config/scripts/executable_setup-lavish-update-timer --disable

This stops future timer activations and leaves installed files in place. An already-running package update may finish. If you remove or change the Node installation, review the captured `lavish-update.service.d/10-node-path.conf` and rerun setup from the terminal with the desired CLI. Differing files are never silently overwritten.

## Validation limits

Focused tests use fake processes, a fake CLI, and a fake systemctl. The Sunday calendar was validated locally. This side conversation did not install packages, install/enable user units, reload the user manager, or run refresh-config. Full `systemd-analyze --user verify` needs host socket/bus access unavailable here; the setup command performs that verification on the host before activation.
