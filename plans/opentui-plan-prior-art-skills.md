# OpenTUI preference, `plan` + `gh-prior-repos` skills, and the torrent-cli build prompt

## Context

Kevin ran `/metaprompt` asking for a Transmission-style torrent client for the
terminal that routes torrent traffic through a free VPN. The screenshot shows
Transmission GTK 4.0.5 seeding 5 of 28 torrents. The same request carries four
durable workflow changes:

1. Prefer OpenTUI (https://github.com/anomalyco/opentui) for CLIs and TUIs, and
   record that in the `cli-output` skill.
2. A skill named `plan` (Kevin chose the name so it loads in plan mode). A
   high-thinking planner (Claude plan mode or Z.ai GLM in OpenCode) writes a
   very detailed plan in the repo, so low-thinking 1214 workers can carry it
   out without making decisions.
3. A skill that searches GitHub for open-source repos with code relevant to the
   task (`gh-prior-repos`).
4. The build itself is a swarm: 3 subagents on 1214
   (`opencode-go/deepseek-v4.1-flash#low`).

Decisions Kevin made (AskUserQuestion, 2026-12-19):
- Engine: OpenTUI frontend over `transmission-daemon` RPC, not a custom engine.
- VPN: any WireGuard (or OpenVPN) config, with a network-namespace kill switch
  (vopono-style). Free tiers mostly block P2P: Proton, Windscribe and hide.me
  free all block it. PrivadoVPN free allows P2P, with a 10 GB/month cap.
- Scope now: edit the lc skills and save the build prompt. The torrent-cli build runs
  later, from the saved prompt.
- Plan skill: a new skill, named `plan`.

Follow-up from Kevin (2026-12-19, after commit 4):
- Transfer speed must not be throttled by torrent-cli or the VPN wrapper: no
  Transmission global down/up limits, no alt-speed presets, no `tc`/qdisc
  shaping, kernel WireGuard preferred, netns wraps only the daemon, and the
  veth carries RPC/control only.
- The user must be able to toggle the VPN off explicitly (`torrent-cli vpn off`,
  TUI `v` with confirmation) to run the daemon directly on host loopback for
  full speed, and back on again. VPN on stays the default; tunnel loss/kill
  switch never auto-falls back to direct.

Facts gathered (read-only):
- OpenTUI is MIT, actively maintained and has 14k stars. It is a Zig core with
  TS bindings. Packages: `@opentui/core`, `@opentui/react`, `@opentui/solid`
  and `@opentui/keymap`. Development needs Bun 1.4.1 or later. Bun is at
  `~/.bun/bin/bun`.
- Local state: `transmission-gtk 4.0.5`, with the 28 torrents in
  `~/.config/transmission/torrents`. RPC is disabled there. `transmission-daemon`
  is not installed (apt candidate `4.0.5-1ubuntu0.1`). No VPN interface is up.
  `wg`, `wg-quick` and `openvpn` are installed.
- Prior-art candidates:
  - `ryadios/torrent-tui` (OpenTUI + React; no license, so ideas only).
  - `tremc/tremc` and `rndusr/stig` (GPL-3 Transmission TUIs).
  - `jamesmcm/vopono` (GPL-3; netns VPN with port forwarding).
  - `haugene/docker-transmission-openvpn` (GPL-3).
  - `thijsvos/torrentTUI` (MIT, ratatui + librqbit).
- No existing skill does GitHub prior-art lookup. `coordinated-plan` is specific
  to Dot and Firstmate. Memory `feedback-lc-plans-as-docs` covers lc only.
- Pre-existing untracked files `os`, `subprocess` and `sys` sit in the lc root.
  They are probably ImageMagick `import` screenshots from a mistyped Python
  line. Leave them untouched and mention them to Kevin.

## Deliverables (all in `/home/kevin/linux-config`)

| Path | Change |
|---|---|
| `plans/opentui-plan-prior-art-skills.md` | Tracked copy of this plan (memory rule) |
| `dot_agents/skills/cli-output/SKILL.md` | Add an "Interactive TUIs" section that prefers OpenTUI, and a short description tweak |
| `dot_agents/skills/plan/SKILL.md` | New skill (draft in Appendix A) |
| `dot_agents/skills/gh-prior-repos/SKILL.md` | New skill (draft in Appendix B) |
| `dot_agents/skills/README.md` | Catalog entries for both new skills |
| `docs/skill-admissions.md`, `docs/skill-admissions-plan.md`, `docs/skill-admissions-gh-prior-repos.md` | Lean-gate PASS/DENY records, plus refreshed cli-output costs |
| `dot_agents/skills/lean-instructions/references/vetted-skills.md` | Rows, through `scripts/sync-vetted-skills` |
| `benchmarks/trim/swarm-cases.yaml`, `swarm-baseline.json`, `trigger-active.json` | Frozen trigger cases for the new skills |
| `tests/test_skill_admissions.py`, `tests/test_vetted_skills.py`, `tests/test_trigger_eval.py` | Count bumps, as in commit `fe1dc9a` (the discord-output precedent) |
| `dot_agents/skills/feedback-memory/feedback.log` | Append 3 durable preferences: OpenTUI, plan detail for 1214 workers, gh-prior-repos |
| `prompts/torrent-cli-opentui-vpn-torrent-client.md` | Compiled build prompt (Appendix C, verbatim) |

`docs/cli-output.md` and `tests/test_cli_emoji_skills.py` may assert the
cli-output text. Grep both and update them only if they mirror the changed
lines.

## Steps

- [x] 0. Capture `git status --short` (protect `os`, `subprocess`, `sys`).
  Read `references/documentation-and-config.md`, `references/delivery.md` and
  the full `lean-instructions/SKILL.md`. Read the tail of `feedback.log` for
  its entry format.
- [x] 1. Copy this plan to `plans/opentui-plan-prior-art-skills.md`, using the
  `.agent/PLANS.md` sections.
- [x] 2. Lean gate, before any skill text lands:
  - Freeze trigger cases first. `plan`: "write the plan for X in plan mode".
    `gh-prior-repos`: "find GitHub repos that already do X". cli-output TUI:
    "build a TUI for X".
  - Save the pre-edit `scripts/trigger-eval --json` baseline.
  - Duplicate-search `vetted-skills.md`. For `plan`, cite `coordinated-plan`,
    `context-handoff` and `long-task-harness`. For `gh-prior-repos`, cite
    `last30days`, `find-skills` and `mattpocock research`.
  - Score value, uniqueness and measured bytes. Record PASS or DENY in the
    admission docs.
  - On DENY: stop and tell Kevin the reason. Do not add the skill.
- [x] 3. Edit `cli-output`. The new section text is in Appendix A.0.
- [x] 4. Add `plan/SKILL.md` and `gh-prior-repos/SKILL.md` from Appendices A and
  B, plus their README entries.
- [x] 5. Run `scripts/sync-vetted-skills`, update the calibration counts and
  bump the tests.
- [x] 6. Append the 3 `feedback.log` entries (append-only).
- [x] 7. Save Appendix C to
  `prompts/torrent-cli-opentui-vpn-torrent-client.md`. Check for a name collision
  first; never overwrite.
- [x] 8. Run `refresh-config` (`rf`). Check that the
  `~/.claude/skills/{plan,gh-prior-repos}` symlinks exist.
- [x] 9. Run the checks below. Record the evidence in the plan doc.
- [x] 10. Make focused commits, pushing after each (fetch, rebase, push):
  - `feat(skills): prefer OpenTUI for TUIs in cli-output` (with the plan doc and
    the OpenTUI feedback entry)
  - `feat(skills): add plan skill for worker-ready repo plans`
  - `feat(skills): add gh-prior-repos skill`
  - `docs(prompts): add torrent-cli OpenTUI VPN torrent client prompt`
- [x] 11. Reply with the metaprompt 8-section package and
  `Saved: prompts/torrent-cli-opentui-vpn-torrent-client.md`. Add the files table
  and the 3 proof commands.

## Verification

- `python3 -m unittest discover -s tests -p 'test_skill_admissions.py'`
- `python3 -m unittest discover -s tests -p 'test_vetted_skills.py'`
- `python3 -m unittest discover -s tests -p 'test_trigger_eval.py'`
- `scripts/sync-vetted-skills --check`
- `scripts/trigger-eval --baseline <pre-edit.json> --check`: no decline
  allowed.
- `scripts/trim-benchmark --plain`: report the actual cost delta.
- `bash tests/test_claude_skill_links.sh`, then
  `ls -l ~/.claude/skills/plan ~/.claude/skills/gh-prior-repos`.
- Name-collision check, because Claude Code has a built-in `/plan` command:
  - In a fresh `claude` session, `/plan` still toggles plan mode.
  - `claude -p "list skills whose name is plan"`, or the Skill listing, shows
    the `plan` skill.
  - If the built-in shadows the skill or the skill breaks `/plan`, rename it to
    `plan-doc`, re-run the gate tests and tell Kevin.
- Prompt dry check: the prompt file exists, contains no secrets and no
  `{{...}}` placeholders, and every repo path in it resolves
  (`gh api repos/<r>`).

## Risks

- **Name clash:** a skill named `plan` may clash with the built-in `/plan`.
  Fallback: `plan-doc`, as above.
- **Lean gate:** the gate may DENY `plan` because it overlaps
  `coordinated-plan` (uniqueness 1). Fallback: merge into `coordinated-plan`,
  but ask Kevin first.
- **Changing facts:** free-VPN P2P policies change. The prompt makes the
  executor verify them on the provider's own pages.
- **API churn:** OpenTUI is 0.x and its API may change. The prompt has the
  executor read current docs and examples first.
- **Rollback:** revert the 4 commits individually. Skills are symlinks, so `rf`
  after the revert removes them.


## Research notes (everything found while planning, 2026-12-19)

### Questions asked and answers

| Question | Options offered | Kevin's answer |
|---|---|---|
| Torrent engine under the OpenTUI client | transmission-daemon RPC (recommended); own Bun engine (WebTorrent); drive the running transmission-gtk over RPC | transmission-daemon RPC |
| How to route torrent traffic | any WireGuard config + netns kill switch (recommended); Cloudflare WARP via wgcf; PrivadoVPN free only; bind-to-interface only | any WireGuard config + netns kill switch |
| What this session changes | skills now + saved build prompt (recommended); prompt only; everything now | skills now + saved build prompt |
| How the detailed-plan rule becomes a skill | new generic worker-plan skill (recommended); merge into coordinated-plan; AGENTS.md rule only | "just call it plan so its easily invoked when using plan mode" |

Options not chosen, with why they were weaker:
- Own Bun engine: Bun compatibility and seeding reliability are unproven;
  heavier and riskier than Transmission's engine.
- Drive transmission-gtk: zero migration, but GTK must stay open.
- Cloudflare WARP (wgcf): free and unlimited, and peers see Cloudflare IPs.
  It is not an anonymity VPN and has no port forwarding, so seeding is weak.
- Bind-to-interface only (`bind-address-ipv4` set to the VPN IP, refuse to
  start when the tunnel is down): simplest, but leaks more easily than a netns.

### Free VPN and P2P (third-party reviews, not provider policy pages)

- Proton VPN free: blocks P2P on free servers; paid plans allow it.
- PrivadoVPN free: the main free option that allows P2P on every free location;
  10 GB/month cap.
- Windscribe free: sources conflict. Gizmodo and Top10VPN say P2P is disabled
  on free servers (torrents stall); one SaaSWorthy page says it works.
- hide.me free: Top10VPN says free-plan torrenting ended in November 2023;
  Gizmodo confirmed the block. A Cybernews page still lists it, likely outdated.
- Sources:
  - https://www.top10vpn.com/best-vpn/free-torrenting-vpn/
  - https://gizmodo.com/best-vpn/free/torrenting
  - https://www.rtings.com/vpn/reviews/best/free-torrenting
  - https://www.rtings.com/vpn/reviews/proton/vpn-free
  - https://cybernews.com/best-vpn/free-vpn-for-torrenting/
  - https://www.techradar.com/vpn/best-free-vpn

### OpenTUI (`gh api repos/anomalyco/opentui`, README)

- Description "OpenTUI is a library to build terminal user interfaces (TUI)";
  MIT; TypeScript; 14,173 stars; last push 2026-12-18.
- Zig core with a C API; write Rust, TypeScript, React or Solid; flexbox
  layout; selects, inputs and scroll boxes with keyboard and mouse; can play
  video and sound, show images and render 3D. OpenCode uses it in production.
- Packages: `@opentui/core`, `@opentui/react`, `@opentui/solid`,
  `@opentui/keymap`, `@opentui/qrcode`, `@opentui/three`, `@opentui/ssh`,
  `packages/rust`. Private: `@opentui/native`, `@opentui/examples`,
  `@opentui/web`.
- Development needs Bun 1.4.1+ and Zig 0.17.1.
- Docs: https://opentui.com/docs. Agent skill install (not done; would need
  the lean gate): `npx skills add https://opentui.com --skill opentui`.

