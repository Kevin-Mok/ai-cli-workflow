# Native Codex adapter version unavailable

This records the dependency discovery blocker for the requested one-hour Ultra + Fast sprint. No installation or worker launch has occurred.

- Symptom: npm view pi-codex-native@0.2.1 returned E404, no matching version.
- Evidence: this Firstmate checkout documents Pi 0.85.1 with native adapter 0.2.1, but npm does not serve that adapter version. Pi 0.85.1 exists and requires Node >=22.19; local Node 23.6.0 is available.
- Impact: installation approval has been obtained, but the documented native bridge dependency cannot yet be resolved. No substitution of reasoning level, provider or transport is authorized.
- Lookup: canonical postmortem-memory searched npm E404 package version missing native adapter; results inspected separately.
- Current status: inspect the adapter test's authoritative installation discovery and current package/repository identity before choosing a compatible source.
- Root cause: unknown; package identity/version may differ from the old verification host.
- Next: locate the precise native App Server bridge used by the Firstmate adapter; validate its model catalog and Ultra/Fast support before install/launch.
- Learning registration: canonical /home/kevin/linux-config/dot_agents/skills/postmortem-memory/ is outside writable roots; installed sources remain untouched.

## Updated evidence and safe continuation

Independent primary-docs lookup did not identify the original App Server bridge. The similarly named npm package belongs to luan/agents, requires Pi >=1.0, registers openai-codex and uses Responses directly; it is not a safe substitute for codex-native. Approved Pi 0.85.1 was installed task-locally (132 packages, exit 0); no global packages changed. OpenClaw no-mistakes init and doctor passed. The actual sprint remains queued.

A local-only Firstmate worker codex-ultra-launch is preparing a narrow, tested standard-launcher compatibility patch for the already-installed native Codex catalog's gpt-6.1-sol Ultra support. That worker is verified processing at xhigh/Fast; it is prerequisite repair, not the requested Ultra sprint. No merge/upstream publication is authorized.

An exploratory rg command included a nonexistent tests/fm-harness.test.sh path; no remedy was inferred from that missing optional path. Existing tests/fm-spawn-dispatch-profile.test.sh contains the relevant executable launch regressions.

The watcher hook denied an FM_HOME-prefixed checkpoint as nested. The supported unprefixed bin/fm-watch-checkpoint.sh --seconds 180 is the safe continuation; no hook bypass or lock removal is attempted.

## Runtime result

The standard frozen local launcher now spawned the actual integration worker successfully at exact window firstmate-drawing-night-2026-11-05:fm-job-search-1h-sprint in OpenClaw slot 2. Native pane observation shows GPT-6.1-Sol ultra Fast and active processing. Sprint window is persisted in ../../sprint-window.json, 2026-11-06 17:32:29 to 18:32:29 America/Toronto. Priority is LinkedIn alert email -> Discord, with replay/retry verification; no live delivery was exercised during preparation. The failed agent-free @62 shell and its old slot/lease were preserved and recorded in ../../retained-failed-launch.json; no raw Enter, force, merge or upstream Firstmate publication occurred. Central learning registration remains pending outside writable roots; this observation establishes launch recovery, not completed integration.
