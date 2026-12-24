# bchez: a Blood engine for `refresh-config`

Workers: read this file and only the files your shard names. Your shard name is in your brief.

## On approval

This session does two things, then stops:

1. Copies this plan to `/home/kevin/linux-config/plans/bchez.md` and commits only that file: `docs(plan): add bchez`. Then it fetches, rebases and pushes, the repo's standing rule.
2. Opens a new Claude tab in kitty as the orchestrator, Opus 5.6 at xhigh:

```bash
kitty @ --to "$KITTY_LISTEN_ON" launch --type=tab --tab-title bchez-swarm --cwd /home/kevin/linux-config \
  claude --model claude-opus-5-6 --effort xhigh --permission-mode auto --name bchez-swarm \
  "Read plans/bchez.md. You are its orchestrator, and the plan is approved: do not re-plan. Swarm 10 haiku low sa: follow 'Order of work' from the contract commit, starting all 10 shards in one message with the Agent tool, model haiku, effort low, one worktree each. Finish through live acceptance and docs, and keep the plan's checkboxes and evidence current."
```

It runs in `auto` permission mode, like this session, not with permissions skipped. In the rest of this plan, "Claude" means that orchestrator.

## Context

`refresh-config` (`rf`) takes over 10 seconds, then stops on a prompt nobody can answer. It should finish in well under a second and settle conflicts itself.

**Why it gets stuck.** chezmoi asks before touching anything that changed since it last wrote it. `rf` runs without a terminal, so the question ends in `EOF` and the whole refresh stops. On 2026-12-24 the culprits were folders, not files: a culled skill's leftover folder, then a permission difference on `~/.config/opencode`. `chezmoi re-add` cannot fix folders, so retrying never helped.

**Why it is slow.** Every chezmoi call costs about 0.5 s, and `rf` makes two per changed file, then repeats the pass.

| Measured here, 2026-12-24 | Time |
|---|---|
| `chezmoi status` / `apply --dry-run` | 1.35 s / 0.6 s |
| Any single chezmoi call | 0.45-0.7 s |
| Listing 30,839 repo files | 0.04 s |
| Listing and hashing all 3,232 managed files (0.48 s of it is chezmoi) | 0.52 s |

**The change.** `bchez`, a new program in Blood, compares and copies files itself. chezmoi is called only to list managed files (when files are added or removed) and to render the 8 managed templates (when they change).

**Decided by Kevin:** written in Blood. The live file always wins a conflict. Built by 10 Haiku subagents at low effort, run by a new Opus 5.6 xhigh session. Clang 19 is installed.

**Already done elsewhere:** another session cleared today's blockers by hand and wrote `docs/postmortem/2026-12-24-refresh-config-dir-conflict-prompts.md`. Its last limit, "a future directory state change can reintroduce this failure", is what this plan removes. Its files are uncommitted: do not touch or stage them.

## What it does with each file

First matching row wins. Folders are never compared, only created when a file needs one.

| # | Situation | Action |
|---|---|---|
| 1 | Live path and repo path are the same inode | Nothing |
| 2 | Repo file is empty | Nothing (chezmoi does not create these either) |
| 3 | Repo name uses an attribute other than `dot_ private_ executable_ symlink_ literal_ .tmpl` | Leave live alone, report |
| 4 | Live file is missing | Write it from the repo |
| 5 | Live is a folder, or one side is a symlink and the other a file | Same content: nothing. Otherwise leave live alone, report |
| 6 | Same content | Add a missing execute bit; tighten a `private_` file to owner-only. Ignore every other permission difference |
| 7 | Live file is empty, repo file is not | Write it from the repo |
| 8 | Live is unchanged since the last refresh | Write it from the repo |
| 9 | Live was edited, repo file is a template | Merge the edit into the template (below) |
| 10 | Live was edited | Back up the repo file, copy live into the repo. Never rename the repo file |

**Templates.** Run `git merge-file -p TEMPLATE RENDERED LIVE`. Accept the result only if it exits 0 and renders to exactly the live bytes. Then back up the template and write it. Otherwise leave both alone and report.

**Never renaming (row 10)** also stops `rf` dirtying the repo. Today it renamed `opencode.json` to `private_opencode.json`, a path `tests/test_ai_pace_lanes.py` reads.

