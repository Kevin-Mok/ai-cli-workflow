# Write the xqc-swarm launch tweet

You write viral posts for AI Twitter (devs, agent builders, Claude Code / Codex users). Write a meme-style, scroll-stopping post that shows off the `xqc-swarm` agent skill. Readers should laugh, copy the skill text into their own agent, and click the link.

## Inputs
- Skill text: read `dot_agents/skills/xqc-swarm/SKILL.md` in full (it is ~1.6 KB). It is an all-caps, xQc-style manic rant that encodes a real multi-agent procedure: user-only `swarm` trigger, split into a shard table first, 3–6 clones (max 8), writers never share a file and each gets its own worktree, rerun every check, one writer merges one branch at a time, stop and ask on conflicts.
- Link: https://github.com/Kevin-Mok/ai-cli-workflow/blob/main/dot_agents/skills/xqc-swarm/SKILL.md
- Voice reference: the viral "ALRIGHT I WANT YOU TO BUILD A MESSAGING APP ... RUN ON A FUCKING SMART FRIDGE ... 2006 BLACKBERRY ... MAKE 👏 NO 👏 MISTAKES 👏" rant. It's a manic boss screaming at agents. The joke in this post is the flip side: the same unhinged energy, but the rant secretly contains good engineering.
- Delivery reference: a 27 s clip of xQc explaining "swarm" to Claude. He restates himself ("tell the other guys... tell the other agents", "bunch of agents, bunch of guys"), stretches the words he stresses ("MACRO-TAAASKING", "MATRIX STYYYLE") instead of just getting louder, reaches for Matrix and Star Wars clone images, and ends on "you understand?". Write hooks and setup lines in that rhythm.

## Method
1. Find the joke first. The comic engine is contrast: xQc screaming energy versus a procedure a staff engineer would sign off on ("TRUST ME BRO = REJECTED", "SERIAL WORK IN PARALLEL = TRAFFIC JAM"). Pick the 1–2 funniest skill lines to lead with. Don't invent new rules.
2. Hook = line 1, under ~80 chars, all caps allowed. It must make sense with zero context and promise a payoff (e.g. "I TOLD MY AGENT TO SWARM AND IT ACTUALLY WROTE A SHARD TABLE").
3. Write three variants:
   - **A. Long post (X Premium):** hook, 1–2 short setup lines, the full skill text pasted verbatim in a code-style block, then a one-line CTA plus the link. Under 2,500 characters total.
   - **B. Short tweet:** at most 280 characters including the link (X counts any URL as 23 characters). Hook, punchline, CTA, link.
   - **C. Thread:** as few posts as the verbatim text needs. Post 1 is the hook. The middle posts carry the skill text, split at bullet boundaries, each post ≤280 chars. The last post is the CTA plus the link.
4. CTA tells readers what to do: paste the text into their agent's skills folder (e.g. `~/.claude/skills/xqc-swarm/SKILL.md` or `.agents/skills/`), then type `swarm <task>`.

## Constraints
- Copy the skill text verbatim from the file. Don't paraphrase, reorder or "improve" it in variant A or C.
- It's an homage to a streamer's style. Don't claim xQc made, used or endorsed it. Don't @ him or use his image.
- Caps, emoji claps and light swearing are fine. No slurs, no sexual jokes, no attacks on real people or named models/companies.
- No hashtags except at most one (#ClaudeCode or #AIAgents). No engagement bait like "RT if".
- Every number and rule you mention must match the file.

## Output
For each variant: the post text, ready to paste, then `chars: <n>` computed by a tool (for example `python3 -c 'print(len(open("v.txt").read()))'`), not estimated. For B, also count with the URL treated as 23 characters. End with a single line naming which variant you'd post first, and why.

## Done when
- Variant B is ≤280 counted chars. Every post in C is ≤280. A is ≤2,500.
- The skill text in A matches the file exactly: `diff` the extracted block against `dot_agents/skills/xqc-swarm/SKILL.md` (body after the frontmatter is acceptable).
- The link returns HTTP 200: `curl -sI <link> | head -1`.
