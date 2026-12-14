# Firstmate Discord bridge setup

Implement the approved vendored Claude Code Discord channel plugin for the single Claude Code Firstmate primary. Keep `firstmate-discord-bridge.service` disabled. Add deterministic reply correlation, owner approvals, fail-closed privacy filtering, and global flat-rate model caps. Verify with unit tests and the three-step live Discord test.

- [x] Read-only audit and Gemini review
- [x] Vendored plugin and durable idempotency
- [x] Approval hook, privacy filter, and skill
- [x] Global off-peak GLM cap and Linux launcher/docs
- [x] Unit tests and lint/type checks
- [x] Three-step live verification
- [x] Update docs/evidence and report outputs

Daily pre-night health check: `fm-discord-healthcheck.timer` enabled/active, OnCalendar `*-*-* 16:00:00 America/Toronto`, service runs `bin/fm-discord-healthcheck.py --notify`; healthy run at 14:55 EST printed healthy, wrote `state/discord-health.json` ok true, `--test-alert` sent direct bot-REST DM, manual systemd service exited 0. Claude primary left running in `firstmate:fm-primary` with fresh Gateway heartbeat. Old service remains disabled/inactive.

Live evidence (2026-12-14 America/Toronto): idle wake C1 -> reply 1582117735293526057 referencing 1582117707099410548; mid-turn steer D1/D2 same PID lock 1833657 -> only reply 1582117917925843035 referencing steer 1582117844659736622; privacy E1 blocked `.tex` then safe reply 1582118078920003717; approval E2 blocked systemctl, APPROVE 101619 updated ledger with no transcript wake, E3 consumed token once and returned inactive; idempotency E4 two reply calls sent one bot message 1582118483129409576; `state/.wake-queue` stayed 0 bytes and `state/discord-turn.active` cleared on Stop. Old service remained disabled/inactive.