**Unchanged from today:** run scripts, externals and removals are skipped. A file deleted from the repo stays in `~`.

## Command

```
bchez [--dry-run] [--plain] [-h|--help] [PATH...]
```
- `PATH`: a live path or a repo source path, file or folder. Limits the run to it.
- `--plain` or `CLI_PLAIN=1`: no emoji.
- `--dry-run`: writes nothing at all, state included.
- Exit: `0` all settled, `1` a file failed (the rest still ran), `2` usage, `3` finished but some live files were left alone.
- Output on stdout, one line per group, at most 3 names, then `+N more`. File contents are never printed.

```
📥 saved 2 live edits to the repo: .config/a.conf, .config/b.conf
🔀 merged 1 live edit into its template: .Xresources
📤 updated 14 files: .codex/references/cli-and-shell.md, assets/x.png, docs/y.md, +11 more
⚠️ left alone .Xresources: edit overlaps template code; merge into /abs/dot_Xresources.tmpl
🔎 3232 files checked in 0.06s
```

## State

- `${XDG_STATE_HOME:-~/.local/state}/bchez/state.json`, mode 0600, written atomically. Lock: `state.lock` beside it, held for the run.
- Missing, unreadable or wrong version: move it aside and rebuild. "Last written" hashes then come from `chezmoi state get-bucket --bucket=entryState` (`contentsSHA256`, keyed by absolute path).
- Backups: `${XDG_STATE_HOME}/refresh-config/backups/run.<ns>/<repo-relative path>`, folder mode 0700. Refuse to run if that resolves inside the repo.
- A cached hash is reused only if size, mtime, ctime and inode match and mtime is over 1 s older than the last state save.

## Contract

Claude commits this first, with every function stubbed, so all shards compile from the start. **Workers fill in bodies and never change a signature.** If one is wrong, stop and report it.

```blood
// types.blood
namespace bchez
@derive(Copy, std.Json) pub enum Kind { File, Link, Template, Unsupported }
@derive(Copy) pub enum Live { Missing, File, Link, Other }
@derive(Copy) pub enum Action { Same, WriteLive, FixMode, Import, MergeTemplate, KeepType, KeepUnsupported }
@derive(Copy) pub enum Outcome { Done, Kept, Raced }
@derive(std.Json) pub struct Entry { target: str, source: str, kind: Kind, exec: bool, owner_only: bool }
@derive(std.Json) pub struct Stamp { len: u64, mtime: i64, ctime: i64, inode: u64, hash: str }
pub struct Snap { live: Live, hash: str, len: u64, mode: u32 }   // hash: SHA-256 hex, or a symlink's text
pub struct Snapped { snap: Snap, stamp: Stamp }
@derive(std.Json) pub struct Record { target: str, last: str, live: Stamp, source: Stamp, rendered: str }
@derive(std.Json) pub struct State { version: u64, saved_at: i64, source_dir: str, config_key: str, tree_key: str, entries: Vec<Entry>, records: Vec<Record> }
pub struct Fault { path: str, what: str }
pub struct Options { dry_run: bool, plain: bool, help: bool, paths: Vec<str> }
pub struct Summary { imported: Vec<str>, merged: Vec<str>, updated: Vec<str>, kept: Vec<Fault>, failed: Vec<Fault>, checked: u64, ns: u64, dry_run: bool }

// decide.blood
pub fn decide(e: Entry, want: Snap, live: Snap, last: str) -> Action
// names.blood
pub fn parse_name(base: str) -> (Kind, bool, bool)          // kind, exec, owner_only
pub fn target_of(source: str) -> str
pub fn list_sources(repo: str) -> Vec<str>
pub fn tree_key(repo: str, sources: Vec<str>) -> str
pub fn duplicates(sources: Vec<str>) -> Vec<str>            // sources to move aside
// catalog.blood
pub fn config_key(home: str) -> str
pub fn source_dir(home: str) -> str
pub fn managed(home: str) -> Vec<Entry>
pub fn render(home: str, targets: Vec<str>) -> Vec<Vec<u8>>
// state.blood
pub fn load_state(path: str) -> Option<State>
pub fn save_state(path: str, s: State)
pub fn parse_seed(json: str) -> Map<str, str>               // absolute path to hash
pub fn seed(home: str) -> Map<str, str>
// snap.blood
pub fn snap_live(path: str, old: Stamp, saved_at: i64) -> Snapped
pub fn snap_source(path: str, kind: Kind, old: Stamp, saved_at: i64) -> Snapped
// live.blood
pub fn write_live(home: str, e: Entry, bytes: [u8], seen: Stamp) -> Outcome
pub fn fix_mode(home: str, e: Entry, seen: Stamp) -> Outcome
// repo.blood
pub fn backup(repo: str, source: str, run_dir: str)
pub fn import_live(home: str, repo: str, e: Entry, run_dir: str, seen: Stamp) -> Outcome
pub fn merge_template(home: str, repo: str, e: Entry, rendered: [u8], run_dir: str, seen: Stamp) -> Outcome
// report.blood
pub fn parse_args(args: Vec<str>, plain_env: bool) -> Options
pub fn lines(s: Summary, plain: bool) -> Vec<str>
pub fn exit_code(s: Summary) -> u8
```
Everything that touches files or processes `fails { Fault }`. The contract commit adds the exact `needs` rows and updates this block if a derive will not compile. `target` is relative to `$HOME`, `source` to the repo. An empty `last` counts as edited, as today.

