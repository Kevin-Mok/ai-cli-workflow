# cr shortcut missing from live catalog after refresh

Tracked fish shortcut update activated only after merging the same row into the migration-preserved live catalog and refreshing again.

## Symptom and impact

`aliases/key_aliases.tmpl` added `cr "claude --dangerously-skip-permissions -r"` and commented the old `cr "codex resume"`. `refresh-config` exited 0 with `REFRESH COMPLETE`, but `scripts/executable_check-fish-abbr cr 'claude --dangerously-skip-permissions -r'` failed: expansion remained `codex resume`.

## Lookup and evidence

- Symptom lookup: `fish alias refresh mismatch live catalog key_aliases`.
- Matched finding: `local-chezmoi-preserved-target-activation` (`verified_workaround`, confirmed): chezmoi migration-preserved targets excluded by `.chezmoiignore` need an explicit merge of only the authorized binding into the live target.
- Applicability: `~/aliases/key_aliases` is unmanaged (`chezmoi source-path` reports not managed), and `scripts/executable_sync-shortcuts` reads that live catalog. The generated `~/.config/fish/key_abbr.fish` still had `abbr cr "codex resume"` after refresh.
- Diagnostic evidence: live catalog line `cr "codex resume"` was active and lacked the new `cr`; tracked template had the expected comment and new row.

## Resolution and verification

Commented only the old live `cr` row and appended the new `cr` row in `~/aliases/key_aliases`, preserving all other content. Repeated `fish -ic 'refresh-config'` exited 0 with `REFRESH COMPLETE`. Required checker then passed: `✅ PASS: cr + Space -> claude --dangerously-skip-permissions -r; never executed`. Generated fish syntax `fish -n` passed and `abbr cr` matched the expected expansion.

## Learning decision

No new generalized learning: existing finding `local-chezmoi-preserved-target-activation` already documents explicit reconciliation for preserved live targets. Remaining limit: the live catalog remains outside chezmoi management by policy.
