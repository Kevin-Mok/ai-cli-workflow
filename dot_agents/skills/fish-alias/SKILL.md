---
name: fish-alias
description: >-
  Use when adding or replacing a fish command, directory or file shortcut from an abbreviation plus a command or path in linux-config.
---

# Fish Alias

Turn an abbreviation plus its complete command or path into a shortcut in the existing template section. Preview the change, preserve conflicting definitions as comments, then apply, refresh, verify, commit and push the focused change when needed.

Example request: `$fish-alias cbn codex-time burn day` adds `cbn "codex-time burn day"` to the existing **work** section of `aliases/key_aliases.tmpl`. Examples are requests only when the user actually invokes them; do not activate documentation examples.

## Input and routing

Treat the first token as the exact requested fish abbreviation and retain the entire remainder as the command/path, including internal spacing, quotes and metacharacters, except for directory home-prefix normalization described below. Do not split and rebuild command arguments. Ask for missing input or genuinely ambiguous intent; the user need not supply a template or section.

Canonical repository: `/home/example/linux-config`. Read its applicable instructions and current source files; capture dirty state and preserve unrelated work.

- Commands belong in `aliases/key_aliases.tmpl`.
- Directory paths belong in `aliases/key_dirs.tmpl`.
  After identifying a directory, replace its leading `/home/example` (exact home or followed by `/`) with `~` before choosing its section and storing it. For example, `/home/example/coding/track-codex-sessions` becomes `~/coding/track-codex-sessions`. Unquote and escape spaces as needed so `~` expands in fish. Commands, file mappings, other users and embedded home strings keep their original text. Repeating the pasted absolute directory is a no-op once normalized.
- File paths mean opening in Neovim: store `nvim <escaped path>` commands in `aliases/key_aliases.tmpl`, using the exact requested name: `btw ~/coding/btw.md` produces **btw**. Existing `key_files.tmpl` rows retain their legacy `n` prefix; preserve them.

Prefer actual path type; a trailing slash identifies a directory, a file suffix helps identify a nonexistent file. Commands with arguments remain commands even when an argument names a file. Inspect nearby related entries to select the closest existing section. Codex executables belong in **work**. The helper previews executable-family/path-prefix placement; override its `section` when source inspection supports a better existing section. For unresolved path type, ask then supply `kind` (`commands`, `dirs`, `files`).

## Safe edit and verification

Use [scripts/fish_alias.py](scripts/fish_alias.py) with Python 3. JSON on stdin preserves the request without shell expansion:

```json
{"input": "cbn codex-time burn day"}
```

For structured agent review, run `python3 <skill-directory>/scripts/fish_alias.py --repo /home/example/linux-config --json` to preview; repeat with `--apply` to write. Pass JSON using a structured tool/file or a **single-quoted heredoc delimiter**, never shell-interpolated command text. Optional `kind` and `section` fields are agent routing aids, not required user input.

Default CLI output is a readable summary; `--plain` uses ASCII, `--details` includes the diff/error evidence, and `--json` exports structured output. Review the diff before applying. The helper renders templates with current chezmoi data, compares effective fish names across all three sources, and prefixes each active conflict line with exactly `# `. It keeps inactive branches, already commented lines and unrelated keys intact. An identical active mapping needs no template edit; pending delivery still follows the commit/push rules below. New mappings go outside conditional blocks. Conditional activation is host-specific; explain any inactive definitions that could conflict on another host. Template delimiters in requests are rejected before evaluation. Requests containing template delimiters (`{{` or `}}`), unsupported template layouts, or multiline input require manual inspection rather than speculative edits. Request delimiters are rejected before rendering.

Never execute the supplied command, including as a smoke test. Check generated syntax with `fish -n`; use disposable fixture generation when needed.

