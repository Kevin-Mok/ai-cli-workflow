# Private Jarvis personalities Git repository

## Purpose And Outcome

Version all Jarvis chat personalities (`jarvis`, `me`, `leo`) and Leo state GIFs
in a private Gitea repository under `~/coding`, and point live Jarvis config
paths at that checkout.

## Current Context And Scope

- Public `linux-config` no longer tracks persona content; it resolves persona
  files from the private checkout or config fallback.
- `~/.config/jarvis/personality-me.md` and `personality-leo.md` were untracked
  private 0600 files; `~/.config/jarvis/leo/` held thinking/speaking GIFs.
- `~/coding` is the `cn` shortcut target.
- Private Gitea host: `git.kevin-mok.com`, login `gitea`, owner `Kevin-Mok`.
- In scope: create private repo `Kevin-Mok/jarvis-personalities`, move persona
  files and Leo assets into it, symlink live config paths, set
  `JARVIS_PERSONA_FILE` in `jarvis-bridge.service`, update docs/plan/contract,
  apply service unit, restart/verify Jarvis, commit/push linux-config.
- Out of scope: changing personality content, adding a sync timer, touching
  unrelated dirty work in `linux-config`.

## Assumptions And Decisions

- Repo lives at `~/coding/jarvis-personalities` and stays private.
- Layout: `personas/{jarvis,me,leo}.md`, `assets/leo/*.gif`, `README.md`.
- Live `~/.config/jarvis/personality-{jarvis,me,leo}.md` and
  `~/.config/jarvis/leo` are symlinks into the repo; defaults for `me`,
  `leo`, and `kevin-dialogue` keep working.
- JARVIS default persona moves from the chezmoi-installed public file to the
  private repo through `JARVIS_PERSONA_FILE` in the user service unit.
- `refresh-config` was blocked by pre-existing local drift in
  `~/.config/opencode`; the unit and `contract.md` were applied live with
  scoped `chezmoi apply` instead of overwriting unrelated local changes.

## Checklist

- [x] Record initial state and protected dirty work.
- [x] Create private Gitea repo and local checkout at `~/coding/jarvis-personalities`.
- [x] Move personas and Leo assets into repo; add README and commit.
- [x] Symlink live config paths into repo.
- [x] Add `JARVIS_PERSONA_FILE` to `jarvis-bridge.service`.
- [x] Update `docs/jarvis.md`, `docs/jarvis-mention-chat.md`,
  `dot_local/share/jarvis/contract.md`, plan.
- [x] Verify repo privacy, symlinks, unit env, bridge restart/doctor.
- [x] Commit and push linux-config; record evidence.

## Risks And Rollback

- Pre-existing dirty linux-config work stays untouched and unstaged: `README.md`,
  `docs/smoke-tests.md`, `dot_config/opencode/opencode.json`, ai-pace files,
  untracked `docs/*`, `dot_local/share/jarvis/cap-*`, `os`, `subprocess`, `subprocess`,
  `sys`, `plans/jarvis-twitter-cap-port.md`, `scripts/setup-opendesign.sh`,
  `tests/test_setup_opendesign.py`.
- Moving `~/.config/jarvis/leo` temporarily breaks Leo GIFs if interrupted;
  symlink immediately restores path.
- Rollback: restore regular files from repo into `~/.config/jarvis`, remove
  symlinks, drop service env line, delete local clone/Gitea repo if requested.

## Verification

- `tea repos list --login gitea --limit 200 --output simple | grep jarvis-personalities`
- `git -C ~/coding/jarvis-personalities ls-files && git -C ~/coding/jarvis-personalities ls-remote origin main`
- `ls -l ~/.config/jarvis/personality-*.md ~/.config/jarvis/leo`
- `systemctl --user show jarvis-bridge.service -p Environment`
- `jarvis restart && jarvis doctor --plain` (no missing-persona warnings)

## Progress And Review Notes

- Initial state recorded: no repo existed; live files remained regular files.
- Created private Gitea repo `Kevin-Mok/jarvis-personalities` (API confirmed
  `private: True`, default branch `main`) and pushed initial commit `625fa19`
  with 16 files.
- Live symlinks resolve to `~/coding/jarvis-personalities`; unit environment
  contains `JARVIS_PERSONA_FILE=/home/kevin/.config/jarvis/personality-jarvis.md`.
- `jarvis restart` and `jarvis doctor --plain` passed all 20 checks; journal
  showed bridge start and command sync with no persona warnings.
- Applied `.config/systemd/user/jarvis-bridge.service` and
  `.local/share/jarvis/contract.md` live with scoped `chezmoi apply` and ran
  `systemctl --user daemon-reload`.
