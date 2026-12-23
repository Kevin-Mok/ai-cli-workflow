# commit-session: commit all session-touched files, always push

PASS. Changed an existing repo skill, not a new one. Value 4 (the user ran
commit-session twice in a day and got nothing pushed), uniqueness 2 (no other
installed skill commits a Codex/Claude session's files), cost unchanged in
kind (edits only; body is about the same size).
Precedent: the existing commit-session guardrail family (helper scope, push
cadence). Scope change: whole session-touched files, push on every run.
