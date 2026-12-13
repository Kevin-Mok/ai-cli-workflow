# Daily Matt Pocock plugin updates

Deliver one installer that schedules daily marketplace refresh and plugin installation. Validate it without changing live plugins or enabling a host timer.

## Scope and decisions

Use one Python standard-library script with --check, --enable, --disable, and --update. Embed the two systemd user units; capture the current Codex/Node PATH during installation. Schedule 09:00 local plus up to 15 minutes jitter; Persistent=true catches missed runs after login. Only mattpocock is updated. Retain logs in the journal, print elapsed progress, and stop on failed refresh. Preserve pre-existing dirty README, smoke tests, feedback and all other unrelated work. User requested a script to install, so do not activate it here.

## Checklist

- [x] Inspect existing timer conventions and capture dirty state.
- [x] Verify real Codex reinstall installs newer content in an isolated home.
- [x] Observe installer tests RED, implement, then verify GREEN.
- [x] Document installation, status, rollback and cache-edit risk.
- [x] Record final evidence and review.

## Verification

Run python3 -m unittest discover -s tests -p test_mattpocock_update_timer.py. Test actual script with disposable HOME and fake systemctl/codex to prove file installation, idempotence, collision refusal, disable, refresh-before-install, failure propagation and plain output. Validate generated units using systemd-analyze verify. Run installer --check against the real CLI without modifying timers. Real CLI probe uses /tmp/probe-codex-plugin.py and passed 1.0.0 -> 1.0.1 with changed skill content. First probe failed because its Codex home did not exist; see related postmortem.

## Risks and rollback

Network failures retry on the next daily activation. Fnm/Node path upgrades require rerunning installer. Cache-only skill edits may be replaced; this scheduler does not patch plugins. Global handoff preference migration remains outside this installer. Disable with --disable; installed units remain. No sudo, package changes, Firstmate operations or live plugin update during verification. No commit/push requested.

## Progress and review

Implemented one installer script. RED: 4 tests failed as expected because installer was missing. GREEN: 4 installer tests passed; independent tests agent also passed all 8 nearby Lavish tests. Real installer --check passed, including systemd-analyze --user verify. README command row and grouped smoke checks added without replacing pre-existing work. No tracked runtime configuration changed, so refresh-config was not required; installer is the explicit activation step. No commit/push or live activation performed. Refresh marketplace and install are distinct operations. Avoid destructive remove/reinstall; use supported add. A service cannot overlap itself. Installer refuses foreign unit contents before writing. Full host scheduling and network update remain manual verification after enable.
