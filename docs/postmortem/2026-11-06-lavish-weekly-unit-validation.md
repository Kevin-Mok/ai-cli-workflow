# Weekly Lavish unit validation needs host access

Finish validation from a normal user terminal before enabling the weekly timer. Repository tests and calendar checks run without installing packages or changing the live user manager.

- Symptom: systemd-analyze --user verify reported Failed to bind private socket: Operation not permitted and Failed to connect to system bus: Operation not permitted.
- Impact: live unit-manager verification cannot be established in this side conversation. No timer, package update or user-manager reload was performed.
- Evidence: focused tests pass using fake processes/CLI/systemctl; systemd-analyze calendar parsed Sunday05:00 and returned the next two Sundays. The source --check initially checked file/CLI availability only; it now also validates units before activation on the host.
- Lookup: searched systemd Failed to bind private socket Operation not permitted. references/execution-environments.md#ext-sandbox-loopback applies to restricted socket access. Its permission workaround is not authorized by the side-conversation scope, so no escalation or host change was attempted.
- Root cause: restricted execution cannot bind/connect the sockets used by systemd validation. This is not evidence that the source units are invalid.
- Resolution/status: source setup fails closed if unit validation fails and installs nothing. Full validation and enablement remain pending the user's explicit host setup command. Running updater --check inside an isolated PID namespace also cannot prove host idleness; use the host terminal/user service.
- Follow-up: run setup-lavish-update-timer --check --details, then --enable in the normal user terminal. No broad refresh-config operation is appropriate while the parent has unrelated staged/config work.
- Learning: no new reusable remedy; existing sandbox/socket guidance already covers this boundary. The new helper preserves the boundary instead of bypassing it.

- Final timeout hardening: service uses control-group cleanup and a15s stop timeout. Updater signals its own group after timeout, including remaining descendants. The timeout fixture initially exhausted its wait() mock after the extra cached reap; corrected the mock to model repeated real Popen.wait calls. Final eight checks pass; no real process was signalled.