**Blood calls to use** (0.0.22, signatures in `~/coding/ranger-blood/.ref/blood/std`): `std.crypto.sha256`, `std.sys.Fs.lstat`, `read_link`, `with_lock`, `std.sys.AtomicFile.create(path, mode)` / `write_all` / `commit`, `std.sys.set_file_mode`, `std.sys.command` / `arg` / `in_dir` / `Process.run`, `std.sys.run_batch`. Run child processes in `$HOME`, so a dead working folder cannot break them.

**Read first:** `~/coding/ranger-blood/.ref/blood/skills/blood/SKILL.md`, then `blood guide language`, `ownership`, `effects`, `traps`.

## Prior art

| Source | License | Use |
|---|---|---|
| `twpayne/chezmoi` | MIT | Behavior, and the calls named above |
| `anomalyco/blood` `apps/bhash`, `apps/bfd` | MIT | CLI, hashing and test patterns |

A web search and the Blood repo's app list turned up no Blood version of chezmoi.

## Swarm

Ten workers: `Agent` tool, `model: haiku`, `effort: low`, all started in one message. Each gets its own worktree, `/home/kevin/linux-config/.worktrees/bchez-<shard>`, on branch `swarm/bchez-<shard>`. No two share a file, so all ten can run at once.

The swarm skill caps non-eco workers at 5; Kevin's "10" overrides that. It drops to 5 on a rate limit, or if the 1-minute load passes 12. The ranger-blood swarm is running on this machine too.

For the first eight, files are `tools/bchez/<file>.blood` and `<file>_tests.blood`, and the done-check is `tools/bchez/check tools/bchez/<file>.blood MIN`, ending in `PASS`. Tests come first and must fail against the stub.

| Shard | File, MIN tests | Must prove |
|---|---|---|
| `decide` | `decide`, 13 | One test per row 2-10. Empty `last` means edited. `0755` against `0775` is `Same`. Owner-only `0644` is `FixMode`. Two symlinks with different text follow rows 8 and 10 |
| `source-names` | `names`, 9 | Each attribute; `literal_` ends parsing; unsupported ones flagged. Key changes on add, not on edit. Skips names starting with `.` and `node_modules`. For duplicates, keeps the `private_` source |
| `chezmoi-catalog` | `catalog`, 6 | Parses `chezmoi managed --include files,symlinks --path-style all --format json`. Renders with `chezmoi cat`, 8 at once. chezmoi's error text goes to `Fault.what` only as an exit code, never quoted |
| `state-file` | `state`, 6 | Round trip; corrupt or wrong-version file moved aside; mode 0600; seed from a chezmoi sample |
| `file-snapshots` | `snap`, 7 | Matching stamp skips the read; mtime within 1 s forces a rehash; missing, file, symlink, folder; a `symlink_` source hashes to its trimmed text |
| `live-writes` | `live`, 7 | Existing mode kept, execute added. New files get `0666`/`0777` minus umask, or `0600`/`0700` for `private_`. Parent folders created. Changed since `seen`: `Raced`, nothing written |
| `repo-imports` | `repo`, 8 | Backup bytes equal the old repo bytes. A failed backup leaves the repo file untouched. Repo file never renamed. Clean and overlapping template merges. `Raced` |
| `report-output` | `report`, 8 | Output exactly as shown above, with and without emoji; dry run says "would"; exit codes; unknown flag is usage |

