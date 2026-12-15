# Volume toggle verification touched live state

## Symptom and impact

- A live middle-click test ran the old installed block, which set desktop volume to 15%.
- Three existing emoji tests failed after install, showing the headphone icon.

## Evidence

- `refresh-config` had skipped `~/.config/i3blocks` and `~/.config/i3/config` (not managed by chezmoi on this host).
- The emoji tests sourced the block with the real `HOME`, so they ran the installed jack helper.

## Resolution

Fixed 2026-12-15.

- Restored desktop volume to 54%; installed the block after confirming the live copy matched `HEAD`.
- Set `HOME=/nonexistent` in the affected tests; 47 related tests pass.

## Follow-up

Compare the installed file with source before a live test that changes audio.
