---
name: work-done
description: Use when asked `work-done` or to summarize commits and work done on GitHub for a day, week, date or date range ("what did I work on", "summarize my commits this week"); not local uncommitted changes, PR review or planning.
---

# Work Done

Summarize the user's GitHub commits for a requested period. Read-only: run no
git mutations, pushes or comments.

## Period

Resolve the requested window to inclusive ISO dates in the user's local
timezone, then state it. `today`/`yesterday` are single dates; `this week` is
Monday through today; `last week` is the previous Monday-Sunday; `last N days`
is N*24h ending now; explicit dates and ranges win. Convert to UTC dates for
the GitHub query and state the conversion. If none is given, default to today
and say so.

## Collect

Use `gh` to confirm the login and search commits authored by the user across
all accessible repositories:

```bash
login=$(gh api user --jq .login)
gh api --method GET --paginate search/commits \
  -f q="author:${login} author-date:${START}..${END}" \
  -f per_page=100 -f sort=author-date -f order=desc \
  --jq '.items[] | [.repository.full_name, .sha, .commit.author.date, (.commit.message | split("\n")[0]), .html_url] | @tsv'
```

For a single repo add `repo:OWNER/NAME` to `q`; for an org add `org:NAME`.
The search requires the commit to exist on GitHub; it does not prove the user
personally ran `git push`. If the request means pushes performed by the user
in the window, check GitHub push events or local reflogs and label that source;
do not silently equate authored and pushed. De-duplicate by full SHA (for
example merged branch and merge commits). Ignore uncommitted local changes and
other authors' commits.

If `gh` is missing or unauthenticated, report the failed precondition and the
exact `gh auth login` fix; do not guess commits. On API or rate-limit errors,
report the error and any complete pages already collected without claiming a
total.

## Summarize

Start with simple local dates like `2026-12-13 to 2026-12-19` (keep the UTC
conversion for the query only), then separate header lines for totals:
`Commits: 12` and `Avg/day: 1.7` (across the window's calendar days). Group by
repository, newest first. Under each repo, use short bullet points for high-level
outcomes: what shipped and why it matters, in plain language a teammate can scan.
Keep it brief and avoid low-level technical details, file names, and per-commit
chains. Link a few representative short SHAs (and PR number when present); keep
important names and counts exact. Do not paste raw commit dumps or Conventional
Commit prefixes unless the user asks for a list. Preserve co-authorship facts
if relevant. If zero commits match, say so and note the scope searched.

## Output

Write the summary to `docs/work-done/<begin>-><end>.md` at the current repo
root (create the directory if missing). Use simplified local timestamps
`YYYYMMDDTHHMMSS` with no colons, joined by `->`, e.g.
`docs/work-done/20261214T000000->20261219T171634.md`. Use inclusive bounds in
the user's local timezone: `000000` at day start and the current local time for
a window ending today. Reply in chat with the file path plus the period and
totals.
