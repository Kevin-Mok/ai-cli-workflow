Status: completed 2026-12-23. Results are in `docs/task-status.md`.

# Extract ai-pace-rust into its own public repo

## Context

Kevin wants the Rust `ai-pace` port shown off as a standalone public repo, in the
style of `Kevin-Mok/fondly`. It currently lives inside `linux-config`
(`Kevin-Mok/ai-cli-workflow`, already public), mixed with unrelated dotfiles.

Decisions made:

- "ai-rune-rust" means `ai-pace-rust`. It does not use Rune, so the repo is
  presented as **Rust only**: no Rune topic, claim or work.
- History: **all 77 commits** that touch the crate, plan, prompt, docs or
  scripts (`bc49651b` to `629454c2`), with original authors, dates and messages.
- The **new repo becomes the only source**. `linux-config` drops its copy; its
  own history is not rewritten.

Target: `~/coding/ai-pace-rust`, `github.com/Kevin-Mok/ai-pace-rust` (name is free), MIT.

## 1. Extract history

Use `git-filter-repo` instead of literal cherry-picks: same commits, but it can
drop unrelated files from the 5 mixed commits and move the crate to the root
without conflicts. It is not installed, so run it from a scratch venv or `uvx`.
Work only in a fresh `git clone --no-local --single-branch` at
`~/coding/ai-pace-rust`; the `linux-config` checkout is never rewritten.

| Keep (old `-rs` and new `-rust` names) | Becomes |
|---|---|
| `ai-pace-rs/`, `ai-pace-rust/` | repo root (`src/`, `tests/`, `Cargo.*`) |
| `scripts/executable_ai-pace-{rs,rust}-{build,bench}` | `scripts/ai-pace-{rs,rust}-{build,bench}` |
| `plans/ai-pace-{rs,rust}.md`, `plans/ai-pace-rust-reload.md` | same path |
| `prompts/ai-pace-{rs,rust}.md` | same path |
| `docs/ai-pace-{rs,rust}.md`, matching `docs/handoffs/2026-12-22-*` | same path |
| `.harness/ai-pace-{rs,rust}/` | same path |

- `--replace-text`: `/home/kevin/` becomes `~/` in every historical text blob.
- Not carried over: `prompts/portfolio-site-ai-pace-rs-benchmark-extension.md`,
  Python `ai-pace`, dotfiles, tags, other branches.

**Gate:** 77 commits; author, date and subject lists match the source; every
path in `git log --name-only` is in the table; every file under `src/`, `tests/`
and `Cargo.*` is byte-identical to `linux-config` HEAD. Stop if any check fails.

## 2. Make it work standalone (new commits on top)

1. **`fix: reload from the standalone checkout`**. Live reload hard-codes
   `<linux-config>/ai-pace-rust/src`.
   - `src/paths.rs`: add a `src_root` field from `AI_PACE_RUST_SRC`, defaulting to
     compile-time `env!("CARGO_MANIFEST_DIR")`.
   - `src/reload.rs`: use `src_root`, root-relative `src/`, `Cargo.toml`,
     `Cargo.lock` and `scripts/ai-pace-rust-build`.
   - Keep `lc` / `AI_PACE_RUST_LC`: `apply.rs` and `main.rs` still use it for
     dotfile config sources.
   - Test first: change `tests/reload.rs` and `tests/paths.rs`, see them fail,
     then fix. Add the field to `Paths` literals in `tests/cache.rs`,
     `claude_cache.rs`, `golden_claude.rs` and any others the compiler reports.
2. **`build: run scripts from the repo root`**. Update repo lookup, manifest and
   binary paths in both scripts. `tests/golden/gen.py` and `gen_write.py` load the
   Python original from `dot_local/bin`; take its root from `AI_PACE_PY_ROOT`,
   default `~/linux-config`. `cargo test` needs no Python.
3. **`docs: add README, license and package metadata`**.
   - `LICENSE` (MIT), `.gitignore` (`/target`, `__pycache__/`), and `description`,
     `license`, `repository` in `Cargo.toml`.
   - `README.md` in Fondly's order: pitch, screenshot, tech stack and why, what it
     does, usage, build, install, how caching works, benchmarks, limitations,
     license. Link the plan and worker prompt as the build record.
   - Benchmarks: quote only recorded numbers or a fresh run, with load and date.
   - Limitations, stated plainly: needs `quota-axi`; lanes, models and Toronto
     time are hard-coded to one setup; write flags are guarded; commit hashes in
     old docs refer to `ai-cli-workflow`.
   - Screenshot comes from golden fixture data with `--at`, never live quota.
   - Update paths in `docs/ai-pace-rust.md`. Leave plans and handoffs as records.

## 3. Publish

1. Run the verification below, then scan the full new history for `/home/kevin`,
   emails, tailnet names, IPs and key patterns, and run `scripts/privacy_gate.py`
   from `linux-config` against the new repo.
2. `gh repo create Kevin-Mok/ai-pace-rust --public --source . --remote origin`,
   push `main`, then set topics: `rust`, `cli`, `terminal`, `dashboard`, `sqlite`,
   `llm`, `ai-tools`, `linux`.
3. Clone from GitHub into scratch and run `cargo test --release` there.

Approving this plan authorizes the public repo creation and push.

## 4. Switch linux-config over

Only after step 3 passes. The existing `opencode.json` edit stays unstaged.

- Run the new repo's build script so `~/.local/bin/ai-pace-rust` comes from it.
  Alt+A, the `ai` shortcut and `scripts/executable_ai-pace-zoom` call the binary
  by name and need no change.
- `git rm` the crate, both scripts, `docs/ai-pace-rust.md`, both plans, the
  prompt, the handoff and `.harness/ai-pace-rust/`. Delete the ignored `target/`
  and its `.gitignore` entry.
- Point `README.md` (about lines 1197-1214) and `docs/smoke-tests.md` (about line
  2475) at the new repo. Add a `docs/task-status.md` entry. Leave older dated
  records alone. Copy this plan to `plans/extract-ai-pace-rust.md`.
- One commit, `refactor(ai-pace-rust): move the port to its own repo`; fetch,
  rebase, push, then `refresh-config`.
- The open dashboard keeps running the old binary; reopen it with Alt+A.

## Verification

- New repo: `cargo test --release`, `cargo build --release`, both scripts'
  `--help`, and `scripts/ai-pace-rust-bench --runs 10` (clears the Rust cache,
  which rebuilds itself).
- `gen.py --check` and `gen_write.py --check` against `linux-config`. If the
  Python source has drifted from its pinned hash, report it; do not regenerate.
- Reload end to end: start the installed binary with `--watch`, touch
  `src/main.rs` in the new repo, confirm a rebuild in
  `~/.cache/ai-pace-rust/reload-build.log` and a re-exec.
- `linux-config`: `python3 -m pytest tests/test_i3_ai_pace_binding.py -q`, the
  postmortem ledger check, and a `git grep` for dangling links to removed files.

## Rollback

Before step 3, delete `~/coding/ai-pace-rust`. After step 4, revert the single
`linux-config` commit and rebuild from there. Making the GitHub repo private or
deleting it is Kevin's call; anything already pushed may have been copied.
