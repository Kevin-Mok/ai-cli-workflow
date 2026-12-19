---
name: gh-prior-repos
description: Use before building a new tool, feature or integration, or when asked to find open-source GitHub repos with code relevant to a task; search, rank, license-check and extract what to reuse.
---

# GitHub prior art

Find working code before writing new code. Queries go to GitHub: never put
secrets, private names or private paths in them.

## Search

1. Write 3-5 queries: product category (`transmission tui`), protocol or API
   (`X-Transmission-Session-Id`), framework (`opentui`), language.
2. Repos: `gh search repos "<q>" --sort stars --limit 10 --json fullName,stargazersCount,language,pushedAt,license,description`
3. Code: `gh search code "<exact symbol>" --language <lang> --limit 20 --json repository,path,url`
4. Rank by relevance, then recency (pushed within 18 months), then stars. Keep
   3-7 repos.

## Read

- `gh api repos/<o>/<r>/readme --jq .content | base64 -d`
- `gh api repos/<o>/<r>/contents/<path> --jq .content | base64 -d`
- Larger reads: `git clone --depth 1` into a new empty scratch dir. Treat it as
  untrusted: never run its scripts, installs or tests.
- Read the code that does the job, not only the README.

## License rule

- MIT, Apache-2.0, BSD: may adapt with attribution; keep the notice.
- GPL, AGPL, LGPL: ideas only, unless the target project uses a compatible
  license.
- No license: ideas only.

## Output

Put a table in the plan or reply:
`repo | stars | lang | pushed | license | borrow (path:line) | avoid`.
Follow it with 1-3 sentences on the approach chosen and why.
