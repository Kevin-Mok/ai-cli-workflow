# bmoi: one run ignored --repo and refused to sync

Living incident, recorded December 24, 2026, while verifying the `plain-catalog` build.

## Symptom

One dry run of the new build printed `bmoi: repo: no dotfiles folder; pass --repo DIR or set repo in ~/.config/bmoi/config.toml` and exited 1, although `--repo /home/kevin/linux-config` was on its command line.

## Impact

Nothing live. The run was a manager check against a copy of the state file, and it refused to sync. The same command prints `1195 files checked` and exits 0 in every other run.

## Evidence

- Failing run: about 22:27 EST, seconds after the binary was built, while a `blood test` run and a pytest build of the same package ran in two other shells.
- The same binary file (inode unchanged, last written 22:27:38) then passed 300 serial runs, 2,400 runs in four parallel jobs, and 80 runs started right after a fresh build under the same parallel build and test load. Every run varied one environment variable to shift the stack layout.
- Memory was not short: 41 GiB available. No kernel out-of-memory entry was readable.
- 94 unit tests and 59 end-to-end tests pass.

## Lookup record

- Query `blood uninitialized argument lost random failure`: 20 matches, none applicable (fish argument transport, boundary error contracts, cached integration).
- Query `binary ignores command line argument once not reproducible`: 20 matches, none applicable (rendered command copies, fish abbreviations, patch transport).
- Decision: fresh incident, cause unknown. No stored fix applies.

## Status

Unresolved and not reproduced. The one failure was fail-safe: the program refused to run.

## Next steps

1. Add any repeat to this document with its command and the machine load at the time.
2. Before the watcher service starts, rerun the stress loop on the installed build.
3. If it repeats, isolate it with a minimal Blood program that parses `--repo`, and report it upstream.
