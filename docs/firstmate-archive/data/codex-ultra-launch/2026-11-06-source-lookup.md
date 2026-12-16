# Source-owner lookup used a nonexistent filename

A read-only inspection attempted `sed -n 1,100p bin/fm-home-paths.sh`, but this repository has no file at that path.

- Symptom and evidence: sed printed `No such file or directory`.
- Impact: no files or runtime state were modified by the failed read; launcher validation continued.
- Root cause: a guessed helper filename was used instead of the actual initialization section already identified in `bin/fm-spawn.sh`.
- Resolution: read that script's existing `SCRIPT_DIR`, `FM_ROOT`, and `FM_HOME` assignments directly.
- Verification: the actual script derives FM_ROOT from its own SCRIPT_DIR and selects state/config under explicit FM_HOME.
- Status: resolved; no product change is needed.
- Learning: no new general learning beyond existing source-discovery policy; use observed filenames. Tracked cross-project ledger writes are excluded by this worker brief.
