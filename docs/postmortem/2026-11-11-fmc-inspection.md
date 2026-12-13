# FMC shortcut inspection

This report records inspection failures while adding the Firstmate resume abbreviation.

- Symptom: guessed executable_refresh-config and sync-shortcuts.fish paths were absent; ordinary fish startup attempted writes to read-only home/runtime paths.
- Additional evidence: chezmoi ignored refused duplicate .config/mimeapps.list source entries (tracked private_mimeapps.list and pre-existing untracked mimeapps.list). Preserve both; use shortcut-only activation, excluding unrelated managed apply.
- Impact: noisy inspection, no requested Codex command executed.
- Lookup: searched `fish startup read-only file system missing helper`; local-discover-paths-before-reads applies to the absent paths. Existing execution-environment guidance covers restricted startup.
- Root cause: refresh-config is an autoload function; sync-shortcuts is an installed executable. Normal fish startup has side effects.
- Resolution: inspect inventoried sources, use fish --no-config for read-only checks, and obtain authorized access for activation.
- Status: shortcut-scoped refresh and installed interactive expansion passed. Automatic approval review rejected commit/push twice, treating skill authorization as insufficient for default-main delivery; no Git mutation occurred. Explicit user confirmation remains pending; do not bypass review.
- Learning: no new learning; existing path discovery and sandbox startup findings cover these symptoms.
- Verification: function source read successfully; helper preview returned work section and zero conflicts.
