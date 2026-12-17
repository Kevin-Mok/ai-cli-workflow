# Firstmate-free résumé feedback loop + PheedLoop e2e test

## Context

Firstmate was archived on 2026-12-16 (lc `264e569`). It was the coordinator that ran the résumé
author→reviewer loop on job-search PRs. PR #26 (PheedLoop, req 49014) shows the loop's protocol:
- the author posts `<!-- fm-author rev=N -->` comments (revs 11 and 12);
- the reviewer posts `<!-- fm-reviewer rev=N -->` COMMENT reviews pinned to the head commit (revs 11–13, scores 6, 4 and 7);
- the loop ends on `VERDICT: ACCEPT`.

Nothing in lc drives that loop now:
- `fm-pr-comment-webhook` still hands notes to `~/coding/firstmate/bin/fm-inbox.sh`.
- `fm-resume-e2e` tests only one tailoring pass, with no review round.
- `fm-resume-e2e` reads its inputs from `~/coding/firstmate/data/...`.

Goal: add a small loop driver in lc, plus an e2e test with two tiers that uses PR #26 as test data:
- **Hermetic tier:** stubbed calls, runs in CI at $0.
- **Live tier:** opt-in, runs against a throwaway draft PR.

Decisions (user, 2026-12-16):
- Build the driver and the test together.
- Use both test tiers.
- Fixtures go in the private job-search repo, because lc is public.

## Approach

### 1. Fixtures → job-search repo (private)

`/home/kevin/coding/job-search-discord-mvp/test/fixtures/pheedloop-49014/`:
- `posting.txt`: from `firstmate/data/2026-12-11-resume-recruiter-night/cases/pheedloop-49014/official-description.txt`
- `resume.tex`: from `firstmate/data/pheedloop-rev13/rev-13/resume.tex`
- `comments.json`: the `issues/26/comments` API response (author revs 11–12), trimmed to `body`, `user.login`, `html_url`
- `reviews.json`: the `pulls/26/reviews` API response (reviewer revs 11–13), trimmed to `body`, `commit_id` and `state`
- `README.md`: names the source PR and the date captured, and says the fixtures are frozen

The bullet bank already lives in that repo at `content/resume-bullet-bank.md`; reuse it.

Before staging, inspect the repo's dirty state: `docs/resume-pr-review.md` is modified and `content/reusable_r_sum_bullet_bank.md` is untracked. Leave both alone.

### 2. Loop driver: `dot_local/bin/executable_fm-resume-loop` (lc, Python, about 200 lines)

Usage: `fm-resume-loop --repo OWNER/REPO --pr N --workdir DIR [--rounds 2] [--dry-run] [--state FILE]`

Each round does the following:
1. **Read state.** Fetch the PR head SHA and the latest `fm-author` / `fm-reviewer` revision numbers with `gh api`.
   - If the newest marker is an author revision, go to step 3.
   - If the newest marker is a reviewer revision with `VERDICT: ACCEPT`, stop and exit 0.
   - Otherwise go to step 2.
2. **Author slice.** Start a fresh `fm-model-router --run` opencode process.
   - Input: the numbered review points, `resume.tex` and the bullet bank.
   - Gate: `pdflatex` twice, then `pdfinfo` must report `Pages: 1`, then `pdftoppm` renders the preview PNG.
   - On a passing gate, commit and push the same branch, then post `<!-- fm-author rev=N+1 -->` with a numbered "answers to review" body.
   - The PNG stays local: record its sha256 in the body, never upload it.
3. **Reviewer.** Run `fm-plan-review` (Claude Sonnet medium via the flat-rate `claude` CLI) on the posting, the résumé text and the preview PNG.
   - The prompt requires the first line `Score: N/10` and the line `VERDICT: ACCEPT|CHANGES`.
   - The prompt keeps the metric-preservation rule from `docs/resume-pr-review.md`.
   - Post the result as a COMMENT review pinned to the verified head SHA, marked `<!-- fm-reviewer rev=N -->`.
4. **Round cap.** Stop at `--rounds`. Default 2, per the repo rule "at most 2 review rounds, then hold for Kevin". Exit 3 means "held".