| Shard | Files | Must prove | Done-check |
|---|---|---|---|
| `end-to-end-tests` | `tests/test_bchez.py` | Real chezmoi in a throwaway home, using the launcher from `tests/test_refresh_config_function.sh` (`real_bin`). Every table row; empty leftover source folder; `0700` against `0775` folder; differing duplicates; `PATH` limits; dry run leaves a byte-identical tree; second run makes zero chezmoi calls; two runs at once; unreadable working folder; no file contents printed | `python3 -m pytest -q tests/test_bchez.py --collect-only` lists at least 20 tests. They stay red until Claude wires `main` |
| `fish-cutover` | `refresh-config.fish`, new `refresh-config-chezmoi.fish` (both in `dot_config/fish/functions/`), `scripts/executable_migrate-ai-cli-workflow` line 450, `tests/test_refresh_config_function.sh`, new `tests/test_refresh_config_bchez.sh` using a fake `bchez` | The steps below | `bash tests/test_refresh_config_function.sh && bash tests/test_refresh_config_bchez.sh && python3 -m pytest -q tests/test_cli_emoji_fish.py tests/test_migrate_ai_cli_workflow.py` |

**`fish-cutover` steps.** Move today's body unchanged into `refresh-config-chezmoi`, and point the old test and line 450 at it. The new `refresh-config`:
1. `--chezmoi` as the first argument, or no `bchez` on `PATH`: run `refresh-config-chezmoi` and say so in one line.
2. Run `bchez $argv`. Exit 1 or 2: return it. Exit 3: continue, since the warning is already printed.
3. With `--dry-run` or `--help`, stop here.
4. Run `sync-shortcuts` only if `~/aliases/key_dirs`, `key_files`, `key_aliases` or the script itself is newer than `~/.config/fish/key_abbr.fish`.
5. Source `key_abbr.fish`, print `✅ REFRESH COMPLETE`, return 0.

**Every brief includes:** the worktree path, owned files, everything else forbidden, the done-check, "commit only your files to your branch, never push, never `git stash`", and the report format: status, branch, files, commands with exit codes, risks.

## Order of work

- [x] Planning session: commit this plan as `plans/bchez.md`, open the orchestrator
- [x] Claude: record `git status --short`. Other sessions share this checkout, so stage by path only
- [ ] Claude: contract commit `feat(bchez): add contract, stubs and build script`
  - `tools/bchez/`: `package.blood` (entry `bchez.main`, toolchain `0.0.22`, no dependencies), `types.blood`, stubs, and `check`, modelled on `~/coding/ranger-blood/scripts/check`
  - `scripts/executable_build-bchez`: builds `--release` with `BLOOD_CC=clang-19`, then moves the result over `~/.local/bin/bchez`. Has `--help` and `--dry-run`
  - `.chezmoiignore` gains `tools/`; `.gitignore` gains `/tools/bchez/.blood/`
- [ ] Claude: create the 10 worktrees, start all 10 workers
- [ ] Claude, meanwhile: `main.blood`. Lock, load, scan, decide, act, save, print. `Raced` triggers one more pass. One file's failure is recorded and the rest continue. Duplicates are moved to the backup only after `managed` fails, then it retries once
- [ ] Claude: for each branch, rerun its done-check, read the diff, merge, rerun all `bchez` tests. One retry per shard, then Claude finishes it. `fish-cutover` merges last
- [ ] Claude: `python3 -m pytest -q tests/test_bchez.py` passes with none skipped
- [ ] Claude: live acceptance, then docs, then push. Remove the 10 worktrees and branches