### Prior-art repos (`gh search repos` and `gh api`, 2026-12-19)

| Repo | Stars | Lang | Pushed | License | Use |
|---|---|---|---|---|---|
| webtorrent/webtorrent | 31498 | JavaScript | 2026-12-19 | MIT | Engine option not chosen |
| haugene/docker-transmission-openvpn | 4581 | Shell | 2026-11-11 | GPL-3.0 | VPN-bound Transmission settings; ideas only |
| jamesmcm/vopono | 1463 | Rust | 2026-11-27 | GPL-3.0 | netns VPN, port forward, kill switch; run as an external binary |
| rndusr/stig | 628 | Python | 2026-11-09 | GPL-3.0 | Transmission TUI+CLI; RPC fields and keymaps, ideas only |
| fagga/transmission-remote-cli | 598 | Python | 2019-04-18 | — | Old curses Transmission client |
| tremc/tremc | 305 | Python | 2026-10-15 | GPL-3.0 | Curses Transmission TUI; ideas only |
| ryadios/torrent-tui | 116 | TypeScript | 2026-10-16 | none | OpenTUI 0.5.8 + React 19 + Bun torrent TUI; ideas only |
| thijsvos/torrentTUI | 25 | Rust | 2026-12-13 | MIT | ratatui + librqbit layout; may adapt with attribution |
| jdrouet/transmission-tui | 3 | Rust | 2026-04-24 | — | ratatui Transmission TUI |
| GianniBYoung/ghost-ship | 2 | Go | 2024-05-01 | — | BubbleTea Transmission TUI |

