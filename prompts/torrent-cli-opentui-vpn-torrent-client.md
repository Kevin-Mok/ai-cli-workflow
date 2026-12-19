# Build torrent-cli: OpenTUI torrent client over transmission-daemon with toggleable VPN

## Goal

Build `torrent-cli` at `~/coding/torrent-cli` (new local git repo): a lightweight
Transmission-style torrent client for the terminal. It shows what Transmission
GTK shows (reference below), drives a headless `transmission-daemon` over RPC,
and the daemon's peer traffic defaults to a user-supplied VPN tunnel
(network-namespace kill switch). VPN on is the default and tunnel failure never
falls back; an explicit toggle switches the daemon to a direct host connection
when the user wants full speed. Done = every Acceptance check passes, run
fresh, with output recorded in the plan.

## Fixed decisions (do not revisit)

- UI: OpenTUI (`@opentui/core` + `@opentui/react` + `react`) on Bun, TypeScript
  strict. Repo https://github.com/anomalyco/opentui, docs
  https://opentui.com/docs.
- Engine: `transmission-daemon` 4.0.5 (Ubuntu apt) through Transmission RPC
  (legacy API, rpc-version 17; spec: `transmission/transmission`
  `docs/rpc-spec.md` at tag `4.0.5`). No custom BitTorrent engine.
- VPN: provider-agnostic. The user supplies a WireGuard (or OpenVPN) config;
  the daemon runs in a network namespace whose only route out is that tunnel.
  Tunnel down means peer traffic stops; it never falls back to the host
  interface. VPN on is the default. An explicit `torrent-cli vpn off` (or TUI `v`
  with confirmation) stops the netns daemon and starts the daemon on host
  loopback for direct traffic; `torrent-cli vpn on` restarts the netns daemon. It
  never auto-falls back on tunnel loss.
  - Free-tier note: Proton, Windscribe and hide.me free block P2P.
  - PrivadoVPN free allows P2P with a 10 GB/month cap.
  - Confirm current policy on each provider's own page before documenting it.
- Speed: torrent-cli adds no rate limit. Do not set Transmission global down/up
  limits, alt-speed presets, or `tc`/qdisc shaping, and prefer kernel
  WireGuard over OpenVPN when both are available. The netns wraps only
  `transmission-daemon`, so host traffic keeps the host path. Peer traffic
  exits directly through the tunnel interface; the veth pair carries only RPC
  and control. If the provider throttles, the explicit VPN off toggle uses the
  full host connection. Global speed limits and alt-speed start disabled.
- CLI: `torrent-cli list|add|start|stop|remove|status|vpn` with `--json` and
  `--plain`; `torrent-cli vpn on|off|status --config <conf>` switches mode. Bare
  `torrent-cli` on a TTY opens the TUI. Human output follows the `cli-output`
  skill.
- Workers: 3 parallel subagents on 1214 =
  `opencode-go/deepseek-v4.1-flash#low`.

## Reference UI (user's Transmission GTK screenshot)

- **Toolbar:** Open, start, pause, remove, Properties.
- **Filter row:** status dropdown with count (`Seeding 5`), category dropdown
  (`All 28`), search box.
- **Each torrent:**
  - bold name
  - `24.27 GB, uploaded 915.3 MB (Ratio: 0.03)`
  - full-width green progress bar
  - `Seeding to 1 of 8 connected peers - 235 kB/s ▲`
- **Footer:** alt-speed (turtle) toggle, `235 kB/s ▲`, `Ratio: 0.56`.
- **VPN state:** footer also shows `VPN on`, `VPN off (direct)`, or `VPN down`.
  Direct mode is visibly marked and never styled like protected VPN mode.

The 5 seeding rows:

