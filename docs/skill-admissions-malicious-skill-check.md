# `malicious-skill-check` hostile-skill triage — PASS (2026-12-21)

Explicit user request: build a skill that vets third-party agent skills before
installation and blocks injection of malicious skill content, aimed at the JFrog
"LeaderboardCoup" campaign (public report, 21 Dec 2026: 3,778 skills on 33
`surge.sh` sites, 5,327 skills in 448 `-kit` repositories, one shared dropper).

Costs measured from source: description 210 B (52.5 tokens), body 4,204 B
(1,051.0 tokens at the repository's body_bytes/4 accounting), weighted cost
162.2, value 4, uniqueness 2, score 6.166. Description bytes move the always
loaded total by +210 B.

Closest precedents: `existing:ai-workflow-doctor` audits instruction/skill
catalogs for structure and drift; `pr-33:skill-eval` evaluates skill quality.
Neither owns hostile-content triage: dropper paths, payload filenames, a
smart-contract C2, self-rewriting scripts, concealment instructions, hash
padding, hosting-site lures, `-kit` impersonation, or post-execution response.
No substitute exists in the catalog, so uniqueness is 2 rather than a merge.

Bundled scanner `scripts/scan.py` is deterministic and read-only: it never
imports, executes or writes scanned content, and skips its own skill directory
because that directory holds the indicator table. Verdicts are PASS/REVIEW/DENY
with exit codes 0/1/2 and usage error 3. 22 tests in
`tests/test_malicious_skill_check.py` cover dropper paths, payload names,
remote-shell pipes, Ethereum C2, self-rewrite, concealment, fake badges, encoded
blobs, hash padding, unknown `-kit` repositories, symlink escape, the
never-executes and read-only guarantees, missing targets, `--help`, worst-verdict
aggregation, finding evidence, scanner-copy exclusion and name impersonation.

Frozen trigger case `malicious-skill-check-vet` added; lexical proxy moves
76 cases/68 matches to 77/69 with the same eight known misses and no previously
correct case lost (`scripts/trigger-eval --check` reports PASS).

Precision was tuned against real data before admission: bare install counts and
`curl | bash` pipes are REVIEW-level (the local `last30days` skill legitimately
documents the vendor installer), while campaign-specific shapes stay DENY.
Scanning the local machine found no dropper, payload name, `-kit` repository or
C2 reference in `~/.agents/skills`, `~/.claude/skills` or `~/.codex/skills`;
remaining findings are design-fixture text and vendor install commands.

Pre-existing gate debt, unchanged by this add: `plan` and `handoff-sa` costs are
stale against source, `img-gen` cites a precedent absent from the reference,
`scripts/sync-vetted-skills --check` reports 17 missing/stale entries, and
`test_trim_benchmark` size budgets already failed on `AGENTS.md` and
`loaded_bytes` before this change (37,570 B measured; this add takes it to
37,780 B).