Reuse rather than rewrite:
- Marker constants and the parse logic: import from `fm-pr-comment-webhook`, which defines `AUTHOR_MARKER`, `REVIEWER_MARKER` and `FIX_MARKER`.
- Model routing: `fm-model-router`.
- The reviewer call: `fm-plan-review`.
- The slice prompt and the one-page gate: copy the slice-02 prompt pattern from `fm-resume-e2e`.

`--dry-run` prints the comments the driver would post and makes no GitHub writes.

### 3. Repoint the webhook

In `fm-pr-comment-webhook`, replace the `fm-inbox.sh note` call with `fm-resume-loop --repo R --pr N` (one round).
- Keep `--fm-home` working as a deprecated alias so the old flag does not error. It has no effect.
- Delivery-id dedupe moves into the driver's `--state` file, a JSON file holding the set of processed delivery ids.

### 4. Hermetic test: `tests/test_fm_resume_loop.py` (lc, unittest, same style as `tests/test_fm_plan_review.py`)

- Load the fixtures from `$JOB_SEARCH_REPO/test/fixtures/pheedloop-49014`. The test calls `skipUnless` that path exists, so it skips cleanly in public CI.
- Stub `gh`, opencode, `pdflatex` and `fm-plan-review` with a fake `subprocess.run` that serves the PR #26 data in sequence.

Cases:
1. **Routing.** Replaying the PR #26 history routes the next step correctly:
   - after reviewer rev 13 with no ACCEPT, the next step is the author with rev 14;
   - after an author marker, the next step is the reviewer.
2. **Accept stops the loop.** When the stub reviewer returns `VERDICT: ACCEPT`, the loop exits 0 and posts nothing more.
3. **Round cap.** With `--rounds 2`, a reviewer that always returns CHANGES leads to exit 3 (held) after two author/reviewer pairs.
4. **Failed gate.** When the stub `pdfinfo` reports `Pages: 2`, the driver posts no author comment, does not push, and exits non-zero.
5. **Reviewer pinned to head.** The reviewer's `commit_id` equals the stubbed head SHA.
6. **Dedupe.** A replayed webhook delivery id does not queue a second round.
7. **Format guard.** Every reviewer body in `reviews.json` parses for marker and revision number. The test fails if the format drifts.

### 5. Live tier: extend `fm-resume-e2e` with `--loop`

- Open a throwaway **draft** PR in the private job-search repo. Its branch is `e2e-loop-<ts>`, built from the fixture tex and posting.
- Run `fm-resume-loop --rounds 1`, then assert all of the following with `gh api`:
  - one `fm-author` comment exists;
  - one `fm-reviewer` review exists, pinned to the head SHA;
  - the review contains `Score: N/10`.
- On exit, a trap closes the PR and deletes the remote branch, unless `--keep` is passed.
- Repoint the `--job` and `--tex` defaults from the firstmate paths to the fixture directory.

### 6. Docs and plan

- Add an lc plan at `plans/resume-feedback-loop-e2e.md`, copied from this file.
- `docs/firstmate.md`: add a short "Résumé loop after Firstmate" section that points to `fm-resume-loop`.
- `docs/smoke-tests.md`: add a live-tier entry.
- job-search `docs/resume-pr-review.md`: replace "run by Firstmate" with `fm-resume-loop`, but only once the user's pending edit to that file is committed. Otherwise list the change as a follow-up.
- Run `refresh-config` after adding the new `executable_` file.

## Files

| Repo | Path | Change |
|---|---|---|
| lc | `dot_local/bin/executable_fm-resume-loop` | new |
| lc | `dot_local/bin/executable_fm-pr-comment-webhook` | call driver instead of fm-inbox |
| lc | `dot_local/bin/executable_fm-resume-e2e` | `--loop`, fixture defaults |
| lc | `tests/test_fm_resume_loop.py` | new |
| lc | `plans/resume-feedback-loop-e2e.md`, `docs/firstmate.md`, `docs/smoke-tests.md` | docs |
| job-search | `test/fixtures/pheedloop-49014/*` | new fixtures |

## Order (TDD)

1. Write the fixtures.
2. Write `test_fm_resume_loop.py` and confirm it fails because the driver module does not exist yet.
3. Write the driver until the test passes.
4. Change the webhook, then rerun `tests/test_fm_pr_comment_webhook`-style replay checks, if any exist.
5. Add the `fm-resume-e2e --loop` live run.
6. Update the docs, then run `rf`.
7. Commit per repo: one focused commit each, with fetch, rebase and push as the repo rules require.

