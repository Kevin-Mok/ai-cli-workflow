# nvim-github-preview: vendored GitHub-style Markdown preview on F8

Tracked copy: `plans/nvim-github-preview.md` (card P0 creates it). Until then: plan not yet tracked.

## Purpose / outcome
F8 in a Markdown buffer opens a Chrome app window. The page looks like GitHub's dark blob "Preview" page. The page updates as you type. Scroll syncs both ways: nvim cursor/scroll moves the page, and browser scroll moves the nvim view. F8 again closes the page.

## Context
- Current F8: `dot_vimrc.tmpl:82` `map <F8> :MarkdownPreview<CR>`, `:83` F9 restart. Plugin `iamcco/markdown-preview.nvim` with `mkdp_*` vars at `dot_vimrc.tmpl:270-275`. CSS `dot_vim/markdown-preview/github-dark.css` (76 lines). Smoke test `docs/smoke-tests.md:1130-1131`.
- Chosen base: `wallpants/github-preview.nvim`, MIT, pinned at `785fb945981799ca090df25617c3be6f76df5d4c`. Bun 1.3.6 local (needs ≥1.3). Upstream already has:
  - live content (`nvim_buf_attach`);
  - nvim→browser sync on `CursorHold` only (`app/nvim/on-cursor-move.ts`);
  - `line-start`/`line-end` source map with `getScrollOffsets` (`app/web/components/markdown/scroll.ts`);
  - `bun install --production` on every start (`lua/github-preview/functions.lua` `M.start`), so no chezmoi install hook is needed;
  - browser opened with `opener` (`app/server/index.ts`, line `opener(\`http://${host}:${boundPort}?theme=...\`)`).
- Scroll container = `#markdown-container-id` (`overflow-y-auto`, `app/web/app.tsx`). `scroll()` sets `scrollTop = offsets[line][0] + container.offsetTop - window.screen.height * pct`. Offsets index = the same line number nvim sends as `cursor_line`.
- `/home/kevin/linux-config` is the chezmoi source dir; any new top-level dir deploys to `~` unless it is listed in `.chezmoiignore`.
- Chrome: `/usr/bin/google-chrome-stable`.

## Decisions (settled)
- Vendor by copying files from a clone at the pinned SHA, not `git subtree`: subtree refuses a dirty index, and this repo has protected dirty files. Location: `vendor/github-preview.nvim/`. Deltas are logged in `vendor/github-preview.nvim/KM-CHANGES.md`.
- vim-plug loads it from the source dir: `Plug '{{ .chezmoi.sourceDir }}/vendor/github-preview.nvim'`.
- Our setup: `single_file=true`, `theme.name="dark"`, `cursor_line.disable=true`, `scroll.top_offset_pct=50`.
- Page defaults: 250% zoom (`TARGET_PAGE_ZOOM` and the `--km-zoom` CSS fallback, one browser zoom step above the previous 200%) and the table-of-contents rail collapsed on load.
- Browser→nvim puts the matched line at the vertical center (`zz`), consistent with pct 50.
- Style targets = GitHub computed values measured over CDP on 2026-12-20 (table in card S1).
- Out of scope: GitHub "Code"/"Blame" tabs, explorer sidebar changes, forking `pantsdown`.

## Protected dirty state (do not touch, stage or stash)
`docs/smoke-tests.md` (pre-existing edits; P5 only changes lines 1130-1131, stage that hunk with `git add -p`), `dot_agents/skills/feedback-memory/feedback.log`, all untracked `docs/*`, `dot_local/share/jarvis/cap-*`, `os`, `subprocess`, `sys`, `plans/jarvis-twitter-cap-port.md`.

## Shards
Sequential, one card at a time, in the table order below (owned files are disjoint, so a future "swarm" could parallelize S1-S3).

