# Discord review connection handoff

Connect a previously authenticated Discord envelope to existing SQLite operator review actions. The caller verifies Discord provenance, supplies separate explicit authorization, and passes the original persisted thread and alert IDs. No remote service is called.

## Runtime evidence

- Own native thread: `01a1b316-d84b-76d0-9f40-2a401ecabd89`; session source identifies `/root/discord_review_connection`.
- Latest own native `turn_context`: model `gpt-6.1-sol`, effort `xhigh`.
- Local configuration: `service_tier=fast`, therefore `configuredFast=true`. Spawn requested priority; actual serving tier is not exposed in own native metadata, so it is not independently verified.

## Owned files and API

Only `src/discord/review-actions.ts` and `tests/discord-review-actions.test.ts` were changed by this worker. No stage, commit, worktree, account, gateway, network or model operation was performed. The initial status contained only the pre-existing untracked `docs/postmortem/2026-11-06-validation-review-agent-exit.md`.

Export: `handleJobReviewAction({store, interaction, authorization})`.

```json
{
  "interaction": {
    "id": "authenticated-interaction-id",
    "userId": "known-operator-id",
    "target": "discord:parent-channel-id",
    "channelId": "parent-channel-id",
    "threadId": "persisted-job-thread-id",
    "rootMessageId": "persisted-original-alert-id",
    "action": "apply-status",
    "status": "applied_manually",
    "manualApplicationConfirmed": true,
    "note": "Submitted myself in employer portal."
  },
  "authorization": {
    "verifiedHandoff": true,
    "expectedTarget": "discord:parent-channel-id",
    "allowedUserIds": ["known-operator-id"],
    "allowedChannelIds": ["parent-channel-id"],
    "allowedThreadIds": ["persisted-job-thread-id"]
  }
}
```

`channelId` means the authenticated parent channel, not the thread channel ID. Map it from trusted Discord metadata. Allowed actions: `approve`, `reject`, `note`, `apply-status`. Approval records `approved_for_manual_apply`; it does not approve eligibility or apply anywhere. Allowed apply statuses: `approved_for_manual_apply`, `applied_manually`, `needs_review`. Manual status requires the literal boolean attestation. Notes remain literal data.

Success: `{ok:true, action, leadId, reviewStatus}`. Denial: `{ok:false, code, message}`. Error codes: `unverified_handoff`, `invalid_authorization`, `invalid_interaction`, `unauthorized_user`, `unauthorized_target`, `unauthorized_channel`, `unauthorized_thread`, `target_channel_mismatch`, `invalid_action`, `invalid_note`, `invalid_status`, `manual_confirmation_required`, `unbound_thread`, `replayed_interaction`. SQLite/schema errors propagate to the existing CLI error boundary.

Resolve the lead only through one unique persisted delivered LinkedIn record for the exact target and thread, with matching original alert ID. Ignore any payload leadId/content. Root-owned `updateLeadReview` atomically persists status/note events with flattened trusted reviewContext, including manual attestation. A recorded interaction ID is denied on sequential replay, including after a fresh SQLite connection.

## Verified this turn

- All 35 defining checks failed against an inert export before implementation; see `discord-review-connection-red.log`.
- Fresh focused run: `pnpm exec vitest run tests/discord-review-actions.test.ts`: 35/35 passed, zero skipped; see `discord-review-connection-green.log`.
- Fresh `pnpm build`: exit 0, strict TypeScript passed.
- Fresh `git diff --check`: exit 0.
- Covered unauthorized/unknown identity, allowlists, forged root provenance, unknown and ambiguous persisted threads, pending receipts, cross-channel substitution, malformed inputs, malicious literal notes/action names, manual versus automatic statuses, explicit manual attestation, durable restart provenance, and restart replay suppression.
- Parent will run consolidated full suite/build after siblings finish. This worker did not run the full suite or the root CLI integration.

## Boundaries and integration

The separate `verifiedHandoff` configuration is a trusted caller assertion, not cryptographic proof. A JSON payload and a CLI flag cannot establish actual Discord authentication. Production signature/socket/message verification and a live consumer remain unwired; do not expose this handler directly to untrusted JSON or derive authorization from posting/message content. No Discord requests or application submissions occurred.

Sequential replay suppression is verified. Cross-process concurrent replay deduplication is not guaranteed because the read-before-write replay lookup is outside the store transaction; serialize this local operator seam if multiple consumers are introduced. Signature validation, live transport behavior, eligibility actions and automatic application remain outside this bounded module.

Root owns CLI/docs/shared types/SQLite changes, including the provenance transaction. Suggested related commit subject: `feat: connect authenticated Discord job review actions`.
