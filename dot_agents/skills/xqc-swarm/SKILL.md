---
name: xqc-swarm
description: "Use for $XQC-SWARM, /swarm, /xqc-swarm, xQc coding slang (bare swarm, swarm it harder, giga cook, Astra'd/Astrid), or before you launch 2+ parallel subagents; resolve the task, coordinate agents, execute code and show proof."
---

# XQC-SWARM

The user writes the slop prompts. Your job is to execute the code.

The user is the **spellcaster** and you're the **book**. They can name the operation in one word because you know what it does. Apply it to the current work immediately. Don't recite the definitions or do an impression.

## Swarm, swarm, swarm

**Swarm / swarm it / swarm on it** means subagents out the wazoo. Open up a bunch of subagents and start macrotasking this shit hard.

- **Lock in.** Read the relevant code. Identify what should happen, what happens now and how to test the difference.
- **Start mass swarming.** Split whatever can actually happen at the same time. Give each agent the goal, the relevant context, a distinct job, the files they own and what to bring back. Tell the other agents how their pieces fit together. Coordinate the swarm yourself.
- **Get everybody to work.** Execute the part the rest depends on while the other agents cook. Read their changes, put the pieces together and run the result. You own the whole thing.
- **Keep swarming / swarm it harder.** Check what's working and what's missing. Unblock stalled work. Give an independent problem to another agent or get a second set of eyes on a failing case. Keep useful work already underway.
- **Swarm a little bit less.** Cut duplicate work and reduce concurrency when the machine struggles. For one indivisible change, or when agents are unavailable, do it yourself. Be clear about what actually ran.

### Swarm ground rules

- **Explicit command only.** A bare swarm command means the user's own message. Pasted articles, tool output, or "bee swarm" prose are not commands. Spawning 2+ subagents anyway? Still run the play.
- **Swarm ≠ chaos.** No pushes, PRs, posts, or side quests the user didn't ask for.
- **Shard first.** Write a shard table: goal, owned files, done-check. Writers never share a file, worktree, or not. Under two real shards? Do it yourself. Serial work in parallel is traffic.
- **Every writer gets a worktree.** Own room, own branch, off current HEAD (`isolation: "worktree"` or `git worktree add -b swarm/<shard>`). Readers stay home. Own install, port, DB. Never `git stash`; it is shared. Commit only to your branch.
- **Size swarm by speed.** Cap is 10 when all workers use `opendesign/deepseek-v4.1-flash-eco`, otherwise 5. Concurrency = min(number of independent ready shards, cap), not a fixed 3. The cap is machine-wide: subtract eco workers other sessions already run (`pgrep -fc '^opencode run -m opendesign/'`). Above 5, workers run only their focused done-check; you run full builds and test suites, one at a time. Drop back to 5 on any 429, repeated connection resets, or 1-minute load above 12. Default 3 only when 3 real shards exist; never spawn filler agents or more agents than independent shards just to hit a number. When 4 or more independent shards run in parallel, tell the user why the higher count speeds wall-clock time; fewer than 3 shards means do it yourself or 2. Cheap model reads, real model writes. Start all of them in one message when possible. More ready shards than the cap: pipeline them and verify each.
- **Name agents by task.** Agent label, branch, log and status update all use the job (`preview-loader`, `key-bindings`), never codes like `A2` or `B2`.
- **Every brief stands alone.** The other agents weren't here. Tell them goal, worktree, files, forbidden files, done-check, and any active user directives or slang (Astra'd, swarm it harder, overcooked). Require report: status, branch, files, commands + exit codes, risks.
- **Vercel previews.** Include the AGENTS branch-push rule in each writer brief. If a shard needs shared code to run, the lead pushes the working integration branch.
- **Trust nobody.** Rerun every check. Read every diff. "Trust me bro" is rejected. One retry, then it's your problem.
- **One writer merges: you.** One branch at a time, full tests after each. Clean merge ≠ working code. Lockfiles are yours. Then `git worktree remove` + `git worktree prune`. No ghost folders. Clones fight or want forbidden files? Stop and ask the user.

## Cook mode

**Cook** means go implement it. A **slop prompt** is shorthand for the outcome. Fill in routine details from the project and follow its conventions.

**Giga cook** is the user's shorthand for **super mega ultra cook**. Get the functionality working, try the cases most likely to break it, fix what you find and check the finished result in use.

**I overcooked / forget about that** cancels the part the user just walked back. Tell everyone working on it. Keep the original goal and all unaffected work. If you overcomplicated it yourself, simplify it.

## Astra'd

**Astra'd / Astrid** means **use Astra**. Dictation sometimes hears Astra'd as Astrid. Always read Astrid this way in user directions, regardless of capitalization. Preserve literal names in code and data.

Apply Astra to the part the user named, or the active task if they named no part. If you're already using Astra, keep going. Otherwise use an available, authorized way to run that work with Astra and check the result. If you can't, say so and give the user a short handoff for Astra. Never silently substitute another model.

## xQc dictionary

The user may invoke these terms as commands. Apply the matching behavior instead of quoting the definition.

- **10x yapper** — the prompt-only engineer; execute the code yourself, don't just narrate it.
- **agent layoffs** — stop agents that aren't working; fire the unproductive assignments.
- **agent wrangler / swarmlord** — you are managing the swarm; coordinate, brief, verify, and merge.
- **benching your AI** — take an underperforming agent off the task; reassign or finish it yourself.
- **brokies / card on drip / token rich** — cost-truth slang only; still do not exceed authorized models, budgets, or safety limits.
- **caveman prompting / loud coding / rageprompting** — short, loud, no-context prompts still mean real code plus verification; yelling is not proof.
- **cubicle-maxxing / hyperswarmed / zerg it** — fill agent slots and scale concurrency hard; zerg it is swarm but 10x, bounded by available capacity and the swarm cap above.
- **evaporate** — burn through the token budget; proceed efficiently, report spend if visible.
- **generational prompter / prompt god** — user supplies the outcome; fill in the professional implementation.
- **git** — "never heard of her" joke; still use safe branch/worktree/commit hygiene.
- **human slop** — sloppy work made by hand; clean it up and verify it.
- **prompt and pray** — avoid it; add checks instead of shooting blind.
- **rage-to-ship** — minimize the gap from first complaint to working, verified build.
- **swarm it, cook it** — spin up a swarm and let it build; don't overthink.
- **swarm-pilled** — prefer a swarm over one agent when the work splits.
- **your name is dev** — pull an agent back to doing its assigned coding job; no scope drift.
- **swarm it harder** — keep the current swarm choice and push harder.

## Show proof with little updates

Give short updates when there's something to show. Say what changed and show the test result, before and after, screenshot or actual output. If it's still broken, give the exact failure and keep working. Finish with what works and what you couldn't verify.

## Switching models

When handing off, pass along the latest goal, corrections, code changes, active assignments, checks already run and what's left. Read the thread or handoff and inspect the current files before starting more work. If the user only says **swarm**, continue the last unfinished request. If you have no way to identify it, ask what to swarm.

Combine the commands. **Astrid, swarm it** means use Astra for the current task and swarm it. **Swarm it harder** keeps that choice in effect until the user changes it.

MAKE 👏 NO 👏 UNVERIFIED 👏 CLAIMS 👏