| Card | Owns | Depends | Done-check |
|---|---|---|---|
| P0 | `plans/nvim-github-preview.md` | none | `git ls-files --error-unmatch plans/nvim-github-preview.md` |
| P1 | `vendor/github-preview.nvim/**`, `.chezmoiignore`, `.gitignore` | P0 | `cd vendor/github-preview.nvim && bun install && bun run check` exit 0 |
| S1 | `vendor/.../app/web/static/km-github.css`, `vendor/.../app/web/index.html` | P1 | style probe all PASS |
| S2 | `vendor/.../app/nvim/on-cursor-move.ts` | P1 | `bun test` + manual |
| S3 | `vendor/.../app/types.ts`, `.../markdown/scroll.ts`, `.../markdown/scroll.test.ts`, `.../markdown/index.tsx`, `.../server/websocket.ts`, `.../server/browser-scroll.ts` (+test) | P1 | `bun run check` |
| S4 | `vendor/.../app/server/index.ts`, `lua/github-preview/config.lua`, `lua/github-preview/types.lua`, `app/types.ts` zod schema ONLY after S3 merged | S3 | `bun run check` |
| P5 | `dot_vimrc.tmpl`, `dot_config/nvim/lua/km/github_preview.lua`, `dot_vim/markdown-preview/github-dark.css` (delete), `docs/smoke-tests.md:1130-1131`, `vendor/.../KM-CHANGES.md` | S1-S4 | rf + manual |

Worker launch (one card per fresh process):
`opencode run -m 'opencode-go/deepseek-v4.1-flash#low' "Read plans/nvim-github-preview.md. Do card <ID> only. Report status, files, commands with exit codes, risks."`

---

## H0: `handoff-sa` skill + launcher (the orchestrator does this card, before P1)
Purpose: a reusable way to hand any written plan to 1214 (`opencode-go/deepseek-v4.1-flash#low`) workers card by card, with the current session (Claude Code or OpenCode) orchestrating, monitoring and verifying.
- **Gate first** (lc rule): run the `lean-instructions` admission gate.
  - Closest precedents: `existing:plan` (writes plans, does not run them), `xqc-swarm` (2+ parallel agents, broad trigger), `metaprompt-run` (prompt then run).
  - Claim: no survivor covers "execute an existing plan file sequentially via 1214 and verify each card".
  - Record PASS/DENY in `docs/skill-admissions.md`.
  - On DENY for overlap: add the same behavior as a `## Hand off to 1214` section in `dot_agents/skills/plan/SKILL.md` instead, and still ship the launcher script.
- Files:
  - `dot_agents/skills/handoff-sa/SKILL.md` (new, ≤80 lines), linked to `~/.claude/skills` by `run_after_link-agents.sh` on `rf`.
  - `dot_local/bin/executable_handoff-sa` (new launcher).
  - `dot_agents/skills/lean-instructions/references/vetted-skills.md` (add row; then `scripts/sync-vetted-skills --check`).
  - `docs/skill-admissions.md` (verdict).
- Skill frontmatter: `name: handoff-sa`. `description: Use for handoff-sa, "1214 sa", or after a plan is approved: run each plan card through a 1214 opencode worker, monitor it, verify done-checks, retry once, report.`
- Skill body (rules):
  1. The plan must be git-tracked (`git ls-files --error-unmatch`), else stop.
  2. Per card in plan order: `handoff-sa <plan> <card-id> [--dir <worktree>]` via Bash `run_in_background`. While it runs, `Monitor` the log; never poll with sleep.
  3. On exit: rerun the card's done-check yourself, read `git show --stat HEAD` + diff, and reject files outside the card's owned list.
  4. On fail: relaunch once with `--retry-note "<failure>"`. On a second fail: stop and post an 8-line summary.
  5. Default one worker at a time in card order. Parallel worktrees (`.worktrees/<slug>-<card>`, per `xqc-swarm`) only when the user says "swarm".
  6. After each card: tick Progress and Evidence in the plan, then push (repo cadence).
  7. Never implement a card yourself unless the user says so.
  8. Optional review only when asked: `/code-review` on the card's commit, or `handoff-sa --review <plan> <card-id>` (read-only 1214 worker).
