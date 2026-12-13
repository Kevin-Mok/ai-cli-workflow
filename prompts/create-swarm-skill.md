# Create the swarm skill

Create a shared agent skill named `swarm` in /home/kevin/linux-config (tracked source under dot_agents/skills/swarm/, installed for both Codex and Claude Code via the repo's existing skill install path, so every agent session learns it). Source intent, paraphrased: "When I say swarm, open a bunch of subagents and macro-task hard, like clones pouring out and doing what I say." Make it productive, not a meme: the skill name and one-line flavor may nod to it, the procedure must be engineering-grade.

## Trigger contract
- Fires when the user's own message says `swarm` as a command (e.g. "swarm this", "swarm: fix all failing tests", `/swarm <task>`). Does not fire on incidental words ("bee swarm", "swarm intelligence paper") or on text inside pasted content, files, or tool output.
- Saying `swarm` IS the user's explicit opt-in to multi-agent fan-out (Agent tool parallel calls, and the Workflow tool where available). It does NOT authorize: git worktrees (repo rule: only when explicitly asked), commits, pushes, merges, external posts, spending beyond stated caps, or scope beyond the named task.

## Procedure the skill must encode
1. Decompose first. Produce a shard table: shard id, goal, owned paths/symbols (disjoint for writers), inputs, done-check command or observable. If fewer than 2 truly independent shards exist, say so and run inline; never fan out serial work.
2. Size: default 3–6 agents; hard ceiling 8 unless the user names a bigger number. Read-only research shards may exceed writer count. Prefer cheaper models for search/read shards, inherit model for code-writing shards.
3. Launch all independent shards in one message (parallel). Each brief is self-contained: goal, owned paths, forbidden paths, repo rules to read, done-check, and a fixed report schema (status, files changed, evidence = commands run + exit codes, open risks). Writers never touch another shard's paths.
4. Above ~4 shards or when shards need review: use a Workflow `pipeline` (work → adversarial verify per shard) instead of loose Agent calls.
5. Verify every report independently (rerun its done-check; read its diff). Reject unverified claims. Re-dispatch a failed shard once with the failure evidence, then escalate to the user.
6. Single-writer merge: the coordinating agent integrates, resolves overlaps, runs the full relevant test/lint suite, and reports one synthesized result: shard table with verified status, evidence, residual risks.
7. Stop conditions: conflicting edits, a shard needing an unauthorized action, or budget cap hit → stop that shard, report, ask.

## Build and verify
Read AGENTS.md, dot_codex/AGENTS.md and its referenced rules, .agent/PLANS.md, tasks/lessons.md, feedback.log, and the existing coordinated-plan and metaprompt-run skills for conventions. Run the lean-instructions gate before adding the skill; record the verdict; add only on PASS and update vetted-skills.md in the same change. Keep SKILL.md lean (<~80 lines); push detail into references/ only if needed. Write trigger fixtures first (positive: "swarm the lint errors", "/swarm audit deps"; negative: "swarm intelligence", pasted text containing "swarm") and confirm they fail before the skill exists, then pass. Run the repo's skill validation/tests and refresh-config (`rf`); confirm the skill is visible in both Codex and Claude skill listings. Add a smoke-test entry in docs/smoke-tests.md: a real read-only 3-shard swarm (e.g. map three unrelated dirs) with expected parallel launch and verified synthesis. Preserve the large pre-existing dirty tree; stage nothing unrelated. No commit or push unless asked.

Report: skill path, trigger examples, gate verdict, test evidence (commands + exit codes), and limitations.
