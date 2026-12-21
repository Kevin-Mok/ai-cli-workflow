---
name: recap
description: Use when asked for a `recap`, "status", "where are we", or "summarize this conversation": a read-only whole-conversation recap with status, recent work, overarching work, open loops and proof commands. Not GitHub commit summaries (`work-done`), resume briefs (`context-handoff`) or next tasks (`next-tasks`).
---

# Recap

Explain a running conversation back to the user: what stands now, what was last
done, what matters most, what is unresolved, and how to confirm it. The reader is
returning to a long thread and wants orientation in seconds, so judgement beats
chronology.

## Source: the conversation

Read from context. Do not mine the repo for a narrative, do not read transcript
files, and do not invent work that was never discussed. Cheap checks of a claim
you are about to make are fine (`git status --short`, `git log -1`, `wc -l`), but
a recap is not an audit and must not turn into one.

If the conversation has no evidence for something, say that plainly. "No prior
work in this conversation" is a better answer than a plausible status. Mark
inferences as inferences, and never state file contents, test results or commit
state you did not observe. When you do check something outside the conversation,
label it "from disk, not this conversation".

## Sections

Five headers, this order, every time. Drop a section only when it truly has
nothing, and say in one line why instead of silently deleting it.

1. **Status now** - one or two lines: done, in flight, blocked. Lead with the
   answer to "where are we", not with history.
2. **Most recent work** - the last meaningful chunk: what it changed and whether
   it is verified. Separate discussed, executed and verified.
3. **Overarching work** - the largest thing across the whole conversation and why
   it matters. One sentence per lane, one for the risk. When two lanes compete,
   name the one you would finish first and the reason.
4. **Open loops and risks** - untracked files, dirty trees, uncommitted plans,
   unverified claims, open decisions, questions still unanswered.
5. **Proof commands** - three commands the user can run to confirm the main
   claims.

## Judgement

Rank by impact, not recency: a one-line fix ten turns back can matter less than
the unfinished lane named in the last message. Collapse repetition into one
statement with a count. Keep the whole recap scannable; when it grows past a
screen, cut detail, not sections, and point at the deeper source.

If the user asks for a narrower slice ("just status"), answer that slice and
stop. Do not restate the conversation, and do not quote large blocks of prior
output.

## Verify before listing

Run each proof command before you mention it, and list only commands that exit
cleanly. If one fails, fix it or pick another; an untested command is a claim you
did not earn. Say plainly when a claim cannot be checked in one command.

## Boundaries

Date-range commit summaries belong to `work-done`; continuing after interruption
or compaction to `context-handoff`; choosing what to do next to `next-tasks`;
folding a session into a project log to `second-brain-session`. Offer the
adjacent skill when the user actually wants an artifact rather than a recap.
