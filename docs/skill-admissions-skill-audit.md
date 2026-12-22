# `skill-audit` replaces `lean-instructions` - PASS (2026-12-22)

Explicit user request: one skill that reviews every skill for token overhead and
for usefulness beyond what an agent does unaided, then improves or removes it,
with the lean gate included. Value 5, uniqueness 2.

- Body 17,145 to 4,562 bytes. The technique log moved verbatim to
  `references/techniques.md`; its costs apply only when read.
- Description 69 to 103 bytes, for the new audit, trim and cull triggers.
- Lexical routing: 69/77 before and after, and no single case changed.
- Closest: `existing:ai-workflow-doctor` checks references and drift, not
  usefulness; `pr-33:skill-eval` tests one named skill against human grades.

Same change, by the same gate: `brand-system-designer` body 5,351 to 1,623
bytes (generic design advice removed, bundled templates and rubric now linked);
descriptions of `brand-system-designer`, `tailscale-preview` and `recap`
shortened by 403 bytes in total.
