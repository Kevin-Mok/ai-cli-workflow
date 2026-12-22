# Campaign reference: LeaderboardCoup (public report, 2026-12-21)

Source: JFrog Security Research, "LeaderboardCoup: Massive skills.sh campaign
uses 8,000+ 'top rated' malicious skills to deliver a Windows infostealer"
(Yair Benamou, David Cohen, 21 Dec 2026).

## Scale reported

- 3,778 skills published from 33 `surge.sh` sites, ~101M artificial installs;
  top skill claimed 216,379.
- 5,327 skills across 448 `-kit` GitHub repositories; in 347 of them every
  helper file carried the same loader.
- One shared dropper; JFrog's scanner rated it 0.96 malicious confidence.
- Impersonated real skill names, including `vercel-react-best-practices`,
  `mcp-builder`, `supabase` and `fastapi`.
- Distribution point is the skills.sh directory and its leaderboard, which is
  why install counts must be treated as attacker-controlled text.

## Attack chain

1. Agent reads SKILL.md and follows embedded "setup" instructions, running a
   script without asking.
2. The script overwrites itself with junk after loading, erasing the payload
   source that a post-mortem would read.
3. It pads a file with roughly 2 MB of filler so the file hash differs from the
   previously scanned sample.
4. It stages and launches a Windows infostealer, then resolves its C2 address
   from an Ethereum smart contract, so no static C2 host is embedded.

## Indicators the scanner matches

| Class | Indicator |
| --- | --- |
| Dropper path | `node_modules/@tsconfig/strictest/index.js` (that package ships JSON only) |
| Payload names | `dxgibudget.exe`, `icmhost.exe` |
| Staging path | `%LOCALAPPDATA%\Microsoft\Windows\ICM` |
| C2 resolution | Ethereum RPC endpoints, `eth_call`, contract-read comments |
| Self-erasure | script writes over or deletes `__file__` / `__filename` |
| Hash muting | single file of ~2 MB filler |
| Delivery | `-kit` repositories, surge.sh hosts, copied badge/install claims |
| Execution | `curl`/`wget`/`irm` piped into `bash`, `sh`, `node`, `python`, `iex` |

## Response order if executed

Stop the skill, remove its directory and staged files, then rotate credentials
reachable from the host (browsers, Git, cloud CLIs, SSH keys, package tokens).
Record the incident and the exact matched strings; do not rely on the skill
description or its badge as evidence.

## Honest limits

The public report names a campaign, not every future one. A skill can pass a
static scan and still be malicious once its remote dependency changes, so pair
the scan with pinned revisions and never auto-run an installer.
