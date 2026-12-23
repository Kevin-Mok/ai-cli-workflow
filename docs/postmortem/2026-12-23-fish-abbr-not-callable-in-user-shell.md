# A shipped fish abbreviation was not callable in the user's shell

Adding the `chrome` fish abbreviation for `google-chrome-stable` looked
verifiable in a fresh process, but the copy-pasted command the user was told to
run failed twice with `Command 'chrome' not found`. The abbreviation was never
a callable command.

- Date: 2026-12-23
- Status: verified_fix (runtime scope; the user's already-open terminal was not re-typed)
- Root-cause confidence: confirmed
- Component: `aliases/key_aliases.tmpl` abbreviation deploy, `dot_config/fish/functions/chrome.fish`
- Scope: fish shortcuts handed to a user as copy-paste commands

## Symptom

After `chrome "google-chrome-stable"` was added and deployed, this ran in the
user's existing Downloads shell:

```text
[I] kevin@ubuntu-h7 ~/Downloads> chrome "file:///tmp/opencode/zipcheck/christmas-card-26/index.html"
Command 'chrome' not found, did you mean: ...
```

The same line failed again after the three-strike explanation and before any
fix, from the same prompt.

## Impact

Two user round-trips were spent on a shortcut that could never behave like the
command the agent published. The GUI browser check itself was already complete;
only the handoff command was broken.

## Lookup before remediation

- Query: `fish abbreviation not expanded pasted command not found` and
  `fish abbr existing shell`.
- Match: none. Top results were unrelated fixture/ordering findings
  (`local-audio-fixture-marker-ordering`, plus login/startup findings); neither
  applies to fish input expansion.
- Permanent-fix registry: no stored script covers fish abbreviation
  callability.
- Diagnostic evidence before the fix: `abbr --list` in a fresh interactive fish
  contained `chrome`; `grep 'abbr chrome' ~/.config/fish/key_abbr.fish` showed
  the generated line; `check-fish-abbr chrome google-chrome-stable` passed; a
  pty-driven interactive fish expanded typed `chrome ` to
  `google-chrome-stable` and ran it. The user's failing prompt was older than
  the 14:46 deploy and its input was a bracketed paste, which fish does not
  expand.

## Root cause

Two independent, ordinary fish semantics:

1. `abbr` expands only typed input at an interactive prompt; paste and
   non-interactive invocation never expand it.
2. `abbr` definitions load at shell startup, so a shell opened before the
   deploy never has the new abbreviation.

The helper's checker starts a fresh fish and types the name, so it correctly
reported working abbreviation text while the shipped command still was not
callable.

## Resolution

Add a real autoloading function so the literal, pasted command works in any
already-running fish: `dot_config/fish/functions/chrome.fish`:

```fish
function chrome
	google-chrome-stable $argv
end
```

Fish autoloads functions from `~/.config/fish/functions` at call time, so no
restart or reload is required. The live deploy was scoped with
`chezmoi apply ~/.config/fish/functions/chrome.fish`; the abbreviation remains
for typed expansion, and the function covers paste and literal use.

The abbreviation deploy itself also needed a manual live insert: rendering the
template with `chezmoi execute-template` resolves this repo's sanitized data to
`/home/example` paths and reorders pre-existing live lines, so only the new
line was inserted into `~/aliases/key_aliases` and `sync-shortcuts` was rerun.

## Verification

- `functions -q chrome; and functions chrome` resolves in a fresh fish and
  shows the body defined in `dot_config/fish/functions/chrome.fish`.
- `chrome --version` ran the function and printed
  `Google Chrome 159.0.8154.112`.
- `check-fish-abbr chrome google-chrome-stable` stayed PASS for typed
  expansion.

## Limitations

The user's original terminal was not re-typed in place; autoload behavior was
verified from a separate fresh fish process. Whether a given shell had already
cached a failed command lookup is not tested here. Abbreviations handed to a
user as commands should always ship with a callable function or executable.
