# bmoi migration preflight

The comparison stopped at the first alias file. The live files remain untouched.

## Evidence
All three handoff samples differ with execute-template. The absolute alias target returned exit 1 from chezmoi cat. The source root matches the checkout. A search for "chezmoi cat target-path" found guidance for relative targets, which does not cover this absolute path. No registered fix matched.

## Status
Investigating the catalog and render environment before selecting any files for migration. Keep private data out of the repository and diagnostics.

## Diagnosis
The alias file, Vim settings and Git settings are in the 417 migration exclusions. None of those exclusions appears in the managed list. The existing ignore rules intentionally remove these files from the catalog. The command returned “not managed” even with an absolute path.

The correct comparison starts from the managed list. With chezmoi managed --include files,symlinks --path-style all --format json, eight file templates remain. For all eight, chezmoi cat and execute-template exited 0 and matched live bytes. Fifteen other dotfile templates have preserved targets. Keep those out of sync and never use a render of an excluded target as its live baseline.

The catalog comparison is verified. Migration and service activation require separate checks.
