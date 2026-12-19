# Jarvis mention chat image attachments

## Scope

Fix Jarvis mention chat so an image attached to the message or to the Discord
message it replies to is downloaded into a private temporary directory and
passed to the 1214 OpenCode reply turn with `--file`. The memory extraction
turn stays text-only. Task/agent turns in other channels are out of scope.

## Assumptions

- The reported message is Discord message `1583630849809850588` from
  `heleners` with image `PXL_20261218_214754754.jpg`, referenced by owner
  message `1583630920974336194` in channel `1582846931049128007`
  (`capabilities: ["remind", "chat"]`).
- OpenCode `opencode run --file <path>` with
  `opencode-go/deepseek-v4.1-flash#low` accepts images and answers about them
  (verified with a local BANANA test image).
- Attachment download and file handling stay under `JARVIS_STATE_DIR` with
  private modes and cleanup after the reply call.

## Steps

- [x] Add RED unit/e2e tests for `chatArgv` files, prompt image metadata,
  direct and referenced image download, non-image filtering, limits, failure
  handling, and cleanup.
- [x] Implement attachment collection, download to temp files, prompt
  metadata, and `--file` argv in `dot_local/share/jarvis/chat.ts`.
- [x] Update contract and mention-chat docs plus smoke-test row.
- [x] Run focused and full Bun suites plus live 1214 image digest check.
- [x] Record live incident postmortem and postmortem-memory learning update.
- [x] Deploy with `refresh-config` and restart the bridge; verify live state.

## Verification evidence

- RED: `chat.test.ts` failed to import `collectImageAttachments`; e2e returned
  the old no-image reply before implementation.
- GREEN: `cd dot_local/share/jarvis && bun test` -> 199 pass, 1 skip, 0 fail
  (881 expectations across 10 files).
- Live model: OpenCode `--file /tmp/opencode/testimg.jpg` with ds-1214 low
  described the six mugs and drinks image in one sentence.
- Postmortem-memory: `postmortem_memory.py check --postmortem
  docs/postmortem/2026-12-18-jarvis-chat-image-attachments.md` returned no
  errors, missing sources, or unregistered aliases (360 findings).
- Deploy: `refresh-config` completed, `jarvis restart` left
  `jarvis-bridge.service` active with `jarvis bridge online`, deployed
  `~/.local/share/jarvis/chat.ts` matched the repo byte-for-byte.
- Runtime probe: deployed `chat.ts` with the real Discord image attachment and
  real ds-1214 OpenCode call described the image, `handled=true`, and left no
  `chat-images-*` directory.

## Risks

- Discord CDN URLs can expire; images are downloaded at turn time.
- Oversized or failed downloads are skipped and logged; reply proceeds without
  that image rather than crashing the turn.

## Follow-up: discord.js Collection attachments

- [x] Reproduce missing direct/referenced images after initial deploy and trace
  to `attachmentsFrom` rejecting discord.js `Collection`.
- [x] Add RED unit test with discord.js `Collection` and direct-image e2e test;
  accept arrays, `Collection`/`values()` objects, and other iterables.
- [x] Run full `bun test` (201 pass, 1 skip, 0 fail), deploy with
  `refresh-config` + `jarvis restart`, and verify deployed source matches.
- [x] Runtime probe with deployed handler, real direct-image Discord message
  wrapped as a discord.js `Collection`, and real ds-1214 call returned image
  description with `handled=true` and no leftover temp directory.