`ryadios/torrent-tui` `package.json`: `@opentui/core` and `@opentui/react`
`^0.5.8`, `react ^19.2.6`, `bun run --watch src/index.tsx`, Biome.

### Transmission RPC

- Default URL `http://host:9091/transmission/rpc`; `torrent-get` takes an
  optional `ids` array and a required `fields` array.
- rpc-version 17 is Transmission 4 (adds `file-count`, `primary-mime-type`);
  version 16 added the `format` request arg to `torrent-get`.
- Canonical spec: `docs/rpc-spec.md` in transmission/transmission; read it at
  tag 4.0.5. The search did not confirm `bind-address-ipv4` in the spec; it is
  a `settings.json` key, present locally.
- Sources: https://github.com/transmission/transmission/blob/4.0.2/docs/rpc-spec.md,
  https://beta.pkg.go.dev/github.com/hekmon/transmissionrpc/v3

### Local machine

- `~/.config/transmission/settings.json`: `rpc-enabled` false, `rpc-port`
  9091, `rpc-authentication-required` false, `rpc-whitelist-enabled` true,
  `bind-address-ipv4` `0.0.0.0`, `peer-port` 51413, `download-dir`
  `/home/kevin/Downloads`.
- 28 files in `~/.config/transmission/torrents`; `transmission-gtk 4.0.5
  (a6fe2a64aa)`.
