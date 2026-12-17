# Résumé gauntlet loop: no "about", 1214 workers, Opus-reviewed passes

## Context

PR #26 (PheedLoop) and PR #30 (e2e loop) show the author→reviewer résumé loop never converges:
- Every starting `resume.tex` says `about 85\%` / `about~65\%` (~11 hits per case). The bank writes `\~85%`, and earlier
  LaTeX authors translated the tilde to "about". The 1214 author copies that pattern.
- The reviewer re-asks for baselines the author already answered "baseline not in bank" (PR #30 rev 2 repeated 5 of 6
  asks). Scores stall at 6–7/10, so no case is ever accepted.

Kevin has not finalized the bullets and will rebenchmark them later. This sprint improves the **process** (prompts,
gates, judge calibration) so it is ready when the new bank lands, and it records which metrics reviewers want
scoped, so the rebenchmark captures them.

Decisions (Kevin, 2026-12-17):
- Numbers render bare: `85%`. The word "about" is banned on every résumé. No `~`, "roughly", "approximately", "nearly"
  or "around" before a number.
- Record the rule in a **new job-search `AGENTS.md`**.
- Gauntlet = **many postings through one loop**: 4 tuning cases plus 1 holdout. Score them, change one factor, rerun.
- Each case runs on a **kept draft PR** (`fm-resume-e2e --loop --keep`) with attached previews.
- **Workers: 1214 only** (`opencode run -m 'opencode-go/deepseek-v4.1-flash#low'`). No Claude subagents.
- **Gauntlet review: Opus 5.5, medium effort** (set `/model` to Opus with medium effort before executing). Fall back to
  headless Sonnet medium when the Claude 5h burn runs ahead of pace (see Budget).
- The in-loop judge stays Claude Sonnet medium (`fm-plan-review`). The loop author stays 1214.

Budget at planning time (from `~/.cache/claude-statusline-limits.json`, 12:40 EST): 5h at 9% (resets about 16:20 EST);
7d at 49% (resets about 18:00 EST). The weekly reset is the hard end of the sprint.

## Architecture

| Repo | Path | Change | Shard |
|---|---|---|---|
| lc | `dot_local/bin/executable_fm-resume-loop` | `HEDGE` gate in `build()`; bare-number rule in author and reviewer prompts | S1 |
| lc | `tests/test_fm_resume_loop.py` | Fake `text=`; 2 tests (10 → 12) | S1 |
| lc | `dot_local/bin/executable_fm-resume-e2e` | `--name <case>` for the branch, PR title and log dir | S2 |
| lc | `dot_local/bin/executable_fm-resume-gauntlet` | **new**: parallel runs, scorecard, 1214 triage, worksheet, budget line | S2 |
| lc | `tests/test_fm_resume_gauntlet.py` | **new**, 5 hermetic tests | S2 |
| lc | `docs/firstmate.md`, `docs/smoke-tests.md` | gauntlet and hedge-gate docs | S5 |
| lc | `plans/resume-gauntlet-loop.md` | this plan without its briefs (step 0 copies it) | step 0 |
| job-search | `test/fixtures/gauntlet/{pheedloop-web,carbonhound-python,veeva-qa,mechanical-orchard-ai-web}/` | **new** cases (`posting.txt`, `resume.tex`), hedges stripped | S3 |
| job-search | `test/fixtures/gauntlet-holdout/harbor-backend/`, `test/fixtures/gauntlet/README.md` | **new** holdout and README | S3 |
| job-search | `test/fixtures/pheedloop-49014/{resume.tex,README.md}` | hedges stripped (the e2e default tex) | S3 |
| job-search | `content/reusable_r_sum_bullet_bank.md` | 2 recruiter bullets lose "about" | S4 |
| job-search | `scripts/check-recruiter-lines.py`, `prompts/recruiter-bullet-pass.md` | ban "about" | S4 |
| job-search | `docs/resume-tailoring-guide.md`, `AGENTS.md` (**new**) | bare-number rule | S4 |

