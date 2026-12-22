# pass edit hung on a stale pinentry, plus expired default-key warning

## Symptom

`pass edit finances/visa` printed `gpg: all values passed to '--default-key'
ignored` and then never opened an editor. The terminal stayed blocked until
Ctrl-C. `pass show technology/coding/gitea-official` from earlier the same day
had also hung and was still running.

## Evidence

- `ps` showed two hung decrypts: `pass show technology/coding/gitea-official`
  (11h, pid 530722 tree) and `pass edit finances/visa` (44s), each with a
  `gpg -d ... --use-agent` child.
- One `pinentry-curses --display :1` (pid 530741), child of gpg-agent pid 95861
  and started with the 11h process, had no controlling terminal left. gpg-agent
  serves one pinentry at a time, so every later decrypt queued behind it: the
  newer `gpg -d` reported `public key decryption failed: Timeout` /
  `decryption failed: Timeout`.
- `~/.gnupg/gpg.conf` had `default-key 7FF2...40788528`, a pass key that expired
  2025-03-27. `gpg -K` showed four expired pass keys; the active one is
  `583EEDEE...3F429A` (expires 2027-03-20) and matches `.gpg-id`.
- Two stale `finances/*.gpg.tmp.*` files from 2025 were leftovers of earlier
  interrupted `pass insert` runs.

## Root cause

Two independent faults. The hang was an orphaned `pinentry-curses` with no tty
holding gpg-agent's single pinentry slot after its parent `pass` was killed.
The text warning was a separate config fault: an expired `default-key` makes
GnuPG 2.4 discard it and fall back, which reads as `all values passed to
'--default-key' ignored`. The warning did not cause the hang.

## Resolution

- Killed the stale pass/gpg/pinentry tree, then `gpgconf --kill gpg-agent`;
  a fresh agent started on demand (pid 815847).
- Repointed `default-key` in `~/.gnupg/gpg.conf` to
  `583EEDEE29A53A62C4DA2DB3FCED99D26E3F429A` after backing up the file to
  `/tmp/opencode/gpg.conf.bak.*`.
- Reusable repair script:
  `dot_agents/skills/postmortem-memory-fix/scripts/executable_fix-gpg-agent-pinentry-stuck.sh`
  (detects and clears the orphan, restarts the agent; `--dry-run` supported).

## Status

Verified at runtime. `pgrep -a pinentry` was clean, `gpg-connect-agent
'KEYINFO --list'` answered, `gpg --list-packets finances/visa.gpg` printed
`using "583EEDEE..." as default secret key for signing` with no ignored-default
warning, and the user confirmed the pinentry TUI appeared and the edit opened.
Not done: optional switch to `pinentry-gnome3`, deletion of stale
`finances/*.gpg.tmp.*` and `~/.gnupg/.#lk*` debris.