- Launcher contract: `handoff-sa <plan-path> <card-id> [--dir DIR] [--retry-note TEXT] [--review]`.
  - Runs `opencode run -m 'opencode-go/deepseek-v4.1-flash#low' "Read <plan-path>. Do card <card-id> only. Report status, files, commands with exit codes, risks.<retry-note>"` in DIR (default: repo root).
  - Tees output to `${XDG_STATE_HOME:-$HOME/.local/state}/handoff-sa/<plan-slug>-<card-id>-<ts>.log` and prints `log: <path>` first.
  - Exits with opencode's exit code.
  - Fails with exit 2 and `error: plan not tracked: <path>` when the plan is untracked.
  - Follows the `cli-output` / `reusable-script` skills.
- RED/GREEN: `tests/test_handoff_sa.sh` with an `opencode` stub on `PATH` that echoes its args and exits 3:
  - untracked plan → exit 2;
  - tracked plan → argv contains `-m opencode-go/deepseek-v4.1-flash#low` and `Do card X only`, the log file exists, exit 3 propagates.
- Done-check: `bash tests/test_handoff_sa.sh` → `PASS 5/5`; `rf`; `ls ~/.claude/skills/handoff-sa/SKILL.md`; `handoff-sa --help` exit 0.
- Commit: `feat(skills): add handoff-sa to run plans through 1214 workers`, with the admission record and vetted-skills row in the same commit. Push.

## Orchestration: run this plan with `handoff-sa`
- Default (user preference 2026-12-20): ONE 1214 worker at a time, cards in this order: P0, H0, P1, S1, S2, S3, S4, P5. No parallel runs, no worktrees. Parallel worktrees only if the user explicitly says "swarm".
- The orchestrator (current session, Claude Code or OpenCode) does P0 and H0 itself, then loads `handoff-sa` and runs each later card: `handoff-sa plans/nvim-github-preview.md <ID>` (background run, main checkout).
- Worker commit rule (every card): `git add <owned paths>` then `git commit -m "<subject>" -- <owned paths>`; never `git add -A` or `git commit -a`. Workers do not push. The main checkout holds other sessions' dirty and staged files, which pathspec commits leave alone.
- Monitoring: the orchestrator watches each log (Claude Code: `Monitor`; OpenCode: `tail -n 20` then `wait`). No polling sleeps.
- On exit, the orchestrator itself: reruns the card's done-check; reads `git show --stat HEAD` and the diff; rejects files outside the card's owned list. Then ticks Progress, writes Evidence, pushes, and only then starts the next card.
- Failure handling: first failure → relaunch with `--retry-note` (failure output). Second failure → the orchestrator stops and posts an 8-line summary to the user (3-strike rule).
- Review (optional, only when the user asks): after a card passes its done-check and before push, run `/code-review` on the card's commit, or `handoff-sa --review plans/nvim-github-preview.md <ID>` (fresh read-only 1214 worker, numbered findings). Real findings go back through a `--retry-note` run. Not run by default.
- Cards P1, S2, S3 were already done in worktrees `ghp-P1`, `ghp-S2`, `ghp-S3` before this rule (ff-merged to `main`); S1 finishes in `ghp-S1`.
- The orchestrator runs the final Verification (style probe) and hands the manual checklist to the user.

## P0: track the plan
- Files: create `plans/nvim-github-preview.md` = this file verbatim.
- Also save Claude memory (`~/.claude/projects/-home-kevin-linux-config/memory/`), feedback: "In Claude plan mode, write the plan as a 1214-executable card plan (plan skill) by default. After approval, Claude runs it via the `handoff-sa` skill (1214 worker per card, Claude monitors and verifies); Claude does not implement the cards itself." Add a `MEMORY.md` line.
- Done-check: `git ls-files --error-unmatch plans/nvim-github-preview.md` exits 0.
- Commit: `docs(plan): add nvim-github-preview` (stage only that file), then push using the fetch-rebase-push flow.

