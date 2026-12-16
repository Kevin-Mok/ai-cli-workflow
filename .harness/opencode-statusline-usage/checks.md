# Checks: OpenCode Statusline Usage

Evidence review for `.harness/opencode-statusline-usage/task.md`. Verdicts: met / open / failed / unknown.

| Criterion | Claim | Check | Observed | Verdict |
| --- | --- | --- | --- | --- |
| DC1 | Z.ai segments in footer | restart OpenCode with a `zai-coding-plan` model, read footer and log | new `tui.tsx` not loaded by running TUI | open |
| DC2 | OpenCode Go segments in footer | restart with `opencode-go/deepseek-v4.1-flash` | Go endpoint returns 200 standalone; no `statusline/get 200` in log yet | open |
| DC3 | Segments swap on model change | switch model in one session | code written, not observed live | open |
| DC4 | No-quota providers hide segments | select `opencode/deepseek-v4.1-flash-free` | `quotaSource` returns null; not observed live | open |
| DC5 | Parser tests pass | `python3 -m unittest tests.test_opencode_statusline_quota` | `Ran 7 tests`, OK (2026-12-15) | met |
| DC6 | Clean RPC log | `grep -n "statusline" ~/.local/share/opencode/log/opencode.log \| tail -12` | no `[statusline]` error lines after apply; last `statusline/get` entries 400/401 before fix; `slot.remove is not a function` warning on cleanup, now guarded and re-applied; needs restart to confirm | open |
| DC7 | No key values leaked | grep diff and prompt files for key-shaped strings | harness files, prompt, added diff lines: no matches | met |

Independent `evidence-reviewer` pass: done 2026-12-15 by the implementing agent, not independent. DC7 diff scan clean. DC1-DC4, DC6 require an OpenCode restart.

Unmet: DC1, DC2, DC3, DC4, DC6.
