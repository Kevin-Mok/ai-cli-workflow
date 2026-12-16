Kevin, run these from `/home/kevin/coding/firstmate/.worktrees/2026-12-09-discord-sender-labels`. No sudo is needed.

bash tests/fm-discord-bridge.test.sh ConfigTest MirrorTest GatewayTest CursorTest

**Expected**

```text
15 tests passed, exit 0
```

bash tests/fm-discord-bridge.test.sh -v RolloverTest

**Expected**

```text
3 tests run, 2 passed, 1 failed, exit 1
FAIL: test_session_b_sends_no_private_prompt_or_kevin_attribution
```

bash tests/fm-discord-bridge.test.sh -v RolloverTest.test_old_journal_refuses_session_b RolloverTest.test_session_b_status_is_sent_once_across_journal_reopen

**Expected**

```text
2 tests passed, exit 0
```

**Verified.** The baseline passed 15 of 15 before and after the edit. The rollover run captured two fake send attempts. The first contained Charlie’s synthetic private prompt labeled `You (Codex)`. The second contained the safe Firstmate status. Session B refused session A’s journal. With a fresh journal, the safe status appeared once, and reopening the journal produced no duplicate or replay. Syntax and diff checks passed. The fresh local quota reading showed 100% weekly remaining.

**Use.** The rollover suite exercises `bridge.mirror` with two synthetic session IDs, a fake Discord sender, and owner-only temporary journals. Native context recovery and live Discord were outside the test. The runner output supplied no handoff path, so I saved the [private handoff](/tmp/firstmate-rollover-handoff-ujlzfq7r/handoff.md) in an owner-only fallback location.

**Implemented.** I added three cases to the [existing bridge test script](/home/kevin/coding/firstmate/.worktrees/2026-12-09-discord-sender-labels/tests/fm-discord-bridge.test.sh:330). The worktree started clean and contains one uncommitted test-file edit. No worker was needed.