Reuse, do not rebuild: `fm-resume-e2e --loop` (draft PR, two rounds, previews), `fm-resume-loop` (markers, build gate,
restore on failure), `fm-plan-review` (accepts repeated `--file`), the hermetic test style of
`tests/test_fm_resume_loop.py` (`load()` via `SourceFileLoader`, a `Fake` that replaces `subprocess.run`), and the
statusline cache `~/.claude/statusline-command.sh` → `~/.cache/claude-statusline-limits.json`.

No shard shares a file. Each writer gets its own worktree.

## Budget rule (deterministic, printed on every scorecard)

`fm-resume-gauntlet` reads `~/.cache/claude-statusline-limits.json` and computes
`pace_limit = round((5 - hours_left_in_5h_window) / 5 * 100 + 10)`.
- `five_hour.used_percentage > pace_limit` gives `review sonnet`. The executor stops reading pass details itself and
  runs the headless Sonnet review (step 4b). Otherwise it gives `review opus`.
- `five_hour ≥ 90` or `seven_day ≥ 97` gives `STOP`. Start no new pass. If the 5h reset is under 30 min away, run a
  background `sleep` until `resets_at`, then continue; otherwise go to wrap-up.
- A cache older than 15 min means stale data: treat it as `review sonnet`.
- The first budget line is also recorded at pass start (`budget_start`), so each scorecard shows what one pass cost.

Opus review is token-lean: read `scorecard.md` only; verify each `invented?` line with one `grep -ci -F` on the bank;
open one review body (`jq -r '.[-1].body' $PASS/<case>/reviews.json`) only when the decision is ambiguous; never open
tex or PNG files unless `layout` findings are 2 or more.

## Runbook

All shell blocks run from `/home/kevin`. `P=~/.local/state/fm-resume-gauntlet`, `BR=$P/briefs`,
`M='opencode-go/deepseek-v4.1-flash#low'`, `LC=~/linux-config`, `JS=~/coding/job-search-discord-mvp`.

### 0. Prep (no model tokens)

```bash
P=~/.local/state/fm-resume-gauntlet; BR=$P/briefs; LC=~/linux-config; JS=~/coding/job-search-discord-mvp
PLAN=/home/kevin/.claude/plans/i-have-50-weekly-eager-clock-of-1d0ae1c7-e35c-45b1-9a1f-149e000b09b0.md
git -C $LC status --short; git -C $JS status --short          # record pre-existing dirt; never stage it
chezmoi diff ~/.local/bin/fm-resume-loop ~/.local/bin/fm-resume-e2e   # must print nothing
git -C $LC worktree add -b swarm/hedge-gate .worktrees/swarm-hedge-gate main
git -C $LC worktree add -b swarm/gauntlet .worktrees/swarm-gauntlet main
git -C $LC worktree add -b swarm/gauntlet-docs .worktrees/swarm-gauntlet-docs main
git -C $JS worktree add -b swarm/corpus .worktrees/swarm-corpus feature/recruiter-bullet-pass
git -C $JS worktree add -b swarm/no-about .worktrees/swarm-no-about feature/recruiter-bullet-pass
mkdir -p $BR
python3 - "$PLAN" "$BR" "$LC/.worktrees/swarm-gauntlet-docs/plans/resume-gauntlet-loop.md" <<'PY'
import re, sys, pathlib
plan, briefs, lc_plan = pathlib.Path(sys.argv[1]).read_text(), pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
pat = re.compile(r"<!-- brief:(\S+) -->\n````text\n(.*?)\n````\n<!-- /brief -->", re.S)
for name, body in pat.findall(plan):
    (briefs / f"{name}.md").write_text(body + "\n")
    print("brief", briefs / f"{name}.md")
lc_plan.write_text(pat.sub(lambda m: f"Brief `{m[1]}`: kept outside the public repo in "
                                     f"`~/.local/state/fm-resume-gauntlet/briefs/{m[1]}.md`.", plan))
print("plan copy", lc_plan)
PY
printf '| pass | dir | change | kind | decision | evidence |\n|---|---|---|---|---|---|\n' > $P/ledger.md
```

