# Mobile OpenCode sessions in the local PC list

## Purpose and observable outcome

Sessions started in Termux on the phone appear in `opencode session list` on
the PC (and in the local TUI) without copying the phone's SQLite file.
Success proof: after one phone `opencode` run, `opencode session list -n 20` on
the PC shows that phone session in the matching project, and a second sync run
imports nothing.

## Context and scope

- Phone: Termux, `$PREFIX` contains `com.termux`, OpenCode installed natively
  (`scripts/executable_setup-termux-agents.sh`), own DB at
  `${XDG_DATA_HOME:-$HOME/.local/share}/opencode/opencode.db` (WAL).
- PC: OpenCode v2.6.5, DB `~/.local/share/opencode/opencode.db`, CLI offers
  `session export <id>` and `session import --directory <dir> <file>`.
- Phone reaches the PC through the `pc-remote` SSH alias written by
  `scripts/executable_setup-termux-mosh.sh` (mosh uses the same endpoint). PC
  cannot reach the phone (cellular NAT, `8022` unreachable).
- Out of scope: raw DB merging, attachments/assets, session titles auth,
  two-way sync, the phone app pairing/tunnel flow.

## Decisions

- Direction is phone push, because only the phone can open the connection.
- Payload is `opencode session export` JSON, not the DB, so the PC keeps one
  writer and foreign keys stay consistent.
- Phone-side ledger (`~/.local/state/opencode/lc-synced-ids`) makes syncs
  incremental and idempotent.
- Directory remap on import: `/data/data/com.termux/files/home` ->
  `$HOME`; missing target falls back to `$HOME`.
- Trigger: the fish `opencode` wrapper syncs after the phone OpenCode exits, so
  sessions show up right after use with no timer.

## Steps

- [x] 1. `scripts/executable_sync-opencode-sessions`: export unsynced sessions,
      scp to `~/.local/share/opencode/phone-inbox`, run the PC importer over ssh,
      advance the ledger only on success. Flags: `--dry-run --limit --remote
      --port --inbox --quiet --help`.
- [x] 2. `dot_local/bin/executable_import-phone-sessions`: import every JSON in
      the inbox into the mapped directory, move handled files to `imported/` or
      `failed/`, never abort the batch. Flags: `--inbox --dry-run --quiet
      --help`.
- [x] 3. Fish hook: `dot_config/fish/functions/opencode.fish` syncs after the
      phone run (Termux only, guarded by `$PREFIX`), preserving the exit code.
- [x] 4. Tests: `tests/test_sync_opencode_sessions.py` and
      `tests/test_import_phone_sessions.py` with fake `opencode`/`ssh`/`scp`
      binaries and a real SQLite fixture; cover ledger, remap, failure paths.
- [x] 5. Docs: `docs/smoke-tests.md` row plus setup note in
      `docs/phone-ssh-public-ip.md`; `plans/` update.

## Risks and rollback

- Import may duplicate a session if the ledger is lost. Re-import with the same
  ID is additive; recovery is deleting the imported session by ID.
- Phone paths leaking into the PC project list are avoided by the remap; any
  wrong mapping falls back to `$HOME`, which is visible and harmless.
- Rollback: remove the two scripts, the fish hook line, and the tests.

## Verification evidence

- `python3 -B -m unittest tests.test_sync_opencode_sessions tests.test_import_phone_sessions`
  -> 16 tests, OK. Covers ledger advance, top-level filter, partial export
  failure, unreachable SSH, failed `scp`, dry run, limit, missing DB, and the
  Termux path remap.
- `sync-opencode-sessions --dry-run` on the PC prints the export/scp/import plan
  without touching the ledger.
- Live import probe on the PC: `opencode session import --directory` needs an
  existing directory, returns 1 on a bad payload, but returns 0 with
  `Session already exists` for a duplicate ID and 0 with `LocationNotFoundError`
  text for a missing directory. The importer therefore verifies the session in
  `opencode session list` before recording success.
- Live phone import still to confirm on the device.
