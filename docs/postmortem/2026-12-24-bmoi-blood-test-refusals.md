# bmoi plain-catalog: Blood test refusals

Living incident for the `plain-catalog` step of `plans/bmoi.md`. Recorded December 24, 2026, before the retry.

## Symptom

`blood test` in the public program's `src` folder exits 2 and refuses tests instead of running them. Every refused test is in `catalog_tests.blood`.

## Impact

Step 3 (`plain-catalog`) has no green unit-test run, so the new catalog cannot be installed or activated. The live installation still runs the previous build.

## Evidence

- Worker run, interrupted 22:06 Toronto: exit 2, 82 passed, 17 refused.
- Manager baseline after the worker stopped, run with an isolated home folder: exit 2, `listed=0 picked=99 executed=42 passed=87 failed=0 skipped=0 refused=12 cached=45`.
- Refusal classes in that baseline: 11 × `service_wiring` (a call needs `std.sys.Fs` and the enclosing test does not provide it), 1 × `type_mismatch` (`expected str, found bool`) at `catalog_tests.blood:288:24`.
- The earlier run also showed `argument_arity_mismatch`, `non_exhaustive_match` on a `catch`, and `type_mismatch` on `?` inside a helper that returns `Option<Fault>`.
- End-to-end baseline, `python3 -m pytest tests`: exit 1, 1 failed, 57 passed. `test_repo_flag_wins_over_the_config_file` runs the program without `--repo` against a config repo that has no sync list, expects exit 1, and gets exit 0 with `0 files checked`.

## Lookup record

- Query `blood test refused exit 2`: one unrelated terminal-encoding entry, not applicable.
- Query `bmoi`: no match.
- Decision: fresh incident. The refusals come from test wiring written against the Blood type and service rules, plus one exit-code mismatch between the program and the end-to-end contract. No stored fix applies.

## Status

Resolved December 24 at 22:33 EST. bmoi commit `fa4aaf5` is pushed and installed.

## Cause

The new test wiring did not satisfy the Blood checker. Tests called functions that need `std.sys.Fs` without providing it, one `put` call had the wrong number of arguments, a helper returned `Option<Fault>` while its `?` produced another error type, and one `catch` did not cover every `IoError` case. The end-to-end failure was a contract gap: the program treated a sync list with only its header line as an empty catalog.

## Remedy

- Rewrote the test wiring: provided services, correct arity and exhaustive `catch`.
- The program now refuses a sync list with no path lines and names `sync-paths`.
- Removed `list_sources`, `tree_key` and `duplicates` and their tests. Nothing called them, and they still read `.chezmoiignore`.
- Added tests for the header-only list and for a state file from the previous build.

## Verification

- Manager rerun with an isolated home folder: `blood test` exit 0, `listed=0 picked=94 executed=52 passed=94 failed=0 skipped=0 refused=0 cached=42`.
- `python3 -m pytest tests`: exit 0, 59 passed.
- Installed build, live dry-run: `1195 files checked`, exit 0. A scoped live refresh exited 0 and changed no bytes.

## Follow-up

The first review pass found that one test had been changed to fit the program: the fixture file was deleted so the error came from a missing list instead of a header-only one. The first version was restored as the contract. The review lesson is in `tasks/lessons.md`. No ledger learning was added: the tracked ledger folder is dirty from another session and stays out of these commits.