**Docs:** `README.md` (lines 817-835 and 1020), `tasks/lessons.md`, and the 2026-12-24 postmortem once its own session has committed it. In `AGENTS.md`, replace "scoped `chezmoi apply`" with `refresh-config PATH`, after the `skill-audit` gate passes. Files `bchez` writes are not in chezmoi's own records, so a bare `chezmoi apply` can prompt again. Check: `python3 -m pytest -q tests/test_ai_workflow_contract.py`.

## Live acceptance

1. Run `bchez --dry-run`. Read every file it would import into the repo before the first real run.
2. Copy those repo files aside, then run `refresh-config`. `git status` may show only the listed imports.
3. If `private_opencode.json` is still uncommitted and identical to `HEAD:dot_config/opencode/opencode.json`, move it back to its old name. Run `refresh-config` and confirm it stays.
4. `chmod 700 ~/.local/share/applications`, run `refresh-config`: no stop, mode kept. Restore the old mode.
5. Edit a harmless managed file live, run `refresh-config`, confirm the repo copy and the backup. Then undo it.
6. Time 10 runs of each and record the medians here:

| Run | Limit |
|---|---|
| `bchez`, nothing changed | 0.15 s |
| `refresh-config`, nothing changed | 0.5 s |
| `refresh-config`, one repo file edited | 0.5 s |
| `refresh-config`, one file added | 1.5 s |

## Risks

- **Haiku at low effort on a pre-alpha language.** Expect some shards to come back wrong. Small files, stubs that already compile and test-first checks limit the damage, and Claude finishes what fails twice.
- **Ten Haiku workers and an Opus xhigh orchestrator share one Claude 5-hour window.** If it runs out, merged shards are safe, and the checkboxes show where to resume.
- **Blood is pre-alpha.** The version is pinned, and `refresh-config --chezmoi` keeps today's path. Machines without `bchez` use it automatically.
- **Live wins, so an old live edit can undo a newer repo edit.** The repo version is always in the backup folder and named in the output.
- **Imports can bring private values into the repo.** As today, the privacy gate checks them at commit.
- **Rollback:** delete `~/.local/bin/bchez`, or revert the `fish-cutover` merge. chezmoi's own records are never modified.

## Not included

Deploying `aliases/*.tmpl` (kept out of chezmoi on purpose), run scripts, encrypted files, deleting live files, and automatic rebuilds: run `build-bchez` after changing its source.

## Progress and evidence

Filled in as shards land.

### 2026-12-24 17:55, orchestrator stopped by Kevin before the contract commit

Only reading was done. No `tools/bchez/` file, worktree, branch or subagent exists, and nothing live was changed.

**Exact next step:** write the contract commit `feat(bchez): add contract, stubs and build script` (third box in "Order of work"). Start with `tools/bchez/package.blood` and `types.blood`, and get `blood check` to exit 0 before adding the stubs.

`git status --short` at the start, all from other sessions, so never stage these:

```
 M dot_agents/skills/postmortem-memory-fix/references/operational-drift.md
 M dot_agents/skills/postmortem-memory-fix/sources.json
 D dot_config/opencode/opencode.json
?? docs/postmortem/2026-12-24-refresh-config-dir-conflict-prompts.md
?? dot_config/opencode/private_opencode.json
```

Facts found, for the contract:

- `blood` 0.0.22 is at `~/.blood/bin` and is not on the default `PATH`. `clang-19` is `/usr/bin/clang-19`.
- The 1-minute load was 16 to 18 on 12 cores, above this plan's limit of 12. Check `uptime` before starting ten workers; the plan drops to 5 above that.
- `chezmoi managed` now lists 3,237 targets, 8 of them templates. Each value has `absolute`, `sourceAbsolute` and `sourceRelative`.
- `chezmoi execute-template` in 2.61.0 takes template text as arguments or on stdin, and its help lists no option to read a file. `std.sys.Command` has no stdin field, so `merge_template` needs another way to render its candidate.
- `std.sys.set_file_mode` takes an `Fd`, but `AtomicFile.borrow_fd` returns a `BorrowedFd`. std's own tests use `std.os.fchmod(f.borrow_fd().raw_fd(), mode)`, which needs `std.os.Libc`.
- `std.sys.Stat` has `len`, `modified.ns`, `changed.ns`, `inode` and `mode` (a `u16` that includes the file-type bits).
- `.worktrees/` is already ignored through `.git/info/exclude`.
