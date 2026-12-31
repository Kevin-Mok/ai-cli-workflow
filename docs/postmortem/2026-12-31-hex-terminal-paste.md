# Hex dictation pasted only into Discord, not terminals or Vim

Reported: Hex dictation landed in the Discord message box but nothing appeared
in a terminal or in Vim run from that terminal.

## Lookup record

- Query: `postmortem_memory.py search "hex dictation terminal paste Ctrl+V"` and
  `search "paste terminal"` against the tracked skill knowledge.
- Result: no matching finding; the helper returned only an unrelated stale
  anchor error (`local-backup-restore-stdin-confirmation`). No stored
  permanent fix applied; this report is the first record for the symptom, so
  the fix used the current Hex CLI and upstream docs as its reproducer.

## Evidence

- `hex settings list` showed `paste_with_shift false`: Hex pasted with
  `Ctrl+V` for every app.
- Hex 3.9.1's own strings carry the two paste keys (`Ctrl+V` and
  `Ctrl+Shift+V`) and the setting description "Paste with Ctrl-Shift-V for
  terminals (Linux and Windows)".
- Upstream Hex docs (`docs/linux.md`) say "Pasting into a terminal needs
  **Terminal paste** (Ctrl+Shift+V) unless the terminal accepts Ctrl+V", and
  issue [#848](https://github.com/anomalyco/hex/issues/848) names Kitty as a
  terminal that ignores `Ctrl+V`.
- End-to-end GUI probing from the agent session was not possible: synthetic
  XTEST typing reached neither a focused kitty nor a focused xterm
  (`bytes=0`, focus verified by window name). Kevin then dictated with the
  normal shortcut into a terminal and Vim and the text landed, confirming the
  repair live.

## Cause

Hex pastes dictations with `Ctrl+V`. Chromium-style apps such as Discord paste
on that key, while kitty reads `Ctrl+V` as literal-next and Vim/Nvim inherit
the terminal's behaviour, so the transcript was dropped silently.

## Remedy

Enabled Hex's Terminal paste setting (`paste_with_shift`), so dictation pastes
with `Ctrl+Shift+V`. Applied live with `hex settings set paste_with_shift true`
and captured as the idempotent repo script
`scripts/executable_fix-hex-terminal-paste` (`--dry-run` supported).

## Verification

- `hex settings get paste_with_shift` reads `true`.
- `scripts/executable_fix-hex-terminal-paste --dry-run`,
  `scripts/executable_fix-hex-terminal-paste` and `--json` all exit `0` and
  report the setting already on against the real Hex.
- `python3 -m unittest tests.test_fix_hex_terminal_paste`: 12 tests pass (help,
  usage error, missing Hex, already on, applied, dry run, refusal, Hex down and
  start, failed start, JSON, plain, quiet).

## Follow-up

- Terminal paste is global: an app that rejects `Ctrl+Shift+V` needs it off
  again. Labs › Transform typed text refuses while it is on, because its
  `Ctrl+V` becomes `Ctrl+Shift+V`.

## Ledger record

- Finding `local-hex-terminal-paste-keeps-dictation`, status
  `activation_pending`, confidence `supported`, verification scope `code`,
  reference `references/operational-drift.md#local-hex-terminal-paste-keeps-dictation`;
  the report hash and reciprocal links are in `sources.json`.
- No `permanent-fixes.json` entry: the registry stores scripts inside the skill
  directory, while this fix lives once in `scripts/executable_fix-hex-terminal-paste`
  and reruns safely; a second copy would drift.
- `check` also still reports the pre-existing, unrelated missing anchor
  `local-backup-restore-stdin-confirmation`; that ledger defect is untouched.