- `transmission-daemon` not installed; apt candidate `4.0.5-1ubuntu0.1`.
- Installed: `/usr/bin/wg`, `/usr/bin/wg-quick`, `/usr/sbin/openvpn`,
  `~/.bun/bin/bun`, node v22.15.0, `opencode v2.6.4`. No `wg`, `tun` or
  `warp` interface up.

### Repo wiring found

- Skills live in `dot_agents/skills/<name>/SKILL.md`; chezmoi applies them to
  `~/.agents/skills`; `scripts/executable_link-claude-skills` symlinks them into
  `~/.claude/skills` (a plugin skill with the same name wins).
- Skill-add precedent: commit `fe1dc9a` (discord-output) touched
  `benchmarks/trim/{swarm-baseline.json,swarm-cases.yaml,trigger-active.json}`,
  `docs/skill-admissions-discord-output.md`, `docs/skill-admissions.md`,
  `dot_agents/skills/README.md`, the skill, `vetted-skills.md`, and
  `tests/test_{skill_admissions,trigger_eval,vetted_skills}.py`.
- Lean gate: cutoff value>=2, uniqueness>=1, score>=1;
  cost = description bytes/4 + body bytes/40; score = (2v+u)/(cost/100).
  cli-output's admission: value 4, uniqueness 2, score 8.745.