| Name | Size | Uploaded | Ratio | Peers | Rate |
|---|---|---|---|---|---|
| Michael.2026.2160p.iT.WEB-DL.DDP5.1.Atmos.DV.HDR.H.265-BYNDR.mkv | 24.27 GB | 915.3 MB | 0.03 | 0 of 5 | — |
| Pluribus S01E03 Grenade 1080p ATVP WEB-DL DDP5 1 Atmos H 264-FLUX[EZTVx.to].mkv | 3.48 GB | 617.1 MB | 0.17 | 0 of 5 | — |
| Star Wars Episode IV A New Hope (1977) [1080p] | 1.83 GB | 3.22 GB | 1.76 | 1 of 8 | 235 kB/s ▲ |
| Wuthering Heights 2026 1080p WEB-DL HEVC x265-RMTeam.mkv | 1.88 GB | 1.07 MB | 0.00 | 0 of 1 | — |
| www.UIndex.org    -    A Cinderella Story 2004 1080p AMZN WEB-DL DDP2 0 H 264-Kitsune | 7.06 GB | 483.9 MB | 0.06 | 0 of 0 | — |

Use them as golden fixtures. For the peer line, the singular is
`connected peer`.

## Phase 0: research and plan

The planner must be high-thinking: Claude Opus plan mode, or
`zai-coding-plan/glm-5.4` (low) in OpenCode plan.

1. Load the skills `plan`, `gh-prior-repos`, `cli-output` and `xqc-swarm`.
2. Run `gh-prior-repos`. Start from these repos, and read their code, not only
   their READMEs:
   - `tremc/tremc` and `rndusr/stig` (GPL-3): RPC field sets and keymaps.
   - `jamesmcm/vopono` (GPL-3): netns VPN, port forwarding and kill switch.
   - `haugene/docker-transmission-openvpn` (GPL-3): VPN-bound daemon
     settings.
   - `ryadios/torrent-tui` (OpenTUI + React; no license): ideas only.
   - `thijsvos/torrentTUI` (MIT): layout.
3. Read the raw sources:
   - Transmission 4.0.5 `docs/rpc-spec.md`: `torrent-get` fields, the 409 +
     `X-Transmission-Session-Id` handshake, `torrent-add`,
     `torrent-remove` with `delete-local-data`, and `session-stats`.
   - `transmission-daemon --help`.
   - OpenTUI React docs and examples: box, text, select, input, scrollbox,
     keyboard hook.
   - `vopono exec --help`, if vopono is installed.
   - Check `bun --version` against `@opentui/core` engines.
4. Write `~/coding/torrent-cli/plans/torrent-cli-mvp.md` per the `plan` skill. Make every
   card decision-complete for a 1214 worker.
5. Before any worker starts, commit the contract files yourself:
   - `package.json`, `tsconfig.json`
   - `src/rpc/types.ts`: `TorrentRow`, `SessionStats`, `RpcClient` interface.
   - `src/model/format.ts`: signatures only, with
     `throw new Error("todo")` bodies.
   - `test/fixtures/torrents.json`: the 5 rows above, plus 1 downloading,
     1 paused and 1 error row.
6. Stop and ask before anything under Boundaries.

## Phase 1: swarm (orchestrator follows `xqc-swarm`; workers are 1214)

Each shard gets its own worktree, `~/coding/torrent-cli/.worktrees/<shard>`, on
branch `swarm/<shard>`. Shards share no files.

| Shard | Owns | Done-check |
|---|---|---|
| A rpc+model | `src/rpc/client.ts`, `src/model/format.ts`, `src/model/filter.ts`, `test/rpc.test.ts`, `test/format.test.ts` | `bun test test/rpc.test.ts test/format.test.ts` green. The client passes the 409 session-id retry against a `Bun.serve` fake RPC. Formatters match the golden strings. |
| B tui | `src/ui/*.tsx`, `src/app.tsx`, `src/index.tsx`, `test/ui.test.ts` | Renders the fixtures through a fake `RpcClient` (`TORRENT_CLI_FAKE=<json>`). The tmux smoke check (Acceptance 3) passes. |
| C vpn+daemon+cli | `scripts/torrent-cli-vpn`, `scripts/torrent-cli-import-gtk`, `src/cli.ts`, `docs/vpn.md`, `test/cli.test.ts` | `bun test test/cli.test.ts` green. `bash -n` and `shellcheck` are clean. `--dry-run` prints the exact commands it would run. |

Launch each card as a fresh process from inside its worktree:

```sh
opencode run -m 'opencode-go/deepseek-v4.1-flash#low' "Read plans/torrent-cli-mvp.md. Do card <ID> only. Report status, files, commands with exit codes, risks."
```

