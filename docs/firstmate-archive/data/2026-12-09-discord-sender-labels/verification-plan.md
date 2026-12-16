# Verify deliberate Discord summaries

Use only the checked-out synthetic tests. Verify that deliberate short Firstmate updates and authenticated owner replies are correctly labeled, private steering is silent, replay sends nothing twice, and uncertain sends retain their receipts.

Run `bash tests/fm-discord-bridge.test.sh` and `bash bin/fm-lint.sh`. Inspect the documentation and bounded fixtures. Use no live Discord ingress, real routing journal, uploads, credentials, extra agents, applications or employer contacts. Leave the running service and all other repositories alone. Preserve the submitted feature head and surface findings for Firstmate to review. Keep attachments and private records local. The authorized target is this exact feature on private Kevin-Mok/firstmate. No merge or default-branch push.