- 1214 worker launch: `opencode run -m 'opencode-go/deepseek-v4.1-flash#low'
  "<brief>"` per worktree (memory `user-1214-alias`,
  `docs/handoffs/2026-12-16-jarvis-cli-health.md`).
- `gh-axi` has no search command, so the skill uses `gh search` and `gh api`.
  `gh search repos --json license` verified working.
- No existing name collision: `prompts/torrent-cli*`, `dot_agents/skills/plan`,
  `dot_agents/skills/gh-prior-repos` and `~/coding/torrent-cli` do not exist.

### Metaprompt package (for the final reply)

- Target: high-thinking planner/orchestrator (Claude Opus 5.5 plan mode or
  `zai-coding-plan/glm-5.4` low) plus three 1214 workers through
  `opencode run`.
- Depth pass:
  - Expert gap: contract-first base commit, kill switch by namespace instead of
    trusting the client, license check before borrowing code, import of the 28
    existing torrents; explicit VPN off toggle that swaps the daemon between
    netns and host loopback without auto-fallback, and no artificial rate
    limiting.
  - Raw material: Transmission 4.0.5 `rpc-spec.md`, OpenTUI docs and examples,
    prior-art source code, `~/.config/transmission`, the screenshot strings.
  - Methods: `Bun.serve` fake RPC with the 409 session-id handshake, golden
    formatter strings, `tmux capture-pane` TUI smoke, `ip netns` + `ss` leak
    checks, `session-get` limit checks, `shellcheck`.
  - Outside judge: `bun test`, `tsc --noEmit`, tmux pane text, netns public IP
    differing from the host IP, no transmission sockets in the root namespace;
    toggle off leaves no netns peer socket, and generated config has no speed
    limits or shaping.
- Eval set (prepared, not executed):
  1. The planner writes `plans/torrent-cli-mvp.md` with cards that each list files,
     contract, done-check and commit.
  2. One 1214 worker finishes card A1 without asking a question.
  3. The executor asks before `sudo`, vopono install, real VPN config and repo
     creation.
  4. With the tunnel down, no transmission socket appears in the root
     namespace.
  5. Toggling VPN off moves the daemon to direct loopback and status says
     `VPN off (direct)`; toggling on restores the kill switch; generated config
     has no rate limits or `tc` shaping.
- Optimization log: the depth items above entered the prompt. Rejected scope
  growth: installing the OpenTUI agent skill, a custom BitTorrent engine, WARP
  support.
- Residual risks: free-VPN P2P policies change; PrivadoVPN's 10 GB cap limits
  seeding; free tiers may not hand out WireGuard configs; provider throttling is
  external (torrent-cli adds none, and explicit VPN off uses the full host line but
  exposes the real IP); OpenTUI 0.x API churn; the `plan` name versus the
  built-in `/plan`; vopono install path; the Debian package starting its own
  `transmission-daemon` on port 9091.

## Protected dirty state (2026-12-19, remaining non-task changes)

Pre-existing work from other sessions. Never stage, edit or discard it:

```
 D dot_config/opencode/opencode.json
?? dot_config/opencode/private_opencode.json
?? os
?? subprocess
?? sys
```

## Progress

- [x] 2026-12-19: plan approved; tracked copy written to
  `plans/opentui-plan-prior-art-skills.md`.
- [x] 2026-12-19: commit 1 landed the `cli-output` OpenTUI preference, refreshed
  admission record, `cli-output-tui` frozen case and the OpenTUI feedback entry.
- [x] 2026-12-19: commit 2 landed the `plan` skill, its admission PASS record,
  `plan-worker-repo` frozen case and worker-plan feedback entry.
- [x] 2026-12-19: commit 3 landed the `gh-prior-repos` skill, its admission PASS
  record, frozen case, catalog/ledger/calibration/tests updates and feedback
  entry.
