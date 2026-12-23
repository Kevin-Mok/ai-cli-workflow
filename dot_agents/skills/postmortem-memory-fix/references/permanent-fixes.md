# Permanent-fix registry

A repeat of a known incident class should reuse its verified repair rather than
re-derive one. [permanent-fixes.json](../permanent-fixes.json) stores those
fixes beside [sources.json](../sources.json). The helper never invents an entry
and never edits a postmortem; a human review authors and approves each script.

## Entry contract

`schema_version` is 1 and `fixes` is a list. Every entry has:

| Field | Requirement |
| --- | --- |
| `id` | Nonempty, unique, stable slug naming the incident class. |
| `symptoms` | Nonempty search strings a searcher would actually type. |
| `finding_ids` | Nonempty IDs of ledger findings that justify the fix. |
| `script` | Relative path to a regular, non-symlinked file inside this skill directory; the `executable_` chezmoi prefix is resolved in either direction, so a source path still works after deployment strips it. |
| `verification_scope` | `code` only; a stored script cannot prove live activation. |
| `verified_on` | `YYYY-MM-DD` date the script last ran clean against its reproducer. |
| `destructive` | Boolean; true means `fix-run` needs explicit approval first. |
| `limits` | Nonempty statement of where the fix does not apply. |

An entry is evidence, not permission. `finding_ids` must stay reciprocal with
the ledger, and the linked finding's remedy should describe the same repair.

## Commands

| Command | Behavior |
| --- | --- |
| `fix-list` | Print every registered entry with its script, run command and scope. |
| `fix-search QUERY` | Rank entries by symptom tokens; returns `run_command` and limits. |
| `fix-run ID [--dry-run] [--allow-destructive]` | Run the stored script with `bash` from its own directory, 300s timeout, output tail returned. |

`search QUERY` also attaches `fix` to a matched finding whose ID is registered,
so a repeat incident routes straight to the stored repair.

`fix-run` exits 0 only when the script exits 0; a script failure or timeout
returns 1 with the tail of stdout/stderr and a diagnose-before-retry next step.
`--dry-run` prints the resolved script and command without executing, including
for destructive entries. Applying a destructive entry needs
`--allow-destructive`, which requires explicit user approval for this incident. Unknown IDs, escaping/absolute/symlinked or
non-file scripts, missing metadata, or any `verification_scope` other than `code`
fail as contract errors before execution. Global exit codes stay: 0 success,
1 failed operation or incomplete coverage, 2 invalid arguments or contracts.

## Authoring and updating

1. Confirm the symptom class from a reviewed finding; reuse an existing entry if
   one covers it instead of adding a near-duplicate.
2. Write the smallest script that performs the durable repair and is safe to
   rerun. It must not touch secrets, force-push, or delete unreviewed work.
3. Run it once against the real reproducer, then verify the symptom is gone.
4. Add the entry with today's `verified_on`, the linked finding IDs, an honest
   `limits` line and `destructive` set correctly.
5. Run `check` and `fix-list`; both must pass. Record the run in the postmortem.

After any run: verify the symptom, update the postmortem and registry from the
observed evidence, and treat runtime claims as unproven until re-checked.

### local-privacy-gate-full-index-rescan

Run when a commit or push pays tens of seconds for a small diff and the gate
progress line climbs past 10s. The stored script refreshes the installed hook
bundle from the checked-out gate, warms the content-addressed index cache, and
reports cold and warm scan times plus the cache mode:

```bash
python3 /home/example/linux-config/dot_agents/skills/postmortem-memory-fix/scripts/postmortem_memory.py fix-run local-privacy-gate-full-index-rescan
```

It refuses to warm a candidate that still reports findings; repair the content
instead. Verified 2026-12-23: cold 34.6s, warm 2.1s, cache mode 600.