- One card per process, under 50k tokens.
- Rerun every done-check yourself and read every diff.
- Retry a failed card once, then fix it yourself.
- Only you merge: one branch at a time, with `bun test && bunx tsc --noEmit`
  after each.
- Then run `git worktree remove` and `git worktree prune`.

## Behavior workers need

### RPC

- Direct mode posts to `http://127.0.0.1:9091/transmission/rpc`. VPN mode uses
  the veth endpoint reported by `scripts/torrent-cli-vpn status`. Override the URL
  with `--rpc <url>` for tests.
- After a VPN on/off toggle, reconnect to the new status-reported endpoint
  within one 2 s poll.
- On a 409, read `X-Transmission-Session-Id` and retry once.
- Time out after 5 s.
- Every error is one actionable line, for example `daemon not reachable at
  <url>; start it: scripts/torrent-cli-vpn on --config <file>`.

### Polling

Call `torrent-get` every 2 s with only these fields: `id`, `name`, `status`,
`totalSize`, `sizeWhenDone`, `leftUntilDone`, `percentDone`, `uploadedEver`,
`uploadRatio`, `rateUpload`, `rateDownload`, `peersConnected`,
`peersSendingToUs`, `peersGettingFromUs`, `error`, `errorString`, `eta`,
`isFinished`, `downloadDir`. Call `session-stats` for the footer.

### Keys

- j/k or arrows: move.
- space: start or pause.
- `a`: add a magnet link or `.torrent` path.
- `d`: remove (confirm).
- `D`: remove and delete data (confirm; default No).
- `/`: search.
- Tab: cycle the status filter.
- Enter: details (files, peers, trackers).
- `t`: alt-speed.
- `v`: toggle VPN on/off. Confirming off stops the netns daemon and starts the
  direct host-loopback daemon; on restarts VPN mode with the saved config path.
  Show a one-line warning before direct mode. The footer updates from status.
- `q`: quit.

### Units

- Decimal units (kB, MB, GB), as Transmission GTK shows them.
- Ratio to 2 decimals.
- `uploadRatio` -1 shows `None`; -2 shows `∞`.

### `scripts/torrent-cli-vpn on|off|status --config <conf> [--dry-run]`

`on` (default) starts the daemon inside the VPN netns kill switch and serves
RPC on the veth. `off` is the explicit direct toggle: stop the netns daemon,
tear down the tunnel/netns, and start the daemon on host loopback
(`127.0.0.1:9091`, whitelist loopback only). `status` prints `on`, `off
(direct)`, or `down`, plus the netns public IP next to the host public IP; it
must never print `on`/OK when they match. Tunnel loss while `on` reports `down`
and stops peer traffic; it must never auto-run `off`. Run only one daemon at a
time and guard against the Debian system daemon on port 9091.

Prefer vopono:

```sh
vopono exec --custom <conf> --protocol wireguard -f 9091 \
  transmission-daemon --foreground --config-dir ~/.config/torrent-cli/daemon
```

Use `--protocol openvpn` only for `.ovpn` files; WireGuard is the default for
speed. Forward RPC port 9091 and peer port 51413 with vopono's port-forward
flags when the provider supports it (read `vopono exec --help`); without an
inbound peer port, seeding is slow. Without vopono, fall back to a plain netns:

1. `ip netns add torrent-cli`.
2. Create the wg interface in the root ns, then move it into `torrent-cli`.
3. `wg setconf` it from `wg-quick strip` output.
4. Route the default only through wg.
5. Disable IPv6 in the netns.
6. Write `/etc/netns/torrent-cli/resolv.conf` from the config's DNS.
7. Add a veth pair `198.51.100.1/30` to `.2`, used for RPC only. Set the
   daemon's `rpc-bind-address` to `198.51.100.2` and its whitelist to
   `198.51.100.1`. Peer sockets must bind the wg interface, never the veth.
8. On `off`, delete the netns/veth/wg interface and start the daemon in the
   host namespace bound to `127.0.0.1` only; remove the veth so no netns peer
   socket can remain. On `on`, stop the host daemon first.

### Daemon config

