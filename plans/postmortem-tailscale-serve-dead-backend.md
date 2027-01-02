# Plan: postmortem for the Tailscale serve dead backend

## Scope

Record the 2027-01-01 "my tailscale isn't working" incident, which was a dead
`tailscale serve` backend answering 502, and leave a durable repair behind.

In scope: the living report, the tracked ledger entry, the network-connectivity
reference section, one supervision script with a mocked regression suite, and
the permanent-fix registry entry.

Out of scope: touching the serve route itself, changing the funnel app behind
`:8443`, fixing pixel-9's DERP-only path, and committing the unrelated
uncommitted ledger work from 2026-12-31.

## Assumptions

- The `tailscale serve --bg 8787` route belongs to
  `/mnt/usb-8tb/discord-archive/scripts/remote-access.sh` (fish history, 2026-12-19
  21:32) and should keep its URL.
- The 8787 process was unsupervised by design, not deliberately unmanaged.

## Steps

- [x] Screen the symptom: daemon, netcheck, peer ping and serve map.
- [x] Confirm the dead target (no listener on 8787, `curl` refused, 443 502).
- [x] Restart the backend and re-verify 443 as 200.
- [x] Record the lookup outcome and evidence in the living report.
- [x] Add the finding to `references/network-connectivity.md` and the ledger
      report/finding pair.
- [x] Repair the two ledger contract violations that blocked the check gate
      (dropped `sources` on the hex finding, stale backup-restore anchor).
- [x] Write `executable_tailscale-serve-supervise.sh` with `--status`,
      `--dry-run`, `--uninstall`, `--path`, `--requires-mount` and `--replace`.
- [x] Add `tests/test_tailscale_serve_supervise.sh` (13 mocked scenarios).
- [x] Install the unit for 8787 and prove crash recovery with `kill -9`.
- [x] Register the permanent fix and verify `check`, `fix-list`, `fix-search`.
- [ ] Decide whether the 2026-12-31 ledger work ships in this commit.
- [ ] Deploy the script with `refresh-config` and commit.

## Risks

- A user unit needs `linger` to survive logout; measured `Linger=yes`.
- The unit depends on `/mnt/usb-8tb`; a failed disk keeps the URL down.
- `--replace` stops processes on the target port, so it stays opt-in.
- Reboot survival is unverified until a real restart happens.

## Verification evidence

- `check --postmortem .../2027-01-01-tailscale-serve-dead-backend-502.md`: exit
  0, `errors: []` (the three pre-existing contract errors are gone).
- `bash tests/test_tailscale_serve_supervise.sh`: 13 scenarios PASS.
- `python3 -B tests/test_postmortem_memory.py`: one failure, reproduced against
  the HEAD ledger, caused by `/home/example` placeholder roots, not this change.
- `python3 -B scripts/smoke_postmortem_memory.py`: PASS.
- Live: 443 `502` → `200`, unit `enabled`/`active`/`listening`, `kill -9` drill
  recovered in about 5 seconds.
