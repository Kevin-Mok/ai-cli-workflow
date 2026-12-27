# Desktop freezes during parallel OpenCode sessions in `~/coding/blood`

- Date: 2026-12-27
- Status: **unresolved**; root-cause confidence: **unconfirmed**
- Host: `ubuntu-h7` (MSI MS-7C95, B550M PRO-VDH WIFI, 12 CPUs, 62 GiB RAM, 8.5 GiB swap)
- Kernel 6.8.0-155-generic, NVIDIA 580.126.20, X session via `gdm-x-session`

## Symptom

The user reported that "one of the OC sessions in blood is freezing my PC", and it
happened twice in one morning. Both freezes happened while many OpenCode sessions
were running concurrently under `/home/kevin/coding/blood`.

## Impact

The desktop stopped responding and the machine had to be rebooted twice:
11:44 and 12:01. All in-flight agent work in 6-13 blood sessions was cut off
mid-tool. After the reboot, resumed sessions failed with
`[code=missing_api_key]` and `Free usage limit reached` before the user restarted
them.

## Evidence

### Freeze 1, ~11:43:54

- Boot `71fcc38b` (boot -2 in the journal) ended at 11:43:54.
- Last journal lines are a flood from the window manager's shell:
  `[libi3] ERROR: Surface 0x... is not initialized, skipping drawing.`
  That error had been logged since 2026-12-23 at roughly 60-200 lines per
  minute, then escalated exactly as the blood sessions ramped up:
  1 998 lines at 11:37, 5 254 at 11:38, 9 328 at 11:39, 6 142 at 11:40,
  4 900 at 11:41, 3 808 at 11:42, 4 432 by the 11:43:54 stop. The boot holds
  706 297 copies of this line, so journald and the X session were burning CPU
  and disk on a render failure loop while the agents ran.
- OpenCode session parts from 5 different blood sessions stop within 3 seconds
  of the same instant (11:43:49-11:43:54), each mid tool call:
  `bench-render card in burn.md` (`burn/.worktrees/burn-bench-render`),
  `Brash shell jobs parity` (`brash/.worktrees/fish-parity-jobs`),
  `keys-config card worker` (`bmux`), `Vercel and Porkbun for bloodstack.dev`,
  and `Hide dotted line in screenshots` (`burst`).
- At 11:43:38 the burst session ran a PIL brute-force loop that renders ~3600
  candidate text layouts and diffs them against `assets/social-preview.png`.
  That is CPU work, but small images.
- `sar` for the hour before freeze 1: CPU 32-46 % user, 10-13 % system,
  load rising since 10:30. Memory 45.8 GB of 62 GB used, 90 GB committed,
  swap still empty.

### Freeze 2, ~11:48:42 to 12:00:58

- Boot `1fdc5b22`-predecessor started at 11:44:48.
- The X session was already restart-looping: `gdm-x-session[2771]` started
  Xorg at 11:45:04, `[5741]` was live at 11:47:06-11:47:17 with per-frame
  `Xlib: ignoring invalid extension event 146` and a Chrome
  `CompositorAnimationObserver` error, then `[4789]` re-probed every NVIDIA
  display at 11:47:18 and again at 11:48:19. Everything stopped 23 seconds
  after that last re-probe.
- Every OpenCode session part in the blood tree stops at 11:48:37-11:48:42,
  and nothing new is written until the post-reboot server start at 12:01:52.
- The triggering action is visible: session
  `ses_d479abd22ffegOwc317xBcW1X0` ("Recover recently stopped sessions in bl dir",
  `/home/kevin/coding/blood`) called `tools.opencode.session.prompt` on
  6 sessions between 11:48:21 and 11:48:28, bringing the concurrently active
  blood sessions to about 13 (orch-eco card workers plus their subagents).
- The kernel and base system stayed alive after the GUI died: `systemd` kept
  writing cron, `ethernet-watchdog` and `sysstat` entries through 12:00:58,
  and `sar` recorded a normal sample at 12:00 with 12 % memory used, 0 swap.
  No kernel panic, hung-task dump, Xid, GPU hang, or OOM kill appears in
  either boot.

### Contradiction with an OOM theory