- Config dir: `~/.config/torrent-cli/daemon`.
- `download-dir`: `~/Downloads`.
- `peer-port`: 51413.
- RPC whitelist: loopback only when direct; veth only when VPN is on.
- No throttling: `speed-limit-down-enabled: false`,
  `speed-limit-up-enabled: false`, `alt-speed-enabled: false`, and no
  alt-speed schedules. Do not add `tc`, qdisc, or wrapper rate caps. Alt-speed
  changes only when the user presses `t`.

### `scripts/torrent-cli-import-gtk`

- Back up `~/.config/transmission/{torrents,resume}` with a timestamp.
- Copy both into the daemon config dir.
- Refuse while `transmission-gtk` runs: two clients must never share data
  files.

## Boundaries

Ask the user once, with every item in one question, before:

- `sudo apt install transmission-daemon`
- `sudo systemctl disable --now transmission-daemon`. The Debian package starts
  a system daemon on 9091 that conflicts with torrent-cli.
- Installing vopono.
- Any `sudo` netns command.
- Using the real VPN config path.
- Quitting `transmission-gtk` for the import.
- Creating a GitHub repo.

For sudo commands, suggest `! <cmd>`.

Never:

- Print or commit VPN keys or configs. Gitignore `*.conf`, `*.ovpn` and
  `.env`.
- Modify `~/.config/transmission`. Reading it and backing it up are allowed.
- Run code from cloned prior-art repos.
- Copy GPL or unlicensed code.
- Toggle VPN off without an explicit user action, describe direct mode as
  protected/VPN on, or fall back to direct automatically on tunnel loss or an
  IP leak.

Commit locally per card. Push only after the user approves a remote.

## Acceptance

Run every check fresh. Record the command, output and exit code in the plan.

1. `bun test` is all green, and `bunx tsc --noEmit` exits 0.
2. Fixtures format exactly to these strings:
   - `24.27 GB, uploaded 915.3 MB (Ratio: 0.03)`
   - `Seeding to 1 of 8 connected peers - 235 kB/s ▲`
   - `Seeding to 0 of 1 connected peer`
3. TUI smoke, with fake data:
   ```sh
   tmux new -d -s tt -x 120 -y 40 'TORRENT_CLI_FAKE=test/fixtures/torrents.json bun run src/index.tsx'
   tmux send-keys -t tt Tab
   tmux capture-pane -pt tt
   ```
   The pane shows the Seeding filter with count 5 and all 5 names. `q` exits
   with code 0.
4. CLI, against the fake RPC:
   - `bun run src/cli.ts list --json | jq length` equals the fixture count.
   - `--plain` output has no ANSI codes and no emoji.
   - Every line is 120 display columns or fewer.
5. Live, after user approval:
   - `scripts/torrent-cli-vpn status` shows `on` and the netns IP differs from the
     host IP.
   - `sudo ip netns exec torrent-cli ss -tunap | grep transmission` shows peer
     sockets; veth carries only RPC connections.
   - Bring the tunnel down. `torrent-cli status` reports `VPN down`, peer traffic
     stops, and mode stays `on` without auto-falling back to direct.
   - `ss -tunap | grep transmission` in the root ns is then empty.
   - A legal test magnet, such as an Ubuntu ISO, downloads and then seeds.
6. No-throttle and VPN toggle, live after user approval:
   - `session-get` shows `speed-limit-down-enabled` false,
     `speed-limit-up-enabled` false and `alt-speed-enabled` false; generated
     scripts/config contain no `tc`, qdisc, or wrapper rate limit.
   - `torrent-cli vpn off` (and TUI `v` plus confirm) stops the netns daemon and
     starts direct mode: `torrent-cli status` says `VPN off (direct)`, RPC works on
     `127.0.0.1:9091`, no transmission socket remains in the netns, and a
     transfer proceeds.
   - `torrent-cli vpn on --config <file>` restores `VPN on`, the kill switch,
     and netns peer sockets; the TUI reconnects within one poll.
   - With VPN on, peer traffic speed is not capped by torrent-cli or the wrapper
     (provider-side throttling is external; use `v` to switch direct for full
     host speed).
7. After import, the GTK torrents appear with the same ratios as the
   reference.

## Report

- Each Acceptance item: pass or fail, with evidence.
- Files table: path, +lines, -lines.
- Open risks.
- The 3 commands that prove it works.