Expect 12 brief files: `s1-hedge-gate`, `s2-gauntlet`, `s3-corpus`, `s4-no-about`, `s5-docs`, `c0`…`c5`, `review`.
Brief `c1` is the only candidate that changes code; the other candidates change prompt text only.

### 1. Build wave: five 1214 workers in parallel (Bash `run_in_background`)

```bash
BR=~/.local/state/fm-resume-gauntlet/briefs; M='opencode-go/deepseek-v4.1-flash#low'
launch() { (cd "$1" && timeout 1500 opencode run --archived -m "$M" --title "gauntlet $2" --auto "$(cat "$BR/$2.md")" \
             > "$BR/$2.log" 2>&1; echo "exit $?" >> "$BR/$2.log") & }
launch ~/linux-config/.worktrees/swarm-hedge-gate s1-hedge-gate
launch ~/linux-config/.worktrees/swarm-gauntlet s2-gauntlet
launch ~/coding/job-search-discord-mvp/.worktrees/swarm-corpus s3-corpus
launch ~/coding/job-search-discord-mvp/.worktrees/swarm-no-about s4-no-about
launch ~/linux-config/.worktrees/swarm-gauntlet-docs s5-docs
wait; tail -n 3 "$BR"/s*.log
```

### 2. Opus review and merge of the build wave (one shard at a time)

For each worktree:
1. `git -C WT status --short`. Only the shard's files may change. Anything else: `git -C WT checkout -- <file>`.
2. Transcription check for new files (zero model tokens): extract each `<!-- file:PATH -->` block from the brief and
   `diff` it against `WT/PATH`. If a file drifts, overwrite it with the brief's version instead of re-prompting.
   ```bash
   python3 - "$BR/s2-gauntlet.md" WT <<'PY'
   import re, sys, pathlib, difflib
   brief, wt = pathlib.Path(sys.argv[1]).read_text(), pathlib.Path(sys.argv[2])
   for path, body in re.findall(r"<!-- file:(\S+) -->\n```\w*\n(.*?)\n```", brief, re.S):
       got = (wt / path).read_text() if (wt / path).is_file() else ""
       diff = list(difflib.unified_diff((body + "\n").splitlines(), got.splitlines(), lineterm="", n=1))
       print(path, "MATCH" if not diff else "DRIFT"); print("\n".join(diff[:40]))
   PY
   ```
3. Read `git -C WT diff` for edited files (small). Re-run the shard's done-check yourself. Never trust the worker log.
4. Commit in the worktree with the message below and the trailer
   `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. Stage only the shard's files.

| Shard | Commit subject | Done-check (exit 0 and the stated output) |
|---|---|---|
| S1 | `feat(resume-loop): fail builds on hedged numbers` | `JOB_SEARCH_REPO=$JS python3 -m unittest tests/test_fm_resume_loop.py -v` → `Ran 12 tests`, `OK`, no `skipped` |
| S2 | `feat(resume-gauntlet): score the résumé loop across a case corpus` | `python3 -m unittest tests/test_fm_resume_gauntlet.py -v` → `Ran 5 tests` `OK`; `bash -n` + `shellcheck` on e2e clean; `python3 dot_local/bin/executable_fm-resume-gauntlet --help` |
| S3 | `test(resume): add gauntlet cases without hedge words` | every tex prints `pages=1 hedges=0` (brief loop); `grep -rci '\babout\b' test/fixtures/gauntlet* test/fixtures/pheedloop-49014/resume.tex` all 0 |
| S4 | `docs(resume): ban "about" and hedged numbers on résumés` | `python3 scripts/check-recruiter-lines.py --self-test`; `python3 scripts/check-recruiter-lines.py content/reusable_r_sum_bullet_bank.md` → `184 entries checked, 0 problem(s).`; `grep -ci '\babout\b' content/reusable_r_sum_bullet_bank.md` → 0 |
| S5 | `docs(resume-loop): document the gauntlet and hedge gate` | `grep -c 'fm-resume-gauntlet' docs/firstmate.md docs/smoke-tests.md` both ≥1; `Ran 12 tests` present; plan copy has no `<!-- brief:` |

Before committing S4, run the `lean-instructions` skill on the new `AGENTS.md` rule and record its verdict in the
ledger notes. Kevin asked for this rule; if the verdict is FAIL, shorten the rule and do not drop it.

Merge (one writer, in this order), then full tests after each step:
```bash
git -C ~/linux-config cherry-pick swarm/hedge-gate swarm/gauntlet swarm/gauntlet-docs
git -C ~/coding/job-search-discord-mvp cherry-pick swarm/no-about swarm/corpus
JOB_SEARCH_REPO=~/coding/job-search-discord-mvp python3 -m unittest -v \
  ~/linux-config/tests/test_fm_resume_loop.py ~/linux-config/tests/test_fm_resume_gauntlet.py   # Ran 17, OK
