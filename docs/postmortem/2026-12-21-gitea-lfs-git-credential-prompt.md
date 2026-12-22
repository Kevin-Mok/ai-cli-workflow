# Gitea LFS push prompts for HTTPS credentials

- Date: 2026-12-21
- Repo: `/home/kevin/coding/b-christmas-card-26` (git host `git.kevin-mok.com`, Gitea)
- Status: resolved and verified

## Symptom

`git push` in `b-christmas-card-26` stopped and asked
`Username for 'https://git.kevin-mok.com':` even though the `origin` remote is
SSH (user `git` on `git.kevin-mok.com`, repo `Kevin-Mok/b-christmas-card-26`). Supplying a
username led to a password prompt that rejected the account password.

## Impact

LFS-tracked work could not be pushed from this host without re-entering
credentials. `Gemini Punch` (`451c6b0`) stayed local.

## Evidence

- `git remote -v`: SSH fetch/push URL.
- `git lfs env`: `Endpoint=https://git.kevin-mok.com/Kevin-Mok/b-christmas-card-26.git/info/lfs (auth=basic)`.
  Git LFS derives an HTTPS endpoint from the SSH remote, so the credential
  request came from LFS, not from git transport.
- `git config --list --show-origin`: only `credential.helper=cache --timeout=3600`.
  No credential helper or stored credential existed for `git.kevin-mok.com`.
- `printf 'protocol=https\nhost=git.kevin-mok.com\n\n' | git credential fill`:
  `fatal: could not read Username for 'https://git.kevin-mok.com'`. The
  credential cache had expired (1 hour timeout) and no persistent entry existed.
- `ssh <user>@git.kevin-mok.com git-lfs-authenticate ... download` returned a
  valid token with an `http://` LFS `href`, confirming SSH auth works but the
  LFS client still spoke HTTPS.
- `lfs.url=ssh://...` did not change the resolved endpoint; Git LFS 3.4.1 still
  reported the HTTPS endpoint and failed the same way.
- A Gitea API token already existed in `~/.config/tea/config.yml`; direct
  `GET /api/v1/user` with it returned HTTP 200, and an LFS batch `POST` with
  `-u Kevin-Mok:<token>` returned HTTP 200.

## Root cause

The git remote uses SSH, but Git LFS transfers objects over the host's HTTPS LFS
endpoint with basic auth. Nothing supplied that credential: the global helper
was a 1-hour cache with no host-scoped persistent store, so every LFS push
prompted once the cache was empty.

## Remedy

1. Added a host-scoped persistent helper to `dot_gitconfig.tmpl`:
   `[credential "https://git.kevin-mok.com"] helper = store` (with the empty
   `helper =` reset first).
2. Applied it live with `git config --global credential.https://git.kevin-mok.com.helper store`.
3. Added `scripts/set-gitea-git-credential.sh`, which verifies the Gitea token
   from `~/.config/tea/config.yml` against `/api/v1/user`, then writes one
   `https://Kevin-Mok:<token>@git.kevin-mok.com` line to `~/.git-credentials`
   (mode 600). It supports `--dry-run`, `--no-verify`, `--help` and is
   idempotent.
4. Ran the script to seed the credential (`~/.git-credentials` now holds exactly
   one line for this host).

Note: `~/.gitconfig` is a `migrationPreservedTargets` entry in
`~/.config/chezmoi/chezmoi.toml`, so chezmoi does not apply
`dot_gitconfig.tmpl` to it on this host. The template is the repo record; the
live file was updated in place.

## Verification

- `scripts/set-gitea-git-credential.sh` printed `token verified against git.kevin-mok.com`.
- `stat -c '%a' ~/.git-credentials` = `600`, one line for the host.
- `git push --dry-run` with `GIT_TERMINAL_PROMPT=0` uploaded the LFS object
  (`Uploading LFS objects: 100% (1/1), 3.4 MB`) with no credential prompt.
- Real push succeeded: `203071a..451c6b0 main -> main`, and
  `git status -sb` shows `## main...origin/main`.
- Post-fix silent dry run: `Everything up-to-date`.

## Limits and follow-up

- The credential is a plaintext token in `~/.git-credentials` (mode 600). This
  duplicates the token already stored plaintext in `~/.config/tea/config.yml`.
  Rotating the Gitea token requires re-running
  `scripts/set-gitea-git-credential.sh`.
- Gitea's SSH LFS path is not usable with Git LFS 3.4.1 in this setup, so HTTPS
  basic auth stays required.
- Gitea advertises LFS locking; the client warns that `locksverify` is off. The
  warning is harmless and was left unchanged.
