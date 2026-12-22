---
name: tailscale-preview
description: Use when a local web app must be opened on a phone, tablet or other device over Tailscale, or when asked to preview/serve a site on the phone, make it reachable, or check it from mobile. Binds a free port to 0.0.0.0, prints the tailnet URL, verifies it answers, and can proxy HTTPS with tailscale serve.
---

# Tailscale Preview

A preview bound to `127.0.0.1` is invisible to the phone. Whenever a web app is
run for review, bind the wildcard address, choose a free port, and hand over the
Tailscale URL — do not stop at the laptop-only URL.

## Procedure

1. Run the bundled helper from the project directory (it detects the app type,
   picks a free port, binds `0.0.0.0`, waits for it to answer, and prints every
   URL):

   ```bash
   python3 ~/linux-config/dot_agents/skills/tailscale-preview/scripts/preview.py
   ```

   With the fish shortcut, `preview` in the project directory is the same call.
   Flags: `--port`, `--dir`, `--mode auto|static|dev|http|docker|runner`,
   `--runner "<command>"`, `--dry-run`, `--tailscale-serve`, `--json`, `--quiet`.

2. Confirm the phone path, not just localhost. The helper reports `ready` only
   after `127.0.0.1` answers; then prove the tailnet address answers too:

   ```bash
   curl -s -o /dev/null -w "%{http_code}\n" "http://$(tailscale ip -4 | head -1):<port>/"
   ```

   A `200` (or the app's real status) means the phone can load it. `000` means a
   firewall, a loopback-only bind, or a stopped Tailscale — fix that before
   telling the user to open it.

3. Give the phone one line: `http://<tailnet-ip>:<port>`. Keep the terminal open,
   or start it inside `tmux new -s preview` so a dropped session does not kill
   the server.

4. Use `--tailscale-serve` when the app needs a secure context (camera, mic, PWA
   install, service worker) or when the phone cannot reach raw ports. That runs
   `tailscale serve --bg <port>` and prints `https://<host>.<tailnet>.ts.net`.
   It edits the live serve mapping; check `tailscale serve status` before
   replacing an existing one and `tailscale serve reset` to undo.

## Framework recipes the helper uses

| App | Command it runs |
| --- | --- |
| Next static export (`out/`) | serves `out/` with a small built-in static server |
| Next dev | `pnpm run dev -- -H 0.0.0.0 -p PORT` |
| Vite / Astro dev | `pnpm run dev -- --host 0.0.0.0 --port PORT` |
| Any built `dist/` or root `index.html` | static serve of that directory |
| No app marker | `python3 -m http.server PORT --bind 0.0.0.0` |
| Own runner (`serve.mjs`, `scripts/dev.py`) | `--runner "<command>"`: it sets `HOST`/`PORT` and supervises the child |
| Docker | prints the `-p 0.0.0.0:PORT:CONTAINER_PORT` mapping to apply |

The package manager is detected from the lockfile. For an unknown `dev` script
the helper passes `HOST`/`PORT` env vars and warns: verify the app really binds
the wildcard address, and fall back to the framework's own host flag.

If a project already has its own runner (for example this card's
`node scripts/serve-static.mjs`), do not hand-assemble the flags — hand the
command to the helper and let it pick the port, set `HOST`/`PORT`, verify, and
clean up:

```bash
python3 ~/linux-config/dot_agents/skills/tailscale-preview/scripts/preview.py \
  --runner "node scripts/serve-static.mjs"
```

The helper stops the child on Ctrl-C, SIGTERM and SIGHUP, so a closed terminal
does not leave the server running.

## Troubleshooting

- **Port already in use** — the helper scans from 8080; pass `--start-port` or
  `--port` to move. Port 3000 is often taken by another project's dev server.
- **`ufw` active** — allow the port on the tailnet interface:
  `sudo ufw allow in on tailscale0 to any port PORT`. Tailscale traffic usually
  bypasses ufw, so check the bind address and `tailscale status` first.
- **`tailscale ip -4` empty or logged out** — `sudo tailscale up`, then rerun.
- **Dev server answers on localhost but not the tailnet IP** — it ignored the
  host flag; check the printed command, add the framework's `--host` flag, or
  serve the built output statically instead.
- **Static export stale** — rebuild first (`pnpm build`); the helper serves what
  is on disk, it does not compile.
- **`--json` is hard to parse through fish** — this fish prints terminal-palette
  escapes on stdout; read the JSON with `python3 preview.py ... --json` directly
  (or strip everything before the first `{`).
- **Phone on mobile data** — Tailscale must be connected on the phone and the
  tailnet ACL must allow the device; raw tailnet IPs work without `serve`.

## Verify and hand off

Report the exact URL, the port, the bind address, and the observed status code
from the tailnet IP. A localhost-only success is not a completed preview.
