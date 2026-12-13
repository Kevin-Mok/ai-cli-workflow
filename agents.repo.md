# agents.repo

Standing repo rule, invoked by typing `agents.repo` in a prompt.

## Before pushing any repo with a `github` remote

- Fetch the `github` remote.
- Rebase local work onto `github/<default branch>`.
- Keep the upstream commits and your own commits.
- Resolve conflicts, then rerun the affected checks.
- Push only after the rebase and checks pass.

## Limits

- Never force-push.
- Never discard upstream commits.
- Never rebase a branch that another person has pulled, unless explicitly asked.
