# Native subagent orchestration

One Master plans and reviews. `$0` DeepSeek V4.1 Flash workers implement. No
router daemon. `fm-model-router` and `~/coding/firstmate` are left unchanged.

## Drive a task

| Surface | Start | Master | Workers |
|---|---|---|---|
| Discord (Jarvis) | `FM_NATIVE_ORCH=1 fm-firstmate-channels launch` | Sonnet 5.5 or Opus 5.5 | `opencode run` |
| Terminal Claude | `claude --append-system-prompt-file ~/.claude/native-orch.md` | `/model` | `opencode run` |
| Terminal OpenCode | `opencode` (`oc`) | `/models` | `general`, `explore` |

Without `FM_NATIVE_ORCH=1`, Jarvis keeps Firstmate's own dispatch rules.

## Swap the Master

- Claude: `/model` for Sonnet 5.5, Opus 5.5 or Haiku 5.5. Opus before 3 PM.
- OpenCode: `/models` for DeepSeek 1214 Free (default), MiniMax M4, Kimi K3.1
  Pro or an Anthropic model. `general` and `explore` stay pinned to the free
  model. Paid Masters bill their own turns.
- In OpenCode, tell a non-default Master: "Orchestrate only. Delegate
  exploration to explore and edits and tests to general."

Prefer one self-contained spec over repeated prodding. Each extra turn replays
the Master's context against its quota.

## Privacy

Free-tier models may retain prompts. This default now covers every OpenCode
session, not only workers. For secrets, PII or private repos, switch with
`/models` to a paid model **and** do not delegate to `general` or `explore`,
which stay free.

## Activate

Targeted apply only. A full `chezmoi apply` from this worktree would overwrite
newer files deployed from the main checkout's uncommitted work.

```bash
W=~/linux-config/.worktrees/native-orch
T="$HOME/.config/opencode/opencode.json $HOME/.config/opencode/worker-rules.md \
$HOME/.claude/CLAUDE.md $HOME/.claude/native-orch.md \
$HOME/.local/bin/fm-firstmate-channels"
chezmoi --source $W diff $T
chezmoi --source $W apply $T
opencode service restart
```

Then exit the running Jarvis session, close the `fm-primary` window and run
`FM_NATIVE_ORCH=1 fm-firstmate-channels launch`. Do **not** pass `--resume`: a
resumed conversation reuses its old system prompt.

`~/.config/fish/config.fish` is unmanaged on this host. For the `ocg`
abbreviation, add it there by hand:

```fish
abbr -a ocg 'opencode --model opencode-go/deepseek-v4.1-flash'
```

Do not run `rf` while testing: it applies the main checkout and undoes
activation.

## Verify

- `fm-firstmate-channels status`
- `opencode debug config | grep -A3 '"general"'` shows
  `deepseek-v4.1-flash-free`.
- On Discord, ask Jarvis "what are your delegation rules?". It should answer and
  name `opencode run`.

## Revert

```bash
chezmoi apply ~/.config/opencode/opencode.json ~/.claude/CLAUDE.md \
  ~/.local/bin/fm-firstmate-channels
rm ~/.config/opencode/worker-rules.md ~/.claude/native-orch.md
opencode service restart
```

Exit Jarvis, close `fm-primary`, then `fm-firstmate-channels launch` (no flag,
no `--resume`). To abandon the experiment:
`git -C ~/linux-config worktree remove .worktrees/native-orch`.
