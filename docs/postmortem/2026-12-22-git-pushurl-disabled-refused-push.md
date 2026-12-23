# Postmortem: pushes silently refused by a `DISABLED` push URL

An `origin` push URL set to the literal string `DISABLED` made every push fail
with an authentication-style error while fetch worked. Fixed by unsetting the
override and pushing `402a717..ef0fb8d`.

Status: resolved.

## Symptom and impact

- `git push origin main` printed `fatal: Could not read from remote repository.`
  and `Please make sure you have the correct access rights and the repository exists`.
- Two commits in `~/coding/fondly` (`a2d25e2`, `ef0fb8d`) stayed local and were
  reported as "not pushed" for several rounds.
- Fetch and `git ls-remote` against the same remote kept working, so the failure
  looked like an SSH/auth problem rather than a deliberate local block.

## Evidence

- `git remote -v`: the fetch URL was the project's GitHub SSH URL; the push
  URL was the literal string `DISABLED`.
- `git config --get remote.origin.pushurl` printed `DISABLED`.
- `git ls-remote origin refs/heads/main` returned
  `402a717db9438a07f1b76c04c9ce3761c6a48200`, proving transport and auth were fine.
- The push failure message is identical whether the URL is unreachable or the
  URL string is not a URL at all.

## Cause

A `remote.origin.pushurl` override had been set to `DISABLED`, a local guard
against pushing that repository. Git treats that value as a repository it cannot
read, and reports it through the same line as a broken remote, so the guard was
invisible from the push output alone.

## Remedy

- `git config --get remote.origin.pushurl` first whenever fetch works but push
  refuses, before touching SSH agents, keys or credentials.
- After operator authorization, `git config --unset remote.origin.pushurl`, then
  confirm `git remote -v` lists the intended URL for both fetch and push.
- Fetch, rebase, run the privacy gate, then push normally.

## Verification

- `git remote -v` after the unset: one GitHub SSH URL listed for both fetch
  and push.
- `~/linux-config/scripts/executable_privacy-gate --repo /home/kevin/coding/fondly check`
  returned PASS.
- `git push origin main` reported `402a717..ef0fb8d main -> main`, and
  `git ls-remote origin refs/heads/main` returned `ef0fb8d`.

## Remaining limits

- The `DISABLED` override was deliberate operator configuration. An agent must
  not unset it unasked; only the user's push request authorizes it.
- This incident covers local config overrides, not an absent SSH key or a
  remote-side permission denial, which can produce the same message.