The only OOM kill on record is from 2026-12-26 21:52 (`kitten` invoked the
OOM killer, `systemd-journald` flushing caches under memory pressure). Neither
freeze today has an OOM event, and the second one happened with 12 % memory
used. Memory exhaustion is therefore not the explanation for these two freezes.

## Current status

Unresolved, narrowed to the display stack. Both freezes line up with X-session
restarts and a render-failure loop, while the rest of the system kept logging.
The common trigger is peak concurrency of parallel OpenCode sessions in
`~/coding/blood`, not a single named session: the session the user typed into
after freeze 1 did not exist during freeze 1, and freeze 1 stopped five
separate sessions at once.

## Remedy

Implemented 2026-12-27: `dot_config/opencode/plugins/session-concurrency-limit.js`.

- A global budget of 3 sessions (`OPENCODE_MAX_CONCURRENT` or plugin
  `options.maxConcurrent`) may hold a primary model request at once.
- Slots are files under `~/.local/state/opencode/concurrency/`, so every plugin
  instance in every location shares one budget.
- Acquired before the model dispatch; released on response, retry, session idle,
  failure or plugin shutdown. `title`, `compaction` and `generate` requests are
  never throttled.
- A dead holder PID or a slot older than 30 minutes is reclaimed. A session that
  waits longer than 10 minutes logs a fail-open line and proceeds, so the cap
  cannot wedge a prompt permanently.
- `events.log` keeps the last 32 KiB of acquires, releases and fail-opens;
  `last-load.json` proves the live plugin PID and budget.

Status: **verified_workaround** for the freeze risk. The cap works; that the
freeze itself is gone under a full 13-session swarm is unproven until one runs
again.

Verification on 2026-12-27:

```bash
python3 -m unittest tests.test_session_concurrency_limit -v   # 7 tests OK
node --check dot_config/opencode/plugins/session-concurrency-limit.js
bmoi dot_config/opencode/plugins/session-concurrency-limit.js
cat ~/.local/state/opencode/concurrency/events.log
```

Live evidence: `last-load.json` showed the service PID with `max: 3`, and
`events.log` recorded `acquire 0 ses_d478be759ffeJvjE66cHLR9mmD 0ms` followed by
`release 0 ... response` three seconds later. Remaining limits: the provider
stream can continue briefly after the release point, and the display-stack root
cause (the i3/Xorg restart loop and libi3 render-error flood) is still unproven.

## Next steps

1. Instrument before the next occurrence. A watchdog that samples every 5 s
   (`vmstat`, `ps` top-20 by CPU/RSS, per-session part timestamps, `nvidia-smi`,
   `/proc/pressure/*`) into a timestamped file will separate GPU/compositor
   stall from CPU/I-O saturation. Keep it read-only and stop it after the next
   freeze is captured.
2. Measure the concurrency ceiling. Run the same 5-13 session swarm with fewer
   concurrent sessions to see whether the freeze tracks session count.
3. Check display-stack health separately: the 706 297 `[libi3] ERROR: Surface
   ... is not initialized` lines and the repeated X-session restarts point at
   i3/Xorg on NVIDIA 580.126.20, not at OpenCode. Reproduce with one monitor and
   no GPU effects under the same agent load, and read
   `/var/lib/gdm3/.local/share/xorg/` and the live session's X log with root
   access for the fatal reason (not available to this investigation).
4. Do not automate the resume fan-out until a cause is known. Fanning out
   `session.prompt` to six sessions at once is the action immediately preceding
   freeze 2.

## Evidence collection commands

```bash
journalctl --list-boots --no-pager
journalctl -b -2 -k --no-pager | tail -50
journalctl -b -1 --no-pager | awk '$1 >= "2026-12-27T11:48:20" && $1 <= "2026-12-27T11:52:00"'
sar -r -f /var/log/sysstat/sa27 | grep -E '^11:|^12:'
sqlite3 ~/.local/share/opencode/opencode.db \
  "select datetime(time_created/1000,'unixepoch','localtime'), substr(title,1,30)
   from session_part p join session_v2 s on s.id=p.session_id
   where p.time_created between 1798389600000 and 1798390900000
   order by p.time_created;"
```
