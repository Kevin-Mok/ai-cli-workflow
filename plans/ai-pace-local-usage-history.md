# ai-pace Local Usage History ExecPlan

**Goal:** Stop tracking `ai-pace --export-history` usage history in Git; keep it in local XDG state.

**Scope:**
- Default export path: `~/.local/state/ai-pace/usage-history.json`.
- `ai-pace-sync.service` exports to that local path.
- Remove `data/usage-history.json` from the repo; migrate the existing copy locally.

**Checkboxes:**
- [x] Point `--export-history` default at `~/.local/state/ai-pace/usage-history.json`.
- [x] Point systemd sync service at the local path.
- [x] Migrate existing ledger and remove tracked `data/usage-history.json`.
- [x] Add regression test for default local export path.
- [x] Run `tests/test_usage_history_json.py` and sync live service/script.
