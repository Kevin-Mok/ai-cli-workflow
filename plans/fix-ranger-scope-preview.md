# Fix the ranger preview script

## Purpose and scope

Live ranger previews never run: `scope.sh` has a syntax error at line 99 (missing `;;` after the
`json)` case), so bash exits 2 first. `highlight` is also not installed, while `bat` is. This plan
fixes only that script. The new file manager is planned in `~/coding/ranger-tui/plans/ranger-tui-v1.md`.

Protected: all other uncommitted work in this repo. Commit only the owned paths.
Rollback: revert the commit and run `chezmoi apply ~/.config/ranger/scope.sh`.

## Card S0: ranger previews work again

- **Files:** `dot_config/ranger/executable_scope.sh`, `tests/test_ranger_scope.py`. Nothing else.
- **RED:** a `unittest` that runs `bash <scope.sh> <file> 80 40 <tmp>/cache <image flag>` with
  `TERM=xterm-kitty`. Assert exit 5 and an ESC byte in stdout for a `.json`, `.js`, `.txt` and `.py`
  file with flag `False`; assert exit 7 for a small PNG with flag `True`. Today each exits 2.
- **Steps:** add `;;` before `js)` and before `txt)`. Give both bare `bat` calls
  `--color=always --style=plain --paging=never --`. Replace the two-line `highlight` command with the
  same `bat` call followed by `&& exit 5`. Change no other line.
- **Done-check:** `bash -n dot_config/ranger/executable_scope.sh && python3 -m unittest tests.test_ranger_scope`
  prints `OK`. The same edit gave exit 5 for `.json` and `.md`, and 7 for a PNG, in a dry run.
- **Commit:** `fix(ranger): repair preview script syntax and use bat`
- **Launch:** `handoff-sa plans/fix-ranger-scope-preview.md S0`
- **Claude afterwards:** write `docs/postmortem/2026-12-22-ranger-scope-syntax-error.md`, update the
  postmortem index as `references/postmortems.md` says, run `chezmoi apply ~/.config/ranger/scope.sh`,
  run `bash -n` on the live file, push.

## Progress and evidence

- [x] S0 done-check passes
- [x] Live file applied and postmortem recorded
