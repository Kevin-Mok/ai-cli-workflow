# Fish alias deployment

Templates replace affected live shortcut files even on repeated requests. Preserve unrelated dirty work. Back up live files before replacing them because local edits can disappear. Restore those copies and rerun sync-shortcuts to roll back.

- [x] Confirm the old rule blocked deployment when unrelated entries differed.
- [x] Update the skill and audit record. Install and compare both copies.
- [x] Replace the command and directory files and regenerate abbreviations.
- [x] Verify b + Space with python3 scripts/executable_check-fish-abbr b banger.

Review found a directory conflict, now commented. Expansion passed without executing Banger. Seven admission tests passed.