```
Push both, following the repo rule "rebase before every push". lc has unrelated dirty files, so do not stash them:
```bash
for r in ~/linux-config ~/coding/job-search-discord-mvp; do
  git -C $r fetch origin; b=$(git -C $r branch --show-current)
  git -C $r merge-base --is-ancestor origin/$b HEAD || git -C $r rebase --autostash origin/$b
  git -C $r push origin $b
done
```
Remove the worktrees and branches (`git worktree remove .worktrees/swarm-*`, `git branch -D swarm/*`,
`git worktree prune` in both repos).

### 3. Apply and smoke

The pre-existing lc source dirt (`scripts/executable_volmix`, a deleted `dot_config/opencode/opencode.json`) must not go
live, so apply only the three bins instead of running a full `rf`:
```bash
chezmoi apply ~/.local/bin/fm-resume-loop ~/.local/bin/fm-resume-e2e ~/.local/bin/fm-resume-gauntlet
fm-resume-gauntlet --help | head -3
```

### 4. Gauntlet cycles (each about 25–35 min; Bash `run_in_background`)

**Pass 0 (baseline) plus the holdout baseline, in parallel:**
```bash
( fm-resume-gauntlet --label p0-baseline --triage > ~/.local/state/fm-resume-gauntlet/p0.out 2>&1 &
  fm-resume-gauntlet --cases ~/coding/job-search-discord-mvp/test/fixtures/gauntlet-holdout --label h0-holdout --jobs 1 \
    > ~/.local/state/fm-resume-gauntlet/h0.out 2>&1 &
  wait )
```
The holdout gets no `--triage`. Never read its reviews for decisions.

**Every cycle:**
- **a.** Read `$PASS/scorecard.md`. No `## Triage` section means triage failed: run
  `fm-resume-gauntlet --rescore $PASS --triage` once.
- **b.** Review mode from its `budget:` line:
  - `opus`: decide in-session with the decision table below.
  - `sonnet`: `claude --model sonnet --effort medium -p "$(cat $BR/review.md; echo; cat $P/ledger.md; echo; cat $PASS/scorecard.md)"`.
    Apply its `DECISION`/`NEXT` lines after one sanity check: the candidate exists and has not been applied yet.
  - `STOP`: follow the budget rule.
- **c.** Keep or revert the previous candidate (rules below). Revert with `git -C ~/linux-config revert --no-edit <sha>`,
  then push and run `chezmoi apply ~/.local/bin/fm-resume-loop`. Append one ledger row.
- **d.** Apply the next candidate `Cn`. Worktree `swarm/cN` off main, then
  `launch <wt> cN` with brief `cN`. Run the brief's test, commit (`feat(resume-loop): <candidate title>`),
  cherry-pick, push, `chezmoi apply ~/.local/bin/fm-resume-loop`, remove the worktree.
- **e.** Next pass: `fm-resume-gauntlet --label pN-cN --triage --compare <previous pass dir>`.

**Decision table** (first matching row wins; skip candidates already applied or reverted):

| Signal in the scorecard Triage section | Next |
|---|---|
| any `invented?` line that one grep confirms (0 bank hits) | C0 author truth self-check |
| `· repeated` findings ≥ 2, or `needs-scope · reviewer-prompt` ≥ 2 | C1 reviewer memory (judge) |
| `missing-skill` findings ≥ 3 | C3 skill gaps count once (judge) |
| `wording-pattern` ≥ 2 | C2 vary bullet shapes (author) |
| `jargon` + `ordering` + `header-stack` ≥ 2 | C4 recruiter wording up top (author) |
| a case's last score ≥ 8 with `CHANGES` | C5 explicit ACCEPT bar (judge) |
| nothing left, or two reverts in a row | STOP, go to wrap-up |

**Keep or revert:**
- **Author change** (C0, C2, C4), with the judge frozen: keep if `mean_last` rises by 0.5 or more, or `accepted` rises
  while `mean_last` does not fall. In both cases, no new confirmed `invented?` line and `failed` does not rise.
  Otherwise revert.
- **Judge change** (C1, C3, C5): it changes the ruler, so a score delta alone proves nothing. Keep it if its target
  moves: C1 lowers `· repeated` and `NEEDS SCOPE`; C3 lowers `missing-skill`; C5 raises `accepted` with no new
  `invented?`. `mean_last` must not fall by more than 0.5. A kept judge change makes that pass the new baseline for
  author changes.
- With 4 cases and one run each, Sonnet noise is about ±1 per case. Treat deltas under 0.5 as no effect.

**Ledger row:** `| p1-c1 | <dir> | C1 reviewer memory | judge | kept | repeated 5→0, mean_last 6.75→7.25 |`

### 5. Wrap-up (start by 17:15 EST so it ends before the 18:00 weekly reset)

```bash
fm-resume-gauntlet --cases ~/coding/job-search-discord-mvp/test/fixtures/gauntlet-holdout --label h1-final --jobs 1 \
  --compare <h0 pass dir>
```
- Update `plans/resume-gauntlet-loop.md` Progress in lc: the ledger, final versus p0 numbers, holdout delta, kept
  candidates and the worksheet path. Commit `docs(resume-loop): record gauntlet results` and push.
- Report to Kevin: the scorecard deltas, `~/.local/state/fm-resume-gauntlet/rebenchmark-worksheet.md`, the list of
  kept PRs and the cleanup command below. Do not run the cleanup.
```bash
gh pr list --repo Kevin-Mok/job-search-discord-mvp --state open --limit 100 --json number,title \
  --jq '.[] | select(.number > 30 and (.title | startswith("E2E résumé loop test"))) | .number' |
  xargs -I{} gh pr close {} --repo Kevin-Mok/job-search-discord-mvp --delete-branch
```

## Verification

- lc: `JOB_SEARCH_REPO=~/coding/job-search-discord-mvp python3 -m unittest tests/test_fm_resume_loop.py tests/test_fm_resume_gauntlet.py -v` → `Ran 17 tests`, `OK` (18 after C1).
- job-search: `python3 scripts/check-recruiter-lines.py --self-test && python3 scripts/check-recruiter-lines.py content/reusable_r_sum_bullet_bank.md` → `self-test passed`, `184 entries checked, 0 problem(s).`
- End to end: p0 scorecard shows 4 rows with two scores each, a Triage section, a `budget:` line, and no `hedge gate failed` failures. Every kept PR's rev-1 preview has no "about".
- After every pass: `grep -ci '\babout\b' $PASS/*/loop/build/resume.txt` → all 0.

## Risks

- The hedge gate fails any existing loop workdir that still says "about". The live PR #26 workdir
  (`~/.local/state/fm-resume-loop/Kevin-Mok-job-search-discord-mvp-26/resume.tex`) needs
  `perl -0777 -pi -e 's/\babout(?:~|\s+)(?=\d)//gi'` before its next round. That fix is out of scope here.
- `opencode run --auto` may still deny reads outside the worktree (S3 reads the Firstmate data dir). If S3 fails that
  way, run the S3 brief's script block directly from the orchestrator.
- Each pass leaves 4 kept draft PRs (about 20 by the end). Kevin closes them with the cleanup command.
- After Kevin's rebenchmark, starting texs still carry old numbers. Rerun with the new `--bank`, and refresh the
  starting texs if the numbers changed.
- 1214 runs on paid Go: monthly 51% left and 12%/day burn on 2026-12-17. Each pass costs about 8 author runs plus
  4 triage runs, all short.
- No negative-control case, so wrong accepts on unfit postings are not measured. Do not promote any rule to the
  tailoring guide from this sprint alone.
- The timeout kill of a hung case leaves grandchild model processes running. Check with `pgrep -fa opencode`.

## Briefs (step 0 extracts these into `~/.local/state/fm-resume-gauntlet/briefs/`)

Brief `s1-hedge-gate`: kept outside the public repo in `~/.local/state/fm-resume-gauntlet/briefs/s1-hedge-gate.md`.

Brief `s2-gauntlet`: kept outside the public repo in `~/.local/state/fm-resume-gauntlet/briefs/s2-gauntlet.md`.

Brief `s3-corpus`: kept outside the public repo in `~/.local/state/fm-resume-gauntlet/briefs/s3-corpus.md`.

Brief `s4-no-about`: kept outside the public repo in `~/.local/state/fm-resume-gauntlet/briefs/s4-no-about.md`.

Brief `s5-docs`: kept outside the public repo in `~/.local/state/fm-resume-gauntlet/briefs/s5-docs.md`.

Brief `c0`: kept outside the public repo in `~/.local/state/fm-resume-gauntlet/briefs/c0.md`.

Brief `c1`: kept outside the public repo in `~/.local/state/fm-resume-gauntlet/briefs/c1.md`.

Brief `c2`: kept outside the public repo in `~/.local/state/fm-resume-gauntlet/briefs/c2.md`.

Brief `c3`: kept outside the public repo in `~/.local/state/fm-resume-gauntlet/briefs/c3.md`.

Brief `c4`: kept outside the public repo in `~/.local/state/fm-resume-gauntlet/briefs/c4.md`.

Brief `c5`: kept outside the public repo in `~/.local/state/fm-resume-gauntlet/briefs/c5.md`.

Brief `review`: kept outside the public repo in `~/.local/state/fm-resume-gauntlet/briefs/review.md`.

## Progress and handoff (2026-12-17, paused at Claude 5h 92%)

### Done

- [x] Build wave S1–S5 merged and pushed (lc `a96e0ba`..`166f183`, job-search `02f3a38`, `1a1abe2`). Hedge gate, gauntlet runner, 5 tuning/holdout cases, "about" ban, docs.
- [x] `07962f7`: every reviewer review ends with a full-page screenshot and a fenced `diff` of `resume.tex` against the previous revision. The author never sees this footer.
- [x] `d28dbae`: previews post through `gh pr comment --attach` (gh 2.107 at `~/.local/opt/gh_2.107.0_linux_amd64/bin/gh`), so images are `user-attachments` URLs that render in the private repo. The old `blob/...?raw=true` previews were broken. Verified live on PR #45.
- [x] Passes run: p0 baseline (4 cases), h0 holdout, p1 and p2 (5 parallel arms C0–C4, 2 cases each: carbonhound-python, mechanical-orchard-ai-web).

### Results

| pass | arm | mean first → last | accepted | NEEDS SCOPE | failed |
|---|---|---|---|---|---|
| p0 | baseline, 4 cases | 5.5 → 5.75 | 0/4 | 14 | 0 |
| h0 | holdout harbor-backend | 4 → 6 | 0/1 | 7 | 0 |
| p1 | C0 truth self-check | 5.0 → 6.0 | 0/2 | 2 | 1 (no PR) |
| p1 | C1 reviewer memory | 5.0 → 6.0 | 0/2 | 9 | 0 |
| p1 | C2 vary shapes | 4.5 → 6.0 | 0/2 | 8 | 0 |
| p1 | C3 skill gaps once | 5.0 → 5.5 | 0/2 | 6 | 1 (Pages = 2) |
| p1 | C4 recruiter wording | 4.5 → 6.0 | 0/2 | 4 | 0 |
| p2 | C0 | 5.0 → 6.0 | 0/2 | 5 | 0 |
| p2 | C1 | 5.0 → 5.5 | 0/2 | 11 | 0 |
| p2 | C2 | 5.0 → 5.5 | 0/2 | 5 | 0 |
| p2 | C3 | 5.0 → 5.5 | 0/2 | 4 | 1 (Pages = 2) |
| p2 | C4 | 5.0 → 6.0 | 0/2 | 11 | 0 |

p0 on the same 2 cases: 5.0 → 5.5. No candidate meets the keep rule (+0.5 mean_last, or more accepts). None is merged; all stay on `swarm/c0`…`c4` (worktrees `~/linux-config/.worktrees/swarm-c*`, rebased on `fe1dc9a`).

### Improvements found

1. **The ceiling is the bank, not the prompts.** Every arm ends at 5.5–6.0 and nothing is accepted in about 29 case runs. The top triage class in every pass is `needs-scope · rebenchmark · repeated`: the reviewer asks for baselines the bank cannot supply. Prompt candidates move scores less than the ±1 Sonnet noise. Next lever: Kevin's rebenchmark. `~/.local/state/fm-resume-gauntlet/rebenchmark-worksheet.md` lists every ask; top two are R082-B10 75% (asked 22×, "measured over how many CI runs?") and R111-B02 75% (18×, "sample or fixture size?").
2. **C1 (reviewer memory by prompt) does not stop repeated asks.** p2-C1 had the most NEEDS SCOPE (11). Replace it with a deterministic rule: the loop collects bank IDs the author answered "not in bank" and the reviewer prompt lists them as closed, or the scorer ignores repeated asks.
3. **C3 breaks the one-page gate** (Pages = 2 in p1 and p2). Drop C3, or pair it with a "keep the same bullet count" author rule.
4. **New candidate from triage: bullet ordering.** `ordering · author-prompt` appears 2–3× in every p2 arm. Add C6: "put the bullet that matches the posting's first requirement first in each role".
5. **Two rounds are too few to separate arms.** Scores rise about +1 per round and stop at the cap. Try `--rounds 3` on the best arm once budget allows.
6. **2 cases × 1 run cannot resolve differences under 1 point.** Use all 4 tuning cases, or screen arms with a cheaper judge (Haiku) and confirm only the winner with Sonnet.
7. **Budget.** A case run costs about 2.4 points of the Claude 5h window (p1: 24 points for 10 runs; p2 about the same). Opus orchestration burned about 13 points in 9 minutes; Haiku/Sonnet orchestration is cheap. The Sonnet judge is the main cost driver.
8. **Infra that worked:** parallel arms via a per-arm `PATH` shim to each worktree's `fm-resume-loop`; a 3 s stagger between arms avoids branch-name collisions (branch names use the second-level timestamp).
9. **Unverified:** p0's 9 `invented?` phrases were never grep-confirmed against the bank, so C0's effect on invented claims is unknown.

### Next steps

1. Kevin rebenchmarks the worksheet's top metrics, then reruns p0 with the new `--bank`.
2. Build C6 (ordering) and C7 (deterministic reviewer memory) as 1214 briefs; run a 5-arm pass on all 4 tuning cases after a 5h reset.
3. Keep or revert per the plan's rules; run `h1-final` on the holdout only after a change is kept.

### Cleanup (not run)

```bash
gh pr list --repo Kevin-Mok/job-search-discord-mvp --state open --limit 100 --json number,title \
  --jq '.[] | select(.number > 30 and (.title | startswith("E2E résumé loop test"))) | .number' |
  xargs -I{} gh pr close {} --repo Kevin-Mok/job-search-discord-mvp --delete-branch
for c in c0 c1 c2 c3 c4; do git -C ~/linux-config worktree remove .worktrees/swarm-$c; done   # branches swarm/c* keep the candidates
```