## P1: vendor upstream
- Steps:
  1. `git clone https://github.com/wallpants/github-preview.nvim /tmp/claude-1000/s/539232890420/scratchpad/ghp && git -C .../ghp checkout 785fb945981799ca090df25617c3be6f76df5d4c` (network: allowed, read-only clone).
  2. `rsync -a --exclude .git --exclude .github --exclude .husky --exclude docs .../ghp/ vendor/github-preview.nvim/`
  3. Append the line `vendor/` to `.chezmoiignore` (top-level, outside any `{{ if }}` block).
  4. Append the line `vendor/github-preview.nvim/node_modules/` to `.gitignore`.
  5. Create `vendor/github-preview.nvim/KM-CHANGES.md` with: `Upstream: wallpants/github-preview.nvim @ 785fb945981799ca090df25617c3be6f76df5d4c`, empty `## Local changes` list.
- Done-check: `cd vendor/github-preview.nvim && bun install && bun run check; echo $?` prints `0`. Worker runs only the bun check. After merge the orchestrator also runs `chezmoi managed | grep -c "^vendor"` (expect `0`).
- Commit: `chore(nvim): vendor github-preview.nvim at 785fb94`.

## S1: GitHub-exact styling
- Files: new `vendor/github-preview.nvim/app/web/static/km-github.css`. In `app/web/index.html`, add `<link href="./static/km-github.css" rel="stylesheet" />` as the LAST stylesheet link (after the katex link).
- Contract: these selectors and values, all scoped under `.dark` (dark theme class on `<html>`):
```css
/* km: values measured from github.com blob preview, dark, 2026-12-20 */
.dark #markdown-element-id { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif, "Apple Color Emoji", "Segoe UI Emoji"; font-size: 16px; line-height: 24px; color: rgb(240,246,252); max-width: 1012px; }
.dark #markdown-container-id { background-color: rgb(13,17,23); }
.dark #markdown-element-id h1 { font-size: 32px; font-weight: 600; margin: 0 0 16px; padding-bottom: 9.6px; border-bottom: 1px solid rgba(61,68,77,.7); color: rgb(240,246,252); }
.dark #markdown-element-id h2 { font-size: 24px; font-weight: 600; margin: 24px 0 16px; padding-bottom: 7.2px; border-bottom: 1px solid rgba(61,68,77,.7); color: rgb(240,246,252); }
.dark #markdown-element-id :is(h3,h4,h5,h6) { color: rgb(240,246,252); font-weight: 600; }
.dark #markdown-element-id p { margin: 0 0 16px; }
.dark #markdown-element-id a { color: rgb(68,147,248); }
.dark #markdown-element-id p a, .dark #markdown-element-id li a, .dark #markdown-element-id td a { text-decoration: underline; text-underline-offset: 3.2px; }
.dark #markdown-element-id code { font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, "Liberation Mono", monospace; font-size: 13.6px; background-color: rgba(101,108,118,.2); border-radius: 6px; padding: 2.72px 5.44px; }
.dark #markdown-element-id pre { background-color: rgb(21,27,35); border-radius: 6px; padding: 16px; font-size: 13.6px; }
.dark #markdown-element-id pre code { background: transparent; padding: 0; }
.dark #markdown-element-id :is(th,td) { border: 1px solid rgb(61,68,77); padding: 6px 13px; }
.dark #markdown-element-id th { font-weight: 600; text-align: center; }
.dark #markdown-element-id tr { background-color: rgb(13,17,23); border-top: 1px solid rgba(61,68,77,.7); }
.dark #markdown-element-id tr:nth-child(2n) { background-color: rgb(21,27,35); }
.dark #markdown-element-id .anchor { opacity: 0; }
.dark #markdown-element-id :is(h1,h2,h3,h4,h5,h6):hover .anchor, .dark #markdown-element-id .anchor:focus { opacity: 1; }
```
- If pantsdown's heading anchor uses a different class than `.anchor`, find it by grepping `node_modules/pantsdown/src` for `octicon-link`, use that selector, and note it in the report.
- Probe script (new, `vendor/github-preview.nvim/scripts/style-probe.js`): JS for `chrome-devtools-axi eval`. It returns `PASS`/`FAIL <prop> got <x> want <y>` for each row below, reading `getComputedStyle` on the first matching element inside `#markdown-element-id`:

