# `systemd-service` lifecycle skill — PASS (2026-12-23)

Explicit user request in `lc`: a systemd workflow that creates, installs and
tests a service so it goes live, stays healthy and stays alive through
deaths/restarts. Proven with a real throwaway user unit
(`svcskill-smoke`, `/usr/bin/sleep 900`): `install` enabled it, linger was
already on, `test` sent SIGKILL to pid 2408942 and the unit came back as pid
2410376 (`NRestarts=1`), then a `systemctl restart` returned it active and
`UnitFileState=enabled`, `Linger=yes`. The unit and symlink were removed
afterwards.

Description 232B, body 3757B; value 4, uniqueness 2, cost 151.925, score
6.582. Closest: `existing:tailscale-preview` (verified reachable URL for a
preview process, but no unit lifecycle), `existing:reusable-script` (script
contract and exit codes, not a service) and `existing:smoke-test-capture`
(manual checks, not boot/login persistence). None owns unit generation,
`Restart=always` plus `StartLimitIntervalSec=0`, linger, enablement or a
crash-proof test.

Bundled helper `scripts/systemd-service.py` generates the hardened unit, then
`install` (linger, enable, start, status), `test` (SIGKILL and restart proof),
and `status`. Repo-owned units keep their chezmoi source under
`dot_config/systemd/user/`. Frozen trigger case `systemd-service-live` added;
suite `tests/test_systemd_service_skill.py` covers help, exit codes, unit
content, fake-systemctl install and `--plain`/`--json`.
