# Gmail parser worker evidence

Local Gmail captures are parsed without account or network access. Independent caller-owned verification provenance is required; headers and bodies cannot authenticate themselves.

- Own native rollout: 01a1b316-b6c0-7450-913e-5f6f90164ea2, effective gpt-6.1-sol / xhigh. Configured service_tier fast; effective server priority is not independently exposed.
- Initial git status: pre-existing untracked docs/postmortem/2026-11-06-validation-review-agent-exit.md only. Owned files: src/core/gmail-linkedin.ts and tests/gmail-linkedin.test.ts. No staging or commits.
- 23:00:29Z defining RED: 7 parser cases failed collection because the new module did not exist.
- 23:01:40Z focused GREEN: 7/7 parser tests.
- 23:02Z shared build unavailable: concurrent sibling tests reference not-yet-created dispatch module and pending reviewContext API. No Gmail implementation diagnostic.
- 23:02Z unexpected test-authoring error: guessed store.listIngestEvents, which is not public. Lookup query "missing API method TypeScript parallel worktree build in-progress tests" found ext-optional-path-discovery; applicable lesson is inspect observed public APIs before probing. Correcting assertion to getLead source fields. This did not affect production behavior.
- 23:02Z new depth-limit RED is intentional: raw MIME recursive parsing lacked a pre-parse nesting bound.
- Earlier read batch referenced absent optional root AGENTS.md and exited 1; supplied canonical instructions apply. No remediation or repo change was needed.

## Stable handoff

- Export: parseTrustedGmailLinkedIn(input: unknown, trustedContext: TrustedGmailContext | undefined): GmailLinkedInResult.
- TrustedGmailContext: { verifier: "local-gmail", messageId: string, sender: string, authenticated: true, evidenceId: string, payloadSha256: string }. Digest is sha256(JSON.stringify(input)). The caller must obtain this independently from trusted local sender-auth verification, never from the message itself.
- Parsed: { status: "parsed", email: EmailFixture, jobCount: number }. Feed email to existing ingestLinkedInEmail with verifiedHandoff true only after this success.
- Held: { status: "held", messageId?: string, reasons: string[] }. Persist as review hold; do not ingest or deliver.
- Supported: Gmail API full JSON payload, nested multipart, base64url UTF-8 text/plain; raw RFC822 MIME, folded headers, UTF-8 encoded subject, multipart, base64 / quoted-printable / 7bit / 8bit; labeled HTML with HTTPS LinkedIn posting href; /comm/jobs/view canonicalization; stable original Gmail ID and sourceItemKey ordering.
- Bounds: 2 MB serialized capture, 200 KB decoded body, 12 nested MIME levels, 100 child parts per multipart and 100 normalized jobs. Attachments are ignored. Ambiguous sender, digest mismatch, unknown/duplicate normalized fields, unsafe links, missing title/company/location or posting URL, invalid encoding, unsupported layout/charset all hold.
- Explicit limits: this is not a general HTML email layout inference engine. Unlabeled real LinkedIn cards hold instead of inventing company/title/location. No Gmail SDK, OAuth, PubSub, Gmail account calls, external requests, browser scraping or model calls. Public test content is synthetic only. Gmail internalDate is required; email Date is not a receipt-time substitute.
- Fresh focused parser suite: pnpm exec vitest run tests/gmail-linkedin.test.ts => 9/9 passed, exit 0.
- Related regression: pnpm exec vitest run tests/gmail-linkedin.test.ts tests/linkedin-route.test.ts => 21/21 passed, exit 0 (23:02:49Z).
- Focused strict TypeScript: pnpm exec tsc --noEmit --strict --target ES2022 --module NodeNext --moduleResolution NodeNext --esModuleInterop --skipLibCheck src/core/gmail-linkedin.ts tests/gmail-linkedin.test.ts => exit 0.
- No further broad build retries; root owns full integration verification. No staged files, commits or shared infrastructure changes. Repo docs/CLI/store integration belongs to root.