## Verification

- `python3 -m unittest tests/test_fm_resume_loop.py tests/test_fm_plan_review.py -v` passes.
  With `JOB_SEARCH_REPO` unset, the new test reports as skipped, not failed.
- `fm-resume-loop --repo Kevin-Mok/job-search-discord-mvp --pr 26 --workdir /tmp/x --dry-run` prints a rev 14 author plan, because the last marker is reviewer rev 13 with CHANGES. It makes no writes.
- `fm-resume-e2e --loop` exits 0. The scorecard shows the loop stage PASS, the draft PR closed and the branch deleted.
- `fm-pr-comment-webhook --replay pull_request_review <reviews.json item> --repo …` invokes the driver, not `fm-inbox.sh`.

## Risks

- Live tier uses the flat-rate Claude Code subscription (Claude Sonnet medium reviewer) and opencode quota, with no API keys. It is opt-in only and never runs in CI.
- PR #26 itself is never written to: the live run uses a throwaway draft PR, and the dry-run is read-only.
- `gh` cannot upload PNG attachments. Author comments therefore carry a hash, not an image. This differs from the PR #26 history and is intentional: `resume-pr-review.md` keeps PNGs off GitHub.
- The firstmate data directory must still exist for the one-time fixture copy. Confirmed present on 2026-12-16.

## Progress (2026-12-16)

- [x] Fixtures, hermetic test (RED then 8/8 GREEN), driver, webhook, `--loop`, docs.
- [x] Live `fm-resume-e2e --loop`: 6/6 PASS on draft PR #28 (held after 2 rounds), PR closed, branch deleted.
- [x] Author prompt guard for invented baselines; see `docs/postmortem/2026-12-16-resume-loop-invented-baselines.md`.

Changes from the plan:

- The driver records file hashes on the PR branch through the GitHub contents API; `resume.tex` is never committed,
  matching PR #26.
- The reviewer reply's first line is `Score: N/10 · summary`; the driver builds the `**Claude Sonnet medium · Revision N** ` header.
- The round cap counts reviews per PR in the state file, so webhook events cannot loop forever.
- A PR without markers is ignored unless `--start` is passed.
- Markers live only in the driver; the webhook no longer needs them.

## API removal + reusable-bank initial test (2026-12-16)

- [x] Replaced `fm-plan-review` API clients (Gemini Neon, Anthropic Fable) with the flat-rate `claude --model sonnet --effort medium --print` CLI; no API keys or `keys.env`.
- [x] `fm-resume-loop` uses `fm-plan-review` (no `--mode neon`), reviewer header `**Claude Sonnet medium · ...**`.
- [x] `fm-verify-keys` guards the fish `ANTHROPIC_API_KEY` and smoke-tests Claude Sonnet medium with no key bootstrap/billing probe.
- [x] `fm-resume-e2e --loop` copies `content/reusable_r_sum_bullet_bank.md` as `bank.md` and runs the throwaway live loop test with Claude Sonnet medium.
- [x] Updated tests, docs, `coordinated-plan` skill, and appended the routing change to `feedback.log`.

## 1214 author + attached previews (2026-12-16)

- [x] `fm-resume-loop --author-model MODEL` runs author edits with `opencode run --archived -m MODEL --title "resume loop author" --auto <prompt>` instead of `fm-model-router`.
- [x] `fm-resume-loop --attach-previews` commits each rendered revision PNG to `review-cases/previews/rev-N.png`, embeds `https://github.com/OWNER/REPO/blob/<commit-sha>/review-cases/previews/rev-N.png?raw=true` in the author comment, and always saves `<workdir>/previews/rev-N.png`.
- [x] Record path selection prefers a `review-cases/*.md` file so preview PNGs do not hijack the record.
- [x] `fm-resume-e2e --loop --bank FILE` defaults to `content/reusable_r_sum_bullet_bank.md`, uses 1214 as author, enables preview attachment, asserts embedded screenshots and committed PNGs, and copies previews into the artifact directory.
- [x] Private-repo preview embedding is an explicit `--attach-previews` opt-in; docs no longer claim previews never touch GitHub.