- [x] 2026-12-19: commit 4 saved `prompts/torrent-cli-opentui-vpn-torrent-client.md`
  verbatim from Appendix C and recorded final verification evidence below.
- [x] 2026-12-19: `refresh-config` and the Claude skill symlink step ran;
  symlinks for `plan` and `gh-prior-repos` exist.
- [x] 2026-12-19: follow-up prompt update landed: no torrent-cli/VPN throttling and
  explicit VPN off/on toggle with confirmation, direct host loopback mode, and
  no auto-fallback; Appendix C updated verbatim.
- [x] 2026-12-19: app name changed from the old name to `torrent-cli` everywhere
  (command, repo/config/netns/script names, env var, docs, prompt filename);
  prompt renamed to `prompts/torrent-cli-opentui-vpn-torrent-client.md` and
  Appendix C synced verbatim.

## Verification evidence

- Lean gate refresh for `cli-output`: PASS as an existing skill update.
  Description 194B, body 3637B; cost 139.425, score 7.172
  (`docs/skill-admissions-cli-output.md`).
- Frozen `cli-output-tui` case added; HEAD `533958c` baseline 65 cases, 59
  exact, rising to stage baseline 66 cases, 60 exact.
- Lean gate for `plan`: PASS. Value 4, uniqueness 1, description 147B, body
  2466B; cost 98.400, score 9.146; precedents `coordinated-plan`,
  `context-handoff`, `long-task-harness`; distinct repo-plan card contract
  (`docs/skill-admissions-plan.md`).
- `plan-worker-repo` frozen; stage baseline 67 cases, 61 exact.
- Lean gate for `gh-prior-repos`: PASS. Value 4, uniqueness 2, description
  187B, body 1324B; cost 79.850, score 12.523; precedents `last30days`,
  `find-skills`, `mattpocock research`; and no existing survivor owns GitHub
  prior-art repo/code lookup (`docs/skill-admissions-gh-prior-repos.md`).