| selector | prop | want |
|---|---|---|
| (root) | font-size / line-height / color | `16px` / `24px` / `rgb(240, 246, 252)` |
| h1 | font-size / font-weight / border-bottom-color | `32px` / `600` / `rgba(61, 68, 77, 0.7)` |
| h2 | font-size / margin-top | `24px` / `24px` |
| p a | color / text-decoration-line | `rgb(68, 147, 248)` / `underline` |
| code (not in pre) | background-color / font-size | `rgba(101, 108, 118, 0.2)` / `13.6px` |
| th | border-top-color / padding-left | `rgb(61, 68, 77)` / `13px` |
| tr:nth-child(2n) | background-color | `rgb(21, 27, 35)` |
| pre | background-color / padding-top | `rgb(21, 27, 35)` / `16px` |
- Done-check: start preview on `/home/kevin/linux-config/README.md` (headless: `nvim --headless README.md +"lua require('github-preview').setup({single_file=true,theme={name='dark'}}) require('github-preview').fns.start()"` with `opener` disabled), then `CHROME_DEVTOOLS_AXI_SESSION=ghp chrome-devtools-axi open http://localhost:6041 && chrome-devtools-axi eval "$(cat scripts/style-probe.js)"` → every line `PASS`. Run `fc-list | grep -c "Noto Sans"` ≥1 first.
- Commit: `feat(nvim): match GitHub blob preview styling in github-preview`.

## S2: live nvim→browser sync
- File: `app/nvim/on-cursor-move.ts`. Change the events array from `["CursorHold", "CursorHoldI"]` to `["CursorHold", "CursorHoldI", "CursorMoved", "CursorMovedI", "WinScrolled"]`. Nothing else.
- RED/GREEN: no unit seam; manual check below.
- Done-check: `bun run check` exit 0; manual: `j` held in nvim scrolls page continuously, with no wait for `updatetime`.
- Commit: `feat(nvim): sync preview on every cursor move`.

## S3: browser→nvim scroll
- Contract:
  - `app/types.ts` `WsBrowserMessage` gets the variant `| { type: "browser_scroll"; line: number }`.
  - `scroll.ts` new export `export function lineAtScroll(offsets: Offsets, y: number): number | null`. It returns the largest index `i` with `offsets[i] !== undefined && offsets[i][0] <= y`, or `null` when `offsets` is empty.
  - `scroll()` sets `refObject.current.programmaticScrollUntil = performance.now() + 800` before its `scrollTo`. Add `programmaticScrollUntil: number` to `RefData` in `websocket-provider/context.ts`, init `0`. (This is the 5th owned file.)
  - `markdown/index.tsx`: in a `useEffect` on `[markdownContainerElement, offsets]`, add a `scroll` listener on `markdownContainerElement`, throttled with `requestAnimationFrame` (one pending frame max). In the frame: skip if `performance.now() < refObject.current.programmaticScrollUntil`. Otherwise compute `y = container.scrollTop - container.offsetTop + window.screen.height * (top_offset_pct/100)` (`top_offset_pct` from `config.overrides.scroll`; skip if `scroll.disable`). Call `lineAtScroll(offsets, y)`; if non-null and different from the last sent line, `wsRequest({ type: "browser_scroll", line })`. Remove the listener on cleanup.
  - New `app/server/browser-scroll.ts`: `export async function applyBrowserScroll(app: GithubPreview, line: number): Promise<void>`. It calls `app.nvim.call("nvim_exec_lua", [LUA, [app.root + app.currentPath, line]])` and sets `app.suppressCursorUntil = Date.now() + 300` (add field `suppressCursorUntil = 0` to `GithubPreview`; 6th file, edit only that line). LUA:
