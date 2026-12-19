# Jarvis mention chat cannot see Discord images

## Symptom and impact

- In channel `1582846931049128007` on 2026-12-18, `heleners` posted image
  message `1583630849809850588` (`PXL_20261218_214754754.jpg`).
- The owner replied with message `1583630920974336194`
  containing `<@1482028325307154464> can u see this img` and a Discord reply
  reference to `1583630849809850588`.
- Jarvis replied: `No image has come through on my end, sir—just text.`
- Channel policy resolves to `["remind", "chat"]`; mention chat handles the
  message and never inspected attachments or referenced-message images.

## Lookup before remediation

- Query: `Jarvis image attachment chat no image came through`.
- Matches: reviewed results included
  `local-jarvis-bridge-restart-drops-queued-prompts` (not applicable: bridge
  was active and replied) and unrelated entries. No reviewed finding covered
  mention chat attachment handling.
- Applicability decision: no prior remedy applied; use a fresh reproducer
  against the chat handler and prompt/argv construction.

## Evidence (2026-12-18, live)

- Discord REST message `1583630920974336194` has empty `attachments`,
  `message_reference.message_id = 1583630849809850588`, and
  `referenced_message.attachments[0] = image/jpeg PXL_20261218_214754754.jpg`.
- `chat.ts` built `replyPrompt` from `msg.content` only and `chatArgv` had no
  `--file` option, so neither direct nor referenced images reached 1214.
- Local `opencode run --standalone ... --file /tmp/opencode/banana.png -m
  opencode-go/deepseek-v4.1-flash#low` returned `BANANA`, proving the model
  path can digest images when passed as a file.

## Cause

Jarvis mention chat only serialized `msg.content` into the model prompt. The
Chat handler never resolved `msg.referencedMessage`, never selected image
attachments from either the trigger message or its reference, and `chatArgv`
never passed `--file` to OpenCode. The model therefore received no visual
input and correctly reported that no image came through.

## Remedy

- Added `collectImageAttachments` to accept image attachments from the
  triggering message and its referenced message (content type `image/*` or
  image extension for missing/octet-stream content type), capped at 4 images
  per turn with a 10 MiB per-image cap.
- The handler resolves `referencedMessage` (with `fetchReference` or channel
  message fetch fallback), downloads accepted images into a private transient
  `stateDir/chat-images-<random>/` directory (0700 dir, 0600 files), and passes
  them only to the reply call as repeated `--file <path>` arguments.
- The reply prompt lists attached filenames and whether each came from this
  message or the referenced message, framed as untrusted Discord content. The
  memory extraction call receives no files and stays text-only.
- Failed, empty, or oversized downloads are logged and skipped while the reply
  still runs; the transient directory is removed in a `finally` block after
  the reply call.
- Updated tests, contract, mention-chat docs, smoke-test row 71, and plan.

## Verification

- RED: unit tests failed to import `collectImageAttachments`; the e2e image
  reply test returned the old no-image reply before implementation.
- GREEN: `cd dot_local/share/jarvis && bun test` -> 199 pass, 1 skip, 0 fail
  (881 expectations across 10 files), including direct/referenced downloads,
  file bytes/mode 0600, `--file` argv isolation, extraction text-only, failure
  skipping, and temp-directory cleanup.
- Live model: OpenCode `--file /tmp/opencode/testimg.jpg` with ds-1214 low
  described the six festive mugs photo in one sentence.
- Deployment: `refresh-config` completed, `jarvis restart` left
  `jarvis-bridge.service` active with `jarvis bridge online`, and deployed
  `chat.ts` matched the repository source byte-for-byte.
- Runtime probe: using the deployed `~/.local/share/jarvis/chat.ts` with the
  real Discord REST message `1583630849809850588` attachment, real download,
  and real ds-1214 OpenCode reply call returned a detailed description of the
  festive mugs image, handled=true, and no leftover `chat-images-*` directory.

## Follow-up live failure (2026-12-18 19:00 EST)

- After the initial fix deployed, a direct image message in the same chat
  channel (`can u see this`, 7.4 MiB PNG) still received a no-image reply, and
  an earlier referenced-image message also still received a text-only reply.
- Cause: live discord.js `Message` and referenced-message values expose
  `attachments` as a `Collection` (a `Map` subclass), not an array. The initial
  `attachmentsFrom` rejected non-array inputs, so production collected zero
  images while array-based unit/e2e fixtures and a REST-JSON runtime probe
  passed.
- Fix: `attachmentsFrom` now iterates arrays, `Collection`/`Map.values()`-
  style values, or other iterables before filtering images. Added a RED unit
  test using discord.js `Collection` and a direct-image e2e test with a
  `Collection` attachment.
- Verification: full `bun test` -> 201 pass, 1 skip, 0 fail (894 expectations
  across 10 files); deployed `chat.ts` matched the repo byte-for-byte after
  `refresh-config` and bridge restart; a runtime probe using the deployed
  handler, real Discord direct-image message `1583635025604124706` wrapped as
  a discord.js `Collection`, and a real ds-1214 OpenCode reply call described
  the mugs image, returned `handled=true`, and left no `chat-images-*`
  directory.

## Remaining limits

- The original owner message was not re-posted in Discord during verification;
  the runtime probe exercised the deployed chat handler, Discord download, and
  real model call without sending a new Discord message.
- Pre-fix messages are not backfilled; failed or oversized images are skipped
  with only a journal error and the reply proceeds without them.
- Direct/reference image support is scoped to mention chat; task-agent and
  other bridge paths are unchanged.