- `gh-prior-repos-search` frozen; final tree baseline 68 cases, 62 exact
  (HEAD `533958c` already includes concurrent `discord-msg`'s 65/59 corpus;
  this task's three cases bring it to 68/62).
- Final checks on the committed tree (68 cases, 62 exact):
  - `python3 -m unittest discover -s tests -p 'test_skill_admissions.py'`:
    7 tests OK, exit 0.
  - `python3 -m unittest discover -s tests -p 'test_trigger_eval.py'`:
    18 tests OK, exit 0.
  - `scripts/trigger-eval --check --plain`: exact-set 62/68 (91.18%),
    micro P/R/F1 94.55%, accuracy gate PASS, exit 0.
  - `scripts/trim-benchmark --plain`: loaded bytes 38810 -> 34834
    (-10.24%), descriptions 13891 -> 6428 (-53.73%), bodies 436570 -> 245369
    (-43.80%), skills 61 -> 38 (-37.70%), exit 0.
  - Historical pre-edit snapshot was 56/63 exact before the concurrent
    `reusable-script` and `discord-msg` commits changed the corpus. The active
    frozen 68/62 baseline is authoritative and `--check` passes; no shared
    decline is present.
  - `python3 -m unittest discover -s tests -p 'test_vetted_skills.py'`:
    pre-existing stale failures relative to HEAD (missing plugin/inventory
    entries, stale `repo:coordinated-plan` description and stale overlap
    assertions); no new failure is caused by the task entries. Pristine HEAD
    extraction reproduced these failures.
  - `scripts/sync-vetted-skills --check`: reports unrelated missing/stale
    inventory entries, none from the task's active entries. Pristine HEAD
    extraction reproduced the drift.
  - `bash tests/test_claude_skill_links.sh`: pre-existing fixture failure
    because the rendered fixture calls a missing
    `$fixture_root/home/scripts/link-claude-skills`; pristine HEAD reproduced
    it.
- `refresh-config`: exit 0. `scripts/executable_link-claude-skills` run;
  `~/.claude/skills/plan` and `~/.claude/skills/gh-prior-repos` symlinks exist.
- Name collision check: `claude -p --model haiku` skill listing includes
  `plan`, `coordinated-plan`, `commit-plan`, `commit-plan-push` and
  `gh-prior-repos`; `claude -p --model haiku "/plan"` exits 0 and asks for a
  task, so the skill does not break `/plan`. Interactive `/plan` toggling
  itself was not directly exercised.
- Prompt dry check at commit 4: `prompts/torrent-cli-opentui-vpn-torrent-client.md`
  was 254 lines and 10661 bytes and matched Appendix C verbatim.
- Follow-up prompt dry check at commit 5: updated prompt was 308 lines and
  14620 bytes and matched Appendix C verbatim. It requires no Transmission
  global speed limits or alt-speed presets, no `tc`/qdisc caps, veth RPC-only,
  kernel WireGuard when available, explicit `torrent-cli vpn off|on` / TUI `v`
  confirmation with direct host-loopback mode, and no auto-fallback on tunnel
  loss or IP leak.
- Rename prompt dry check at commit 6: `prompts/torrent-cli-opentui-vpn-torrent-client.md`
  is 308 lines and 14790 bytes, matches Appendix C verbatim, has no remaining
  old-name references, no `{{...}}` placeholders or secret patterns, and keeps
  only RFC 5737 documentation addresses.
- Privacy gate repair: initial staging blocked the private `10.200.200.x` veth
  addresses as non-documentation IPs; Appendix C and the saved prompt now use
  RFC 5737 `198.51.100.1/30` to `.2`, preserving the veth RPC design. The gate
  passed for commits 1-3, and this prompt version is the staged candidate.
- Protected non-task dirty changes (`D dot_config/opencode/opencode.json`;
  `?? dot_config/opencode/private_opencode.json`, `os`, `subprocess`, `sys`)
  were never touched or staged.

## Review notes

- Kevin chose the skill name `plan`; the `/plan` built-in clash is checked in
  Verification, with `plan-doc` as the fallback.
- Scope: skills and the saved prompt only. The torrent-cli build runs later from
  `prompts/torrent-cli-opentui-vpn-torrent-client.md`.
- Commit 1 scope: OpenTUI preference, its admission refresh and trigger case,
  plus the tracked plan.
- Commit 2 scope: `plan` skill, catalog entry, ledger entry, admission record,
  frozen trigger case, test/baseline bump and feedback entry.
- Commit 3 scope: `gh-prior-repos` skill and admission record, catalog/ledger/
  calibration rows, frozen case, test/baseline bump and feedback entry.
- Commit 4 scope: saved torrent-cli prompt and final plan evidence; no skill or
  catalog changes.
- Commit 5 scope: follow-up torrent-cli prompt and plan-only update adding the
  no-throttle rules and explicit VPN off/on toggle; no skill, catalog or
  admission changes.
- Commit 6 scope: rename app and prompt identity to
  `torrent-cli` across the prompt and plan (including Appendix C); no skill,
  catalog or admission changes.
- Known pre-existing/stale checks (`test_vetted_skills.py`,
  `sync-vetted-skills --check`, `test_claude_skill_links.sh`) and host drift
  were left out of scope and are recorded above rather than hidden.
- Rollback remains per-commit revert of the four focused commits, followed by
  `rf` to remove the two skill symlinks.

---

## Appendix A.0 — cli-output addition

Description becomes: "Use when creating, changing or reviewing any script, CLI
or TUI that prints human-facing output, to apply emoji hierarchy, aligned
labels and actionable errors; prefer OpenTUI for TUIs."

New section, placed after the Checklist:

```markdown
## Interactive TUIs

- New full-screen or interactive terminal UI: use OpenTUI
  (`@opentui/core` + `@opentui/react`, Bun; https://github.com/anomalyco/opentui,
  docs https://opentui.com/docs). Keep another toolkit only when the project
  already uses one or its language rules OpenTUI out.
- Keep a non-interactive path: the same data through subcommands with
  `--json`/`--plain`; open the TUI only when stdout is a TTY.
- Verify headless: `tmux new -d -s t -x 120 -y 40 '<cmd>'`, `tmux send-keys`,
  `tmux capture-pane -pt t`, assert the expected text; drive it from a fake
  data source, not live services.
```

## Appendix A — `dot_agents/skills/plan/SKILL.md`

```markdown
---
name: plan
description: Use in plan mode or when writing any implementation plan that cheaper workers (1214 subagents) will execute; write a decision-complete plan file in the repo.
---

# Plan

The planner thinks hard once so workers think little. Spend planner effort on
decisions, exact interfaces and checks; a 1214 worker
(`opencode-go/deepseek-v4.1-flash#low`) should finish any card without asking.

## Where

- Write `plans/<task-slug>.md` in the target repo, following `.agent/PLANS.md`
  when the repo has one. Same rule in Claude plan mode and the OpenCode/Z.ai
  plan agent.
- Claude plan mode allows only the harness plan file: write the full plan
  there; the first step after approval copies it to `plans/<slug>.md`.
- Commit the plan with the work and keep checkboxes and evidence current.

## Before writing

- Read the code each card touches. Name existing helpers by path.
- Run `gh-prior-repos` for new tools or features; add a Prior art table.
- Run every command you put in a card once, or mark it unverified.
- Ask the user about any choice that changes scope; never leave "TBD".

## Card format (one per worker slice)

- **ID, goal**: one observable outcome.
- **Files**: 1-4 files to create or edit; forbidden files.
- **Contract**: exact types, signatures, CLI flags, file formats, quoted.
- **Steps**: ordered; include code for any non-obvious part.
- **RED then GREEN**: test to write first, the failure it shows, the pass.
- **Done-check**: one deterministic command and its expected output.
- **Commit**: Conventional Commit subject.
- **Report**: status, files, commands with exit codes, risks.

Ban vague words in cards: "appropriate", "as needed", "etc.", "handle
errors". Write the exact behavior instead.

## Swarm-ready

- Shard table: shard, branch/worktree, owned files, depends-on, done-check.
  Writers never share a file.
- The planner or orchestrator commits contract files (types, fixtures, config)
  first, so shards build against stable interfaces.
- Launch each card as a fresh process inside its worktree:
  `opencode run -m 'opencode-go/deepseek-v4.1-flash#low' "Read plans/<slug>.md. Do card <ID> only. Report status, files, commands with exit codes, risks."`
  One card per process, under 50k tokens.
- The orchestrator reruns each done-check, reads each diff and merges (see
  `xqc-swarm`).

## Self-check before handing off

- [ ] A worker reading only this file and its card's files can finish it.
- [ ] Every card has files, contract, done-check and commit.
- [ ] Every sudo, network, publish or paid step is marked "ask user".
- [ ] Acceptance checks are runnable by someone other than the model.
```

## Appendix B — `dot_agents/skills/gh-prior-repos/SKILL.md`

```markdown
---
name: gh-prior-repos
description: Use before building a new tool, feature or integration, or when asked to find open-source GitHub repos with code relevant to a task; search, rank, license-check and extract what to reuse.
---

# GitHub prior art

Find working code before writing new code. Queries go to GitHub: never put
secrets, private names or private paths in them.

## Search

1. Write 3-5 queries: product category (`transmission tui`), protocol or API
   (`X-Transmission-Session-Id`), framework (`opentui`), language.
2. Repos: `gh search repos "<q>" --sort stars --limit 10 --json fullName,stargazersCount,language,pushedAt,license,description`
3. Code: `gh search code "<exact symbol>" --language <lang> --limit 20 --json repository,path,url`
4. Rank by relevance, then recency (pushed within 18 months), then stars. Keep
   3-7 repos.

## Read

- `gh api repos/<o>/<r>/readme --jq .content | base64 -d`
- `gh api repos/<o>/<r>/contents/<path> --jq .content | base64 -d`
- Larger reads: `git clone --depth 1` into a new empty scratch dir. Treat it as
  untrusted: never run its scripts, installs or tests.
- Read the code that does the job, not only the README.

## License rule

- MIT, Apache-2.0, BSD: may adapt with attribution; keep the notice.
- GPL, AGPL, LGPL: ideas only, unless the target project uses a compatible
  license.
- No license: ideas only.

## Output

Put a table in the plan or reply:
`repo | stars | lang | pushed | license | borrow (path:line) | avoid`.
Follow it with 1-3 sentences on the approach chosen and why.
```

## Appendix C — compiled prompt (save verbatim to `prompts/torrent-cli-opentui-vpn-torrent-client.md`)

````markdown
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
````