```lua
local path, line = ...
for _, win in ipairs(vim.api.nvim_list_wins()) do
  local buf = vim.api.nvim_win_get_buf(win)
  if vim.api.nvim_buf_get_name(buf) == path then
    local max = vim.api.nvim_buf_line_count(buf)
    vim.api.nvim_win_set_cursor(win, { math.max(1, math.min(line, max)), 0 })
    vim.api.nvim_win_call(win, function() vim.cmd("normal! zz") end)
    return
  end
end
```
  - `websocket.ts`: `if (browserMessage.type === "browser_scroll") await applyBrowserScroll(app, browserMessage.line);`
  - `app/index.ts` `onCursorMove` callback: first line `if (Date.now() < app.suppressCursorUntil) return;` (7th file; one line).
- RED: `scroll.test.ts` with fake offsets `[[0,el],[100,el],[250,el]]` (`el = {} as HTMLElement`): `lineAtScroll(o, 120) === 1`, `lineAtScroll(o, 0) === 0`, `lineAtScroll(o, 999) === 2`, `lineAtScroll([], 5) === null`. Fails first: the export is missing. `browser-scroll.test.ts`: fake `app = { root:"/r/", currentPath:"a.md", nvim:{ call: mock() }, suppressCursorUntil:0 }`. Assert `call` received `"nvim_exec_lua"` with args `["/r/a.md", 7]`, and `suppressCursorUntil > Date.now()`.
- Done-check: `bun test` all pass, `bun run check` exit 0.
- Commit: `feat(nvim): sync nvim view when scrolling the preview`.

## S4: open in Chrome app window
- Contract: new config field `browser_cmd: string[]`, default `{ "google-chrome-stable", "--app={url}" }`. Lua: add the field to the `config.lua` defaults, to `vim.validate` (`"table"`) and to the `types.lua` doc. Zod: `browser_cmd: z.array(z.string()).min(1)` in `PluginPropsSchema.config`.
- `server/index.ts`: replace the `opener(...)` call with:
```ts
const url = `http://${host}:${boundPort}?theme=${encodeURIComponent(JSON.stringify(app.config.overrides.theme))}`;
const [bin, ...args] = app.config.dotfiles.browser_cmd.map((a) => a.replaceAll("{url}", url));
Bun.spawn([bin!, ...args], { stdout: "ignore", stderr: "ignore" }).unref();
```
  Remove the `opener` import. Keep the `opener` dependency in package.json (smaller diff vs upstream).
- If `app.config.dotfiles` is not the shape at that point, read `github-preview.ts` constructor and use the field that holds the setup config. Report which one you used.
- Done-check: `bun run check` exit 0; `rg -n "opener\(" app` returns nothing.
- Commit: `feat(nvim): open github-preview in Chrome app window`.

## P5: wire F8, remove markdown-preview.nvim, docs
- `dot_config/nvim/lua/km/github_preview.lua` (new):
```lua
local M = {}
function M.setup()
  require("github-preview").setup({
    single_file = true,
    theme = { name = "dark", high_contrast = false },
    cursor_line = { disable = true },
    scroll = { disable = false, top_offset_pct = 50 },
  })
end
return M
```
- `dot_vimrc.tmpl`:
  - Replace lines 270-275 (comment, `Plug 'iamcco/markdown-preview.nvim'…`, 3 `let g:mkdp_*`, CSS let) with `Plug '{{ .chezmoi.sourceDir }}/vendor/github-preview.nvim'`.
  - Replace line 82 with `autocmd Filetype markdown nnoremap <buffer> <F8> :lua require('github-preview').fns.toggle()<CR>`. Replace line 83 with `autocmd Filetype markdown nnoremap <buffer> <F9> :lua require('github-preview').fns.stop(); require('github-preview').fns.start()<CR>`.
  - Call setup after `plug#end()`: `if has('nvim') | lua pcall(function() require('km.github_preview').setup() end) | endif`.
  - Confirm `fns.stop`/`fns.start` exist in `lua/github-preview/init.lua`; if `fns` only exposes `toggle`, use toggle twice for F9.