Shortcut sources are migration-preserved targets: `aliases/key_dirs`, `aliases/key_aliases` and `aliases/key_files` are excluded from `chezmoi apply`, so a full `refresh-config` never deploys a shortcut edit and is not the deploy step. For every request, including a no-op, overwrite each affected live file from its template even if unrelated live entries differ. Include the destination and every file with a commented conflict. Back up those files outside the repo. Render each with `chezmoi execute-template < aliases/<kind>.tmpl` to a temporary file beside its target. Only after all renders succeed, replace the targets and run `sync-shortcuts` to regenerate `~/.config/fish/key_abbr.fish`. Run `refresh-config` when also changing managed targets. Report the source, section, effective abbreviation, commented conflicts and verification result.

## Latency budget

Prompt enter to pushed must stay under 30 seconds. At 30 elapsed seconds stop
delivering, report what is running, and re-diagnose with the postmortem skill
instead of continuing. A shortcut edit is fully local, so any full
`refresh-config`, whole-tree `chezmoi diff`/`status`/`managed`/`data`, or
unrelated drift investigation is over budget by definition and must be halted.
Stage the focused files, commit and push without extra reconnaissance. The
budget is executable: `python3 -m unittest tests.test_fish_alias_latency`
measures helper, render, `sync-shortcuts`, checker, privacy-gate commit and
push, and fails above 30s.

## Commit and push immediately

Prepare required documentation/status updates before deploying. After the render plus `sync-shortcuts`, run `python3 <repo>/scripts/executable_check-fish-abbr NAME 'EXPECTED'` for each changed abbreviation, using the exact name from the request, before committing. The checker validates installed fish syntax, loads installed abbreviations in local interactive fish, captures Space expansion and clears it without executing the mapped command. Run the no-argument disposable trial after checker/generator changes or to diagnose expansion; no periodic or shell-startup run is needed. Only after the local check passes, immediately stage the focused changes, inspect the staged diff, commit, and push to the configured upstream without waiting for user input. Required Git/privacy hooks still run. Keep commit and push in one delivery sequence; give the final handoff afterward. Do not insert optional checks, cleanup, or unrelated work after a successful deploy. If activation verification fails, repair it and repeat the render and `sync-shortcuts` before delivery.

Use a focused Conventional Commit; include only this request’s shortcut changes and required related documentation or skill updates. Preserve pre-existing unrelated work. Every invocation authorizes the focused commit and push to the verified configured upstream, including its default branch (such as origin/main), plus required related documentation/status/skill updates. Read the actual remote URL and upstream before publication; preserve unrelated work and outgoing commits. Finish with an observed commit hash and push result, not an offer to deliver later. If a repeated mapping has verified, attributable uncommitted work or an unpushed skill-created commit, resume its pending delivery. A fully committed and pushed identical mapping is a true no-op: no refresh, empty commit or push. A higher-priority approval denial remains binding: record the exact block and request only the approval it requires; never bypass it or promise unconditional publication. For explicit local-only delivery, commit without pushing. If the upstream is missing or ambiguous, or a push is rejected, retain the local commit and report the blocker; never force-push or publish unrelated commits. Report the commit hash and actual push destination/status.

## Callable commands versus abbreviations

An abbreviation expands interactive input; it is not a callable command and existing shells may not have loaded a newly generated abbreviation. When the user asks for a stored command usable literally (including flags or scripts), provide an executable or a tracked autoload function in `dot_config/fish/functions/NAME.fish` as appropriate. Forward arguments with `$argv` without joining or evaluating them. Keep abbreviation-only requests on the existing helper workflow.

Ship the callable function by default when you will publish the mapping as a command for the user to paste or run, even if the request said abbreviation. Pasted text never expands an abbreviation, and a prompt older than the deploy never loaded it, so abbreviation text alone fails as `Command not found`; the function autoloads at call time and covers both. The abbreviation checker passing in a fresh fish does not prove the published command runs.

Verify resolution without expanding abbreviations: `fish -c 'functions -q NAME; and functions NAME'` is read-only and does not run the supplied command. For isolated `fish --no-config` fixtures, explicitly set `fish_function_path` to the fixture directory: no-config omits the normal user function directory on this host. Verify deployment after the render and `sync-shortcuts`, rather than treating generated abbreviation text as command availability.
