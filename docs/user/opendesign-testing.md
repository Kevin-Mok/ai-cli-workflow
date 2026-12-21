# OpenDesign Go-Plus Testing

## Workflow Usage

From `/home/kevin/linux-config`, store the key and verify the provider:

```bash
./scripts/setup-opendesign.sh
```

The script backs up the config, merges the `opendesign` provider without changing the default model, restarts the OpenCode background service so it loads `OPENDESIGN_API_KEY`, lists `opendesign/*` models, and runs the live `GO-CHECK-218` check. Run a prompt with the new lane:

```bash
opencode run -m opendesign/deepseek-v4.1-flash-eco "Reply with only GO-CHECK-218. Do not use tools."
```

If a background OpenCode service was started before the key was exported, `opencode run` returns `missing_api_key`. The fish `opencode` wrapper auto-runs `fix-opendesign-service` when `~/.config/opencode/.env.local` exists. To check or repair manually:

```bash
~/scripts/fix-opendesign-service --check
~/scripts/fix-opendesign-service
```

Set `OPENCODE_AUTOFIX_DISABLE=1` to skip the wrapper hook. The setup script still restarts the service directly. As a fallback, a private server can be used:

```bash
opencode --standalone run -m opendesign/deepseek-v4.1-flash-eco "Reply with only GO-CHECK-218. Do not use tools."
```

Check the local rolling-7d spend estimate and routing lane:

```bash
ai-pace --details
```

## Smoke Test

```bash
python3 dot_local/bin/executable_ai-pace --at '2026-12-20T12:00:00' --wide --details | grep -E -A1 'OpenDesign Go-Plus  Swarm|US\$74/7d Eco pool'
```

## Expected Output

Matching lines and exit status `0` (percentages vary with logged spend):

```text
  OpenDesign Go-Plus  Swarm / ds-1214    ds-1214-eco        7d 99%         rolling 7d  push 67x              ℹ️ Info
                                                                                        🔥 14.1%/d
    plan: US$290/mo Coding Plan · US$74/7d Eco pool · no 5h rolling cap · 20 concurrent
```

## Open In Viewer

In Neovim: `nvim docs/user/opendesign-testing.md`, then press `<F8>` to toggle the
`github-preview.nvim` Chrome preview window. Press `<F9>` to stop and restart
the preview if needed.