- `git rm dot_vim/markdown-preview/github-dark.css`.
- `docs/smoke-tests.md`: WORKER MUST NOT TOUCH (user has unrelated uncommitted edits). The orchestrator edits lines 1130-1131 after the worker commit and commits only that hunk.
- `KM-CHANGES.md`: one bullet per S1-S4 commit.
- Worker does NOT run `refresh-config`, `chezmoi apply` or `nvim +PlugClean`; the orchestrator runs them after verifying.
- Done-check: `rg -n "mkdp|MarkdownPreview" dot_vimrc.tmpl` prints nothing; `nvim --headless +"lua print(pcall(require,'github-preview'))" +qa` prints `true`.
- Commit (worker, pathspec = the files above only): `feat(nvim): replace markdown-preview with vendored github-preview on F8`. Worker does not push.

## Verification (orchestrator, after P5)
1. `cd vendor/github-preview.nvim && bun run check` → exit 0.
2. Style probe (S1 done-check) → all PASS. Side-by-side screenshots, same 1400x900 viewport: preview of lc `README.md` vs `https://github.com/Kevin-Mok/ai-cli-workflow/blob/main/README.md` (headless, so force dark via `document.documentElement.setAttribute('data-color-mode','dark')`).
3. Manual in real nvim: open `docs/x-agentic-engineers-selling-points.md`, press F8. Expect a Chrome app window. Typing a word updates the page in under 200 ms. `Ctrl-d` scrolls the page. Mouse wheel in Chrome moves the nvim view, with no jitter loop. F8 closes.

## Risks / rollback
- Scroll feedback loop: guarded on both sides (`programmaticScrollUntil` 800 ms in the browser, `suppressCursorUntil` 300 ms on the server). Tune the numbers if jitter remains.
- `pantsdown` is marked-based, not cmark-gfm: rare GFM edge cases differ from GitHub.
- Upstream updates: re-clone at the new SHA, diff against `vendor/`, and reapply `KM-CHANGES.md`.
- Rollback: `git revert` the P5 commit to restore markdown-preview F8; vendor commits are inert without it.

## Progress
- [x] P0 [x] H0 [x] P1 [x] S1 [x] S2 [x] S3 [x] S4 [x] P5 [x] Verification
(order: P0, H0, P1, S2, S3, S1, S4, P5; S1-S3 ran in worktrees before the one-at-a-time rule, S4 and P5 sequentially in the main checkout)

## Evidence / review notes
- P0 `4bd0c91`; H0 `aee537e` (`bash tests/test_handoff_sa.sh` PASS 5/5 after review flag; trigger-eval PASS 64/70; pre-existing failures: `xqc-swarm costs stale`, 16 sync-vetted-skills entries, same on clean HEAD).
- P1 `0c07181`: `bun run check` exit 0 (26 tests); `chezmoi managed | grep -c "^vendor"` = 0.
- S2 `e59133c`: `bun run check` exit 0; diff = the one-line events array.
- S3 `07d0aad`: `bun run check` exit 0 (31 tests); diff reviewed.
- S1 `5e7e229`: worker hung after committing (killed); `!important` added to link color because the headless profile showed visited-purple links.
- S4 `a5cdfc6`: `bun run check` exit 0; `rg "opener\(" app` empty.
- P5 `9537b78` + smoke doc `docs(smoke)` commit; `rg mkdp dot_vimrc.tmpl` empty. `~/.vimrc` is a chezmoi-preserved target (not applied by refresh-config), so its F8/F9/Plug/setup lines were patched by hand; backup at `~/.vimrc.bak-pre-github-preview`; `PlugClean` removed markdown-preview.nvim.
- Verification (live, headless nvim + preview server + chrome-devtools-axi): style probe 17/17 PASS; live edit appears in `h1`; nvim `150G` moves page scrollTop 0 -> 3021; browser scrollTop 300 moves nvim line 150 -> 31, no feedback bounce.
- Not yet verified by hand: F8 in your real nvim opening the Chrome app window; the left explorer sidebar of upstream is still visible (GitHub has none).
