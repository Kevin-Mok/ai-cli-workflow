# Vetted Skill Precedents

Compare each new skill or standing rule with its 2–3 closest entries before
recording an admission verdict. IDs are stable; the name follows the colon. Search names, descriptions and jobs
for overlap before scoring; a duplicate should merge or receive DENY.
The tables retain the audited roster; the inventory block records current source
states. An approved ADD is not proof that private-branch intake has landed.

## Patterns

- Beat Bloodshot recaps (PASS). Scope activity to blood-stack and distinguish commits from calendar contributions.

- Required downloads (PASS). An approved task covers fetching and updating its required public inputs within version pins. See [admission notes](../../../../docs/skill-admissions-notes.md).

- Open assets rule (PASS). Check OpenVFX before creating assets, open-source options for textures and models, and Quixel Megascans for models. Verify licenses and fit.

- Brightwick family rule (PASS). All four walkers can lead and contribute to every activity. Refresh design preferences at task start.
- Brightwick direction rule (PASS). Keep the named cozy game influences and the originality requirement specific to Brightwick.
- Tweet docs capture (PASS). Use `twitter-docs` to merge Discord unfurls by tweet ID and save original images with `post.txt` and `images.txt`. [Admission](../../../../docs/skill-admissions-shards/2027-01-01-twitter-docs.json)

- Game feel systems (PASS). Use `browser-game-feel` to route a stiffness complaint to one of eight gameplay systems and fix the cause instead of adding effects. `web-fps` keeps frame delivery and quality presets. [Admission](../../../../docs/skill-admissions-shards/2027-01-01-browser-game-feel.json)

- Visual fidelity levers (PASS). Use `game-visual-fidelity` for a flat, plastic or prototype-looking game scene, prop or generated asset: material response, grounding, light shape, silhouette and camera/post, plus texture and model prompts. `browser-game-feel` keeps gameplay systems and `web-fps` keeps frame budget. [Admission](../../../../docs/skill-admissions-shards/2027-01-01-game-visual-fidelity.json)

- Game README rule (PASS). Teach new players the story and core mechanics before setup. Refresh for each minor or major release.

- Brightwick preview rule (PASS). Post each tested build with verified PC, Wi-Fi and Tailscale links. Keep the Discord channel ID private.

- Brightwick live rule (PASS). Verify every fix on Vercel. Merge minor and major releases to main and check the tagged build through Bloodstack.

- Profile showcase GIF rule (PASS). Featured profile projects carry a real, looping GIF from the live demo, under 8 MB, refreshed when the set changes.

- Bullet live rule (PASS). Pin https://bloodstack.dev/bullet/ and verify live bytes after every change; releases are direct while GitHub auto-deploy stays disconnected.

- Version changelog rule (PASS). Record every version bump, including patches, separately from work summaries and feature guides.

- Vercel preview rule (PASS). Check working branches before production. The swarm brief assigns the push to the lead for dependent modules.

- Vercel default rule (PASS). Deploy to specified, configured targets and verify live. Use `repo:github-vercel` for GitHub integration.

- Keep distinct jobs with observed use or follow-through; separate commit scopes,
  preference capture, bug lessons, prompt authoring and prompt execution.
- Cull unused variants covered by an effective umbrella. Large bodies with rare
  loads lose; broad frontend and README triggers need narrowing after misfires.
- Merge useful behavior into a named survivor. Replace an umbrella in the same
  slot when its short trigger preserves coverage; do not count that as a new job.
- Admit complementary tools only with evidence and a bounded body. Component
  rules belong in on-demand references. A high ratio cannot rescue zero value
  or duplicate coverage; an explicit user override stays visible as an exception.

## Basis and notation

Source: the user-supplied relevance audit, 2026-10-22. These are supplied estimates,
not current measurements or fresh private-branch inspections. Cost tok =
description chars/4 + body bytes/40; score = (2 × value + uniqueness)/(cost/100).
The 10% body-load assumption is unmeasured. Rounded source costs/scores are retained;
measure UTF-8 bytes and both full token costs afresh for an actual admission.
Value ranges 0–5; uniqueness ranges 0–2. Normal cutoff: value ≥2, uniqueness ≥1,
score ≥1. `last30days` is the explicit user-approved exception.

L = 60-day filtered loads, F = followed, M = misfires, X = explicit invocations,
R = lifetime reads. The existing-skill study covered 1011 filtered sessions;
PR reads use a separate all-cwd scan and may include candidate test runs. Followed
and misfire counts are heuristic; unreported counts are unknown, not zero.
Explicit invocation may inject a body without a file read. Counts, role categories
and reasons below are sanitized aggregates, without raw session examples.

The ADD group contains four pending new skills, the pending same-slot swap (#38), a keeper
update (#37), and a non-skill hook (#55). The hook has zero recurring cost; its body
size, weighted cost and rubric score were not supplied. The #37 change was also
not scored: unchanged description and an approximate body delta are not a fresh
full-cost measurement. Their unknown fields must be measured/scored before PASS.
For #46, the approved projection is shown: proposed body **20668** B, cost **550**,
score **0.91** → projected body **8000** B, cost **234**, score **2.13**. Its projected
size is not a fetched result. The #54 2000 B body estimate excludes the import's
reported total resource size. System built-ins and the external 14-skill bundle
were not individually ranked and do not create extra rows here.

## KEEP

| ID / name | Value | Uniq | Desc chars | Body B | Cost tok | Score | Why | Evidence | Survivor |
| existing:smoke-test-capture | 5 | 2 | 195 | 2877 | 120 | 9.94 | Unique manual-check maintenance | L76/F75; cross-repo checks | none |
| existing:ai-workflow-doctor | 3 | 2 | 201 | 1780 | 94 | 8.44 | Small catalog auditor | L5; instruction/workflow repos | none |
| existing:postmortem-memory-fix | 5 | 2 | 113 | 3522 | 116 | 10.32 | Unique failure-learning and stored-fix workflow | L144/F140; cross-repo failures | none |
| existing:postmortem-memory | 1 | 0 | 124 | 356 | 40 | 5.00 | Alias only; duplicate job, kept for old-name resolution | approved rename; alias exception | existing:postmortem-memory-fix |
| existing:postmortem-fix | 1 | 0 | 109 | 340 | 36 | 5.59 | Alias only; duplicate job, kept for short-name resolution | approved alias; alias exception | existing:postmortem-memory-fix |
| existing:context-handoff | 3 | 1 | 138 | 2654 | 100 | 6.94 | Broader, smaller handoff survivor | L16/F10; long tasks | none |
| existing:playwright | 4 | 2 | 212 | 3923 | 151 | 6.62 | Effective browser-test workflow | L7/F6; frontend/extension tests; 16 missed loads | none |
| existing:gauntlet | 3 | 2 | 108 | 2062 | 78.55 | 10.18 | Bounded trials and holdout validation | Résumé gauntlet and user request | none |
| existing:login-rescue | 3 | 2 | 177 | 535 | 57.625 | 13.88 | Restore GDM or start i3 after checking for an open desktop | Bouncer rescue plan and 16 stubbed command tests | none |
| existing:systemd-service | 4 | 2 | 253 | 7483 | 250.325 | 4.00 | Owns unit lifecycle, health and crash proof | 2026-12-23 request; real kill -9 restart, health-timer recovery of a hung unit, enable and linger proof | none |
| existing:morning | 2 | 2 | 258 | 1328 | 97 | 6.14 | Small explicit start-of-day workflow | L1; pairs with overnight workflow | none |
| existing:metaprompt | 5 | 1 | 224 | 4947 | 179 | 6.12 | Distinct prompt-authoring job | L37; heavy explicit use across repos | none |
| existing:feedback-memory | 4 | 2 | 339 | 3501 | 172 | 5.80 | Preferences differ from bug lessons | L32/F28; durable preference capture | none |
| existing:tailscale-preview | 4 | 2 | 322 | 5384 | 215 | 4.65 | Owns phone/LAN preview | 2026-12-21 card preview | none |
| existing:malicious-skill-check | 4 | 2 | 210 | 1725 | 96 | 10.46 | Owns hostile-skill triage | 2026-12-21 LeaderboardCoup protection; 22 scanner tests | none |
| existing:night | 2 | 2 | 289 | 1759 | 116 | 5.16 | Small explicit overnight workflow | L1; overnight task coordination | none |
| existing:gh-publish | 4 | 2 | 219 | 8432 | 265.55 | 3.77 | Owns GitHub launch surfaces and the blood-stack default for Blood apps | 2026-12-26 user request; README audit and screenshots merged in; L110/F109 | none |
| existing:blood-app | 5 | 2 | 355 | 9788 | 333.45 | 3.60 | Blood-first project creation, ports and gates | 2026-12-30 bspotify and picom | Supersedes existing:blood-rewrite |
| existing:blood-tui | 4 | 2 | 160 | 6791 | 209.8 | 4.77 | Own Blood pkg/tui frames, keys, states and the scriptable path. | Nine blood skills merged; TUI work spans banger, bmux, bitty, bps and behold. | none |
| existing:blood-gui | 4 | 2 | 191 | 6656 | 214.2 | 4.67 | Own vendored pkg/ui, patches, focus and desktop theme sources. | Nine blood skills merged; native GUI work spans bond, bouncer, bar, bitty, burst, bvid and bring. | none |
| existing:sound-create | 2 | 2 | 106 | 904 | 49.1 | 12.22 | Render original blood-sound beats | Brightwick dance | blood-cli, blood-app, transcribe |
| existing:blood-cli | 4 | 2 | 192 | 6646 | 214.2 | 4.67 | Own the Blood CLI entry, flags, help, exit codes and stdout contract. | Nine blood skills merged; the CLI entry is the most frequent Blood change. | none |
| existing:blood-web | 4 | 2 | 161 | 6785 | 209.9 | 4.76 | Own the wasm build, serve, verify and OG card pipeline. | Nine blood skills merged; wasm apps ship from bullet, beat, brightwick, bloodstack, blink and boutme; PoraUI apps from burn/web (2026-12-31 user request). | none |
| existing:blood-ux | 4 | 2 | 198 | 6743 | 218.1 | 4.59 | Own the Blood identity tokens and the cross-cutting UX floor. | Nine blood skills merged; identity and UX floor spanned every Blood surface. | none |
| existing:blood-publish | 4 | 2 | 223 | 6626 | 221.4 | 4.52 | Own the Blood publish layer: org, Blink audit, card, inventory, changelog. | Nine blood skills merged; bloodstack.dev rules lived only in AGENTS.md before this. | none |
| existing:blood-heroui | 4 | 2 | 223 | 6721 | 223.8 | 4.47 | Own the BloodHeroUI choice, Linux setup and typed component API. | Nine blood skills merged; BloodHeroUI v0.4.0 at 4fb221b adds 82 controls and needs a choice rule. | none |
| existing:blood-taste | 4 | 2 | 233 | 6699 | 225.7 | 4.43 | Own Blood naming, comments, help, README and changelog voice. | Nine blood skills merged; naming and README voice was relearned per project. | none |
| existing:blood-shot | 4 | 2 | 316 | 6628 | 244.7 | 4.09 | Own Bloodshot films, Linux install and film project shape. | Nine blood skills merged; Bloodshot upstream at 6429ad0 plus launch films in the X hand-off. | none |
| existing:blood-rewrite | 5 | 2 | 355 | 8703 | 306.33 | 3.92 | Owns Kevin's Blood project layout, port procedure and dev gates | 2026-12-26 picom rewrite request; house style in `/home/kevin/coding/blood` | none |
| existing:second-brain-session | 3 | 2 | 267 | 3651 | 158 | 5.06 | Distinct session-context workflow | L6/F5; workflow repos | none |
| existing:commit-dirty | 5 | 1 | 355 | 5815 | 234 | 4.70 | Single-shot dirty-work committer | L8/F7/X142; broad commit scope | none |
| existing:cli-output | 4 | 2 | 173 | 3111 | 121 | 8.26 | Unique CLI output UX | 2026-12-14 ai-pace UX miss | none |
| existing:tui | 4 | 2 | 175 | 4887 | 166 | 6.03 | OpenTUI starter, traps and terminal checks | 2026-12-22 TUI skill request | none |
| existing:web-handoff | 4 | 2 | 163 | 4378 | 150 | 6.66 | Unique public-safe web-AI prompt handoff | 2026-12-16 "to web ai" handoff request | none |
| existing:dark-theme | 4 | 2 | 254 | 5448 | 200 | 5.01 | Owns GitHub dark palette for artifacts | 2026-12-23 user-requested default; every Lavish artifact | none |
| existing:web-fps | 4 | 2 | 248 | 10021 | 312.5 | 3.20 | Owns frame delivery measurement and quality ladders | 2026-12-28 Bullet FPS/Auto request generalized | none |
| existing:discord-output | 4 | 2 | 170 | 3203 | 123 | 8.16 | Unique Discord message/webhook UX | 2026-12-17 Discord usage alert request | none |
| existing:reusable-script | 4 | 2 | 264 | 5681 | 208 | 4.81 | Unique script engineering contract; task-to-script trigger | 2026-12-19 any-script skill; 2026-12-22 `script` trigger and claim-done checklist | none |
| existing:plan | 4 | 1 | 147 | 3068 | 113.45 | 7.93 | Decision-complete git-tracked repo plans for cheap workers | 2026-12-19 plan-mode worker-plan request; 2026-12-22 Plan-mode harness-plan-dir routing removed | none |
| existing:plan-metaprompt | 3 | 1 | 142 | 1951 | 84.275 | 8.31 | One pass from idea or pasted plan to plan plus worker prompt | 2026-12-21 combine plan and metaprompt request; 2026-12-22 Plan-mode routing fixed | none |
| existing:img-gen | 3 | 1 | 108 | 1645 | 68 | 10.28 | Image job handoff to Gemini with pics, plans, prompts | 2026-12-21 img-gen skill request | none |
| existing:gh-prior-repos | 4 | 2 | 187 | 1324 | 80 | 12.52 | Unique GitHub prior-art search and reuse | 2026-12-19 prior-art repo lookup request | none |
| existing:discord-msg | 4 | 2 | 184 | 1233 | 77 | 13.02 | Unique casual friend-facing Discord TLDR | 2026-12-19 friend Discord msg skill request | none |
| existing:handoff-sa | 4 | 1 | 145 | 2293 | 94 | 9.62 | Run plan cards through 1214 workers | 2026-12-20 plan-handoff request | none |
| existing:work-done | 4 | 2 | 222 | 2660 | 122 | 8.20 | Unique GitHub commit-period summary | 2026-12-19 work-done skill request | none |
| existing:user-doc | 4 | 2 | 147 | 1971 | 86.0 | 11.62 | Feature-specific testing doc with current-flow usage | 2026-12-20 user-doc skill request | none |
| existing:recap | 4 | 1 | 308 | 2889 | 149 | 6.03 | Read-only conversation recap distinct from commit summaries | 2026-12-20 recap request | none |
| existing:vocab-suggestions | 4 | 2 | 229 | 6072 | 209 | 4.78 | Specialist vocabulary named before plan approval | 2026-12-21 vocab-suggestions request | none |
| existing:fish-alias | 3 | 2 | 160 | 5627 | 180 | 4.43 | Unique shell-shortcut workflow (templates override live files) | L0/R55; dotfiles | none |
| existing:commit-plan-push | 5 | 1 | 387 | 6193 | 251 | 4.37 | Coherent multi-commit planning survivor | L15/F10/X155; commit splitting | none |
| existing:metaprompt-run | 4 | 1 | 223 | 8276 | 262 | 3.43 | Adds execution to prompt authoring | L9/X81; prompt-and-run workflow | none |
| existing:commit-session | 5 | 2 | 435 | 10040 | 359 | 3.34 | Unique session-scoped commits | L54/F31/X149; shared-repo parallel work | none |
| existing:personal-context | 4 | 2 | 353 | 8714 | 306 | 3.27 | Unique private-context retrieval role | L32/X7; cross-project decisions | none |
| existing:next-tasks | 2 | 2 | 424 | 6072 | 257 | 2.33 | Explicit quota-spend workflow | L1; task scheduling | none |
| existing:brand-system-designer | 2 | 1 | 384 | 5784 | 240 | 2.08 | Only surviving branding role | L2; extension favicon/social assets | none |
| existing:frontend-design | 2 | 1 | 255 | 9476 | 300 | 1.66 | UI generator; narrow to frontend work | L12/M4; backend misfires; refinement is distinct | none |
| existing:last30days | 3 | 2 | 249 | 31694 | 854 | 0.94 | Below cutoff; explicit user override to KEEP | L3/X9; distinct recent-digest research | none |

## ADD

| ID / name | Value | Uniq | Desc chars | Body B | Cost tok | Score | Why | Evidence | Survivor |
| pr-39:vercel-react-best-practices | 3 | 2 | 78 | 7582 | 209 | 3.83 | Distinct React/Next performance role | 7 all-cwd reads; 12 matching repos | none |
| pr-33:skill-eval | 2 | 1 | 107 | 8162 | 230 | 2.17 | Task benchmark complements catalog auditor | 3 all-cwd reads; current efficiency work | none |
| pr-12:grok-cli-handoff | 2 | 1 | 176 | 4911 | 166 | 3.00 | Remote-assistant to local-CLI protocol | 1 all-cwd read; active delegation role | none |
| pr-46:shadcn | 2 | 1 | 137 | 8000 | 234 | 2.13 | Only component-library skill; trim required | 7 all-cwd reads; projected body; repo use unverified | none |
| pr-38:impeccable | 4 | 2 | 94 | 12195 | 328 | 3.05 | Pinned same-slot swap; shorter trigger | 22 all-cwd reads; frontend umbrella | none |
| pr-37:feedback-memory | unknown | unknown | unknown | unknown | unknown | unknown | Keeper update; no new catalog slot | not scored; unchanged description; +~1.2 KB body/~30 weighted tok; keeper L32/F28 | none |
| pr-55:file-size-guard | unknown | unknown | 0 | unknown | unknown | unknown | Hook complements on-demand size audit | not scored; zero recurring tokens; commit-time file cap | none |
| existing:twitter-docs | 3 | 2 | 253 | 3042 | 139.3 | 5.74 | Only skill owning tweet media capture and docs provenance | 2027-01-01 four X posts, 40 images via Discord unfurls | none |
| existing:browser-game-feel | 4 | 2 | 393 | 9880 | 345.25 | 2.90 | Only skill owning gameplay feel and game systems; web-fps keeps performance | 2027-01-01 eight field-note cards via a Discord message ID; three eval cases with baselines | none |
| existing:game-visual-fidelity | 4 | 2 | 379 | 9736 | 338.15 | 2.96 | Only skill owning game look fidelity; feel and frame budget stay separate | 2027-01-01 user-pasted 21-lever fidelity checklist; three eval cases with baselines | none |

## REJECT

| ID / name | Value | Uniq | Desc chars | Body B | Cost tok | Score | Why | Evidence | Survivor |
| pr-53:motion-prompt | 1 | 1 | 134 | 14580 | 398 | 0.75 | No motion-heavy role; existing coverage | 3 all-cwd reads; 654-line CLI | existing:impeccable, existing:frontend-design |
| pr-54:huashu-art-motion | 0 | 2 | 205 | 2000 | 101 | 1.98 | No film work; disproportionate import | 1092 files/~20 MB plus nested Git objects; film production | none |
| pr-34:anthropic-frontend-design | 2 | 0 | 204 | 9550 | 289 | 1.38 | Near-duplicate frontend generator | 8 all-cwd reads vs survivor 36; same role | existing:frontend-design |
| pr-36:ui-ux-pro-max | 1 | 0 | 147 | 3412 | 122 | 1.64 | Already culled duplicate UI role | L0 in filtered sessions; frontend | existing:impeccable, existing:frontend-design |
| pr-35:stitch-design-md | 0 | 1 | 125 | 9177 | 260 | 0.38 | Needs unused external integration | No matching projects; design documentation | existing:impeccable |
| pr-25:canvas-ui | 1 | 1 | 104 | 3012 | 101 | 2.96 | No GPU-effects repository need | 7 all-cwd reads; low-value effects role | existing:frontend-design |
| pr-16:caveman | 1 | 2 | 203 | 4677 | 167 | 2.39 | Style mode without session evidence | No supporting sessions; installer/hash overhead | none |

## Culled

Keep removed candidates here; re-admission needs new evidence addressing the
original reason. The CULL table includes approved manual follow-ups as well as
retired sources; only the history records below assert a change tonight.
MERGED-INTO preserves useful behavior in its survivor. The old Impeccable remains
KEEP until the approved replacement actually lands.

### CULL

| ID / name | Value | Uniq | Desc chars | Body B | Cost tok | Score | Why | Evidence | Survivor |
| existing:paper-shaders | 1 | 1 | 69 | 3340 | 100 | 2.98 | Unused GPU-effects specialization | L0 in 60d; UI effects | existing:impeccable |
| existing:cto-jarvis | 0 | 0 | 204 | 4000 | 151 | 0.00 | Stale Codex-only fleet overseer; unused; Discord bridge does not use it | L1 in 60d, none since; skill deleted 2026-12-22 | none |
| existing:trickle-ui | 1 | 1 | 111 | 3313 | 110 | 2.71 | Unused UI specialization | L0 in 60d; frontend | existing:impeccable |
| existing:no-comments | 1 | 2 | 240 | 4153 | 163 | 2.44 | No observed need for style mode | L0 in 60d; comment style | none |
| existing:pstack | 1 | 1 | 117 | 3858 | 125 | 2.39 | Low-value unused workflow | L0 in 60d; role not detailed | none |
| existing:gh-fix-ci | 1 | 2 | 316 | 3641 | 170 | 2.35 | No observed CI-debugging demand | L0 in 60d; CI workflow | none |
| existing:motion-primitives | 1 | 1 | 182 | 3947 | 144 | 2.08 | Unused motion specialization | L0 in 60d; UI motion | existing:impeccable |
| existing:open-pr | 1 | 2 | 277 | 6034 | 220 | 1.82 | Unused; direct-push workflow dominates | L0/R14; PR authoring | none |
| existing:leetcode-init | 0 | 2 | 217 | 2417 | 114 | 1.74 | No matching repository work | No matching repos in sampled top 20 | none |
| existing:ui-ux-pro-max | 1 | 0 | 148 | 3413 | 122 | 1.63 | Duplicate UI-design role | L0 in 60d; frontend | existing:impeccable, existing:frontend-design |
| existing:screenshot | 1 | 1 | 223 | 7965 | 254 | 1.18 | Rare; browser workflow survives | L1; visual capture | existing:playwright |
| existing:transcribe | 0 | 1 | 219 | 2883 | 126 | 0.79 | No matching audio work | L0; no matching repo role | none |
| existing:pdf | 0 | 1 | 251 | 2733 | 131 | 0.76 | No matching PDF work | L0; no matching repo role | none |
| existing:find-skills | 0 | 1 | 304 | 5472 | 212 | 0.47 | Unused discovery workflow | L0 in 60d; skill discovery | none |
| existing:design-taste-frontend | 1 | 0 | 203 | 21398 | 585 | 0.34 | Large unused generator duplicate | L0/R18; frontend generation | existing:frontend-design |
| existing:playwright-interactive | 1 | 0 | 97 | 31753 | 818 | 0.24 | Large rare browser duplicate | L1; 31753 B body | existing:playwright |
| existing:ui-styling | 0 | 0 | 490 | 10045 | 373 | 0.00 | Unused branding/component overlap | L0 in 60d; UI styling | existing:brand-system-designer |
| existing:typeset | 0 | 0 | 141 | 5780 | 179 | 0.00 | Refinement covered by umbrella | L0–4; mostly misfires in group; UI refinement | existing:impeccable |
| existing:slides | 0 | 0 | 141 | 1137 | 63 | 0.00 | No matching slide work | L0 in 60d; presentation design | existing:brand-system-designer |
| existing:scroll-world | 0 | 0 | 918 | 49544 | 1468 | 0.00 | Largest unused body | L0 in 60d; immersive UI | none |
| existing:review-animations | 0 | 0 | 160 | 8407 | 250 | 0.00 | Unused motion overlap | L0 in 60d; motion review | existing:impeccable |
| existing:redesign-existing-projects | 0 | 0 | 226 | 15290 | 438 | 0.00 | Unused frontend-generator variant | L0 in 60d; frontend redesign | existing:frontend-design |
| existing:quieter | 0 | 0 | 117 | 5104 | 156 | 0.00 | Refinement covered by umbrella | L0–4; mostly misfires in group; UI refinement | existing:impeccable |
| existing:polish | 0 | 0 | 124 | 8232 | 236 | 0.00 | Refinement covered by umbrella | L1–4/M3; design refinement | existing:impeccable |
| existing:overdrive | 0 | 0 | 227 | 9995 | 306 | 0.00 | Refinement covered by umbrella | L0–4; mostly misfires in group; UI refinement | existing:impeccable |
| existing:optimize | 0 | 0 | 139 | 7860 | 231 | 0.00 | Refinement covered by umbrella | L1–4/M1; design refinement | existing:impeccable |
| existing:openai-docs | 0 | 0 | 375 | 5335 | 227 | 0.00 | Duplicate maintained system skill | L2; product/API documentation | system:openai-docs |
| existing:onboard | 0 | 0 | 150 | 8494 | 249 | 0.00 | Refinement covered by umbrella | L1–4/M1; design refinement | existing:impeccable |
| existing:normalize | 0 | 0 | 68 | 4125 | 120 | 0.00 | Refinement covered by umbrella | L0–4; mostly misfires in group; UI refinement | existing:impeccable |
| existing:minimalist-ui | 0 | 0 | 146 | 8134 | 239 | 0.00 | Unused frontend-generator variant | L0 in 60d; frontend generation | existing:frontend-design |
| existing:metaprompt-alxve | 0 | 0 | 490 | 3472 | 209 | 0.00 | Duplicate prompt-authoring job | L0/X3; survivor L37 | existing:metaprompt |
| existing:imagegen | 0 | 0 | 331 | 9946 | 331 | 0.00 | Duplicate maintained system skill | L0; image generation | system:imagegen |
| existing:high-end-visual-design | 0 | 0 | 235 | 10827 | 329 | 0.00 | Unused frontend-generator variant | L0 in 60d; frontend generation | existing:frontend-design |
| existing:harden | 0 | 0 | 170 | 9036 | 268 | 0.00 | Refinement covered by umbrella | L1–4/M1; design refinement | existing:impeccable |
| existing:full-output-enforcement | 0 | 0 | 204 | 2810 | 121 | 0.00 | Unused generic output mode | L0 in 60d; response completeness | none |
| existing:extract | 0 | 0 | 181 | 3945 | 143 | 0.00 | Refinement covered by umbrella | L0–4; mostly misfires in group; UI refinement | existing:impeccable |
| existing:distill | 0 | 0 | 112 | 6250 | 184 | 0.00 | Refinement covered by umbrella | L0–4; mostly misfires in group; UI refinement | existing:impeccable |
| existing:design-system | 0 | 0 | 277 | 6875 | 241 | 0.00 | Unused branding-suite overlap | L0 in 60d; design tokens | existing:brand-system-designer |
| existing:design | 0 | 0 | 617 | 12322 | 462 | 0.00 | Unused broad branding-suite overlap | L0 in 60d; brand/design work | existing:brand-system-designer |
| existing:delight | 0 | 0 | 144 | 9993 | 285 | 0.00 | Refinement covered by umbrella | L1–4/M1; design refinement | existing:impeccable |
| existing:critique | 0 | 0 | 180 | 5660 | 186 | 0.00 | Refinement covered by umbrella | L0–4; mostly misfires in group; UI refinement | existing:impeccable |
| existing:colorize | 0 | 0 | 131 | 6870 | 204 | 0.00 | Refinement covered by umbrella | L0–4; mostly misfires in group; UI refinement | existing:impeccable |
| existing:clarify | 0 | 0 | 125 | 6750 | 200 | 0.00 | Refinement covered by umbrella | L1–4/M1; design refinement | existing:impeccable |
| existing:brand | 0 | 0 | 184 | 2939 | 119 | 0.00 | Unused branding-suite overlap | L0 in 60d; brand voice/assets | existing:brand-system-designer |
| existing:bolder | 0 | 0 | 133 | 6714 | 201 | 0.00 | Refinement covered by umbrella | L0–4; mostly misfires in group; UI refinement | existing:impeccable |
| existing:banner-design | 0 | 0 | 498 | 8326 | 332 | 0.00 | No matching banner work | L0 in 60d; banner design | existing:brand-system-designer |
| existing:audit | 0 | 0 | 195 | 6216 | 204 | 0.00 | Refinement covered by umbrella | L0–4; mostly misfires in group; UI refinement | existing:impeccable |
| existing:arrange | 0 | 0 | 152 | 7390 | 222 | 0.00 | Refinement covered by umbrella | L0–4; mostly misfires in group; UI refinement | existing:impeccable |
| existing:animate | 0 | 0 | 135 | 7637 | 224 | 0.00 | Refinement covered by umbrella | L0–4; mostly misfires in group; UI refinement | existing:impeccable |
| existing:adapt | 0 | 0 | 144 | 7107 | 213 | 0.00 | Refinement covered by umbrella | L1–4/M0; design refinement | existing:impeccable |
| existing:21st-registry | 0 | 0 | 969 | 18139 | 695 | 0.00 | Unused vendored catalog workflow | L0 in 60d; component publishing | none |
| existing:21st-design-sync | 0 | 0 | 496 | 5005 | 249 | 0.00 | Unused vendored catalog workflow | L0 in 60d; theme publishing | none |
| existing:21st-cli-use | 0 | 0 | 608 | 5010 | 277 | 0.00 | Unused vendored catalog workflow | L0 in 60d; component lookup | none |
| existing:21st-ai | 0 | 0 | 726 | 5414 | 316 | 0.00 | Unused vendored generation workflow | L0 in 60d; UI generation | none |

### MERGED-INTO

| ID / name | Value | Uniq | Desc chars | Body B | Cost tok | Score | Why | Evidence | Survivor |
| existing:long-task-harness | 2 | 0 | 366 | 3556 | 180 | 2.22 | Fold acceptance criteria into handoff | L12/F7; overlapping long-task workflow | existing:context-handoff |
| existing:readme | 4 | 2 | 72 | 5930 | 166.3 | 6.02 | Former README audit name; merged into the launch skill | 2026-12-23 rename and screenshot capture; L110/F109; public READMEs | existing:gh-publish |
| existing:commit-plan | 1 | 0 | 344 | 7734 | 279 | 0.72 | Fold planning-only branch into survivor | L0/X1; superseded planning workflow | existing:commit-plan-push |
| existing:teach-impeccable | 2 | 0 | 149 | 3037 | 113 | 3.53 | Setup behavior folded into UI generator | L7/M2; setup in 5 frontend repos | existing:frontend-design |
| existing:impeccable | 4 | 2 | 896 | 12510 | 536 | 1.86 | Current umbrella; pending same-slot swap | L10/M0; frontend; setup in 5 repos | pr-38:impeccable |

## Current inventory and removal history

The JSON below is the machine-readable companion to the 101 scored entries.
`active` means enabled by current repo sources/configuration, not merely present
in a home directory. Its current public descriptions and hashes detect trigger drift and make
overlap searchable. Private installed descriptions are not calibration evidence;
any future sanitized description must label its redaction explicitly. `unranked` gives detectable built-ins, plugin
exports and extra upstream skills their detected public descriptions and jobs; their value,
uniqueness, cost and score are **unknown** (not individually audited).

Run `scripts/sync-vetted-skills --check` before committing a source change. The
script reads config and install scripts without executing them. Refresh this
snapshot in the same change; the script deliberately never rewrites verdicts.
The inventory lists detected installed copies separately, including orphaned
CULL/MERGED-INTO copies. No installed upstream files were deleted. An unranked
entry is inventory coverage, not admission PASS. Inactive audit/PR rows remain
available for precedent; absence from `active` means no configured source here.

Sources are logical labels: repo-authored/mirror, external/exposure, installer,
plugin, agents/claude/codex and upstream-cache. Bundled test fixtures, alternate
agent copies inside a package and unenabled plugin download caches are excluded;
source exports, configured plugin exports and directly exposed installed skills
are inventoried. Configured external exports must be readable; an unavailable
source is an error rather than a fabricated empty inventory. Host-only culls
without a retirement record remain manual follow-ups, not removals tonight.

All history records retain date, reason, aggregate evidence and survivor. The
pending commit marker states that no cull SHA exists yet; it must be resolved
from real Git history after a commit becomes possible, or filled in next pass.
A commit cannot embed its own SHA; keep pending evidence honest.

```json
{
  "active": {
    "external:higgsfield:higgsfield-brandkit": {
      "candidate": "external:higgsfield:higgsfield-brandkit",
      "description": "Create and extend complete visual brand systems through the Higgsfield CLI and bundled deterministic local tooling: palettes, SVG logo marks, typography, mockups, social graphics, packaging, signage, merchandise, posters, presentation decks, and editable PPTX/PDF brandbooks. Preserves official supplied assets, persists approvals locally, and regenerates only dependent outputs. Use when: \"create a brand kit\", \"make a visual identity\", \"design a logo and brandbook\", \"apply this logo to branded assets\", \"make packaging or signage\", or \"extend our existing branding\". Chain with higgsfield-generate for general image production and Marketing Studio brand-kits when importing website metadata for ads. NOT for unbranded image generation (use higgsfield-generate), product catalog photography (use higgsfield-product-photoshoot), website implementation (use higgsfield-websites), or native Figma/Canva/PSD/AI delivery.",
      "description_sha256": "3822130f5e6b1269d1501be023dadaf69d9ca78fddef5266830d14c4f783dfbf",
      "job": "Create visual brand systems, brandbooks and branded assets.",
      "scopes": [
        "external:higgsfield"
      ]
    },
    "external:higgsfield:higgsfield-generate": {
      "candidate": "external:higgsfield:higgsfield-generate",
      "description": "Generate images/videos/3D assets/audio via Higgsfield AI. Defaults: GPT Image 2.5 for image/design/text, Seedance 2.5 for video, Nano Banana 2 for cartoon characters, Marketing Studio for ads, Seed Audio 1.0 for audio. Use when: \"generate an image\", \"make a video\", \"animate this photo\", \"image-to-video\", \"edit/stylize/remix this image\", \"reframe this video\", \"edit this video from a sketch\", \"create a 3D model/GLB\", \"create a sound effect\", \"make music\", \"text-to-audio\", \"create an ad\", \"make a UGC video\", \"unboxing\", \"presenter video\", \"import product from URL\", or \"analyze video virality\". Supports generic generation, workflows, Marketing Studio, and Virality Predictor. Chain with higgsfield-soul-id for face/identity consistency. NOT for: Soul training, brand systems/brandbooks (use higgsfield-brandkit), photoshoots, cards, YouTube thumbnails (use higgsfield-youtube-thumbnail), explainers (use higgsfield-video-explainer), playable games/assets (use higgsfield-websites), or TTS.",
      "description_sha256": "bea5f0d7886e407c059aeacfeaec374f0b7b62ac3911905ecc095d4cf1d55678",
      "job": "Generate images, videos, 3D assets and audio through hosted media workflows.",
      "scopes": [
        "external:higgsfield"
      ]
    },
    "external:higgsfield:higgsfield-marketplace-cards": {
      "candidate": "external:higgsfield:higgsfield-marketplace-cards",
      "description": "Generate marketplace product image cards through Higgsfield: compliant main image, secondary product images, and A+ style content modules. Use when the user asks for marketplace listing images, product detail cards, secondary product images, product infographics, lifestyle listing shots, A+ style content, marketplace image sets, or sales-ready product visuals. Backend owns marketplace compliance references and prompt templates; this skill only routes user intent to the CLI. NOT for generic brand product photography without marketplace/listing context (use higgsfield-product-photoshoot), video generation or UGC ads (use higgsfield-generate), or Soul Character training (use higgsfield-soul-id).",
      "description_sha256": "107ab705791494d2a7bf605248f039725ce977462f1622faf0f364820d067f99",
      "job": "Produce compliant product-listing image sets and marketplace cards.",
      "scopes": [
        "external:higgsfield"
      ]
    },
    "external:higgsfield:higgsfield-product-photoshoot": {
      "candidate": "external:higgsfield:higgsfield-product-photoshoot",
      "description": "Generate brand-quality product images through Higgsfield product-photoshoot prompt enhancement on GPT Image 2 / gpt_image_2. Entry point for professional brand/product visuals. Use when: \"product photo\", \"studio shot\", \"lifestyle image\", \"Pinterest pin\", \"hero/banner\", \"carousel\", \"ad creative\", \"Meta ads\", \"virtual try-on\", \"model wearing\", \"person holding product\", \"closeup with hands\", \"levitating/floating/splash product\", \"CGI/surreal product\", \"restyle\", \"seasonal/aesthetic variation\", or any product, brand, or paid-social creative. Modes: product_shot, lifestyle_scene, closeup_product_with_person, moodboard_pin, hero_banner, social_carousel, ad_creative_pack, virtual_model_tryout, conceptual_product, restyle. Backend assembles the final prompt; never freehand it. NOT for: no-product text-to-image (use higgsfield-generate), branded avatar video (use higgsfield-generate Marketing Studio), marketplace listing cards (use higgsfield-marketplace-cards), Soul Character training (use higgsfield-soul-id).",
      "description_sha256": "e351402a55188e3efc3f0a0b2aa05b9821dd96eb9377b7b7c5dfbaf3238ef290",
      "job": "Generate studio and lifestyle product photography and advertising creative.",
      "scopes": [
        "external:higgsfield"
      ]
    },
    "external:higgsfield:higgsfield-soul-id": {
      "candidate": "external:higgsfield:higgsfield-soul-id",
      "description": "Train a Soul Character — a personalized model on a person's face that Higgsfield uses for identity-faithful image and video generation. Use when: \"create my Soul\", \"train my face\", \"make my digital twin\", \"build me an avatar\", \"learn my appearance\", \"create a character of me\", \"set up identity for video\", \"I want my face in generated images\". Chain: train Soul (one-time, returns reference_id) → use in higgsfield-generate via `--soul-id <id>` with models like `text2image_soul_v2` or `soul_cinematic`. NOT for: one-shot face swaps (use higgsfield-generate with --image), named-character / non-photo avatars (use higgsfield-generate with prompt).",
      "description_sha256": "5f3dcc0e7d41e1520c82eb285da87dc91b74bd3b39a34fe4bac1ae13c5edfe09",
      "job": "Train a personalized face model for consistent identity in generated media.",
      "scopes": [
        "external:higgsfield"
      ]
    },
    "external:higgsfield:higgsfield-video-explainer": {
      "candidate": "external:higgsfield:higgsfield-video-explainer",
      "description": "Build a complete non-photoreal narrated explainer or story video from ordered 10-second blocks: one narrator, one universal style key, one Seed Audio take and one Gemini Omni clip per block, then server-side assembly with explainer_video. Use when: \"make an explainer video\", \"explain this in a video\", \"turn this topic or document into a narrated video\", \"tell this story as an animated video\", \"make a faceless narrated video\", or \"show me explainer styles\". Supports live CMS presets, custom style references, mascot/faceless modes, two aspects, and optional burned subtitles. NOT for: photoreal films, ads/UGC, talking heads, podcasts, motion typography reels, one-off clips without narration, or editing a finished video.",
      "description_sha256": "6dfbafaefacd34f1ef11b74f1bbcd074175fdbb24e4541e6669b9764ce47e26f",
      "job": "Assemble narrated non-photoreal explainer videos from ordered blocks.",
      "scopes": [
        "external:higgsfield"
      ]
    },
    "external:higgsfield:higgsfield-websites": {
      "candidate": "external:higgsfield:higgsfield-websites",
      "description": "Build, edit, and deploy full-stack websites, apps and games via the Higgsfield CLI (`higgsfield website …`). Each is a React 19 + TanStack Start SSR app in one Cloudflare Worker (D1/R2/KV/DO/Containers). THREE product types, picked via `--type` on create: `website` (standalone, no Higgsfield integration — references/website-flow.md), `app` (Sign in with Higgsfield + fnf SDK, Quanta — references/app-flow.md), `game` (realtime multiplayer rooms — references/game-flow.md). Routes to the right flow; each carries its own rules and deploy/publish gates. Use when: \"build me a website\", \"make a landing page\", \"create a web app\", \"build a SaaS dashboard / portfolio\", \"make me a game\", \"deploy this site\", \"publish\". Also owns GAME ART: \"make a spritesheet\", \"tileable texture\", \"animate a 3D character\", game music/SFX — see the game-* references. NOT for: single image/video/audio generation (higgsfield-generate), product photos (higgsfield-product-photoshoot), marketplace cards (higgsfield-marketplace-cards).",
      "description_sha256": "60f80305e53f1a2fc1bb462daf51c763965c51b2530af4f003e11a538918882a",
      "job": "Build and deploy websites, web apps and games through a hosted CLI.",
      "scopes": [
        "external:higgsfield"
      ]
    },
    "external:higgsfield:higgsfield-youtube-thumbnail": {
      "candidate": "external:higgsfield:higgsfield-youtube-thumbnail",
      "description": "Create high-click-through YouTube thumbnails and vertical video covers through the Higgsfield CLI. Builds a truthful information-gap concept, preserves up to three referenced identities, supports logos and controlled variants, renders the main image with Nano Banana Pro, and applies focused Seedream edits. Use when: \"make a YouTube thumbnail\", \"thumbnail for this video\", \"MrBeast-style cover\", \"Shorts cover\", or \"Instagram video cover\". Chain after any video workflow once its truthful topic and visual direction are known. NOT for producing the video itself (use higgsfield-generate), product catalog photos (use higgsfield-product-photoshoot), or marketplace cards (use higgsfield-marketplace-cards).",
      "description_sha256": "f574b848fe6bf7d9c66b2fa31ed053051ffe2553a8285cccc3d49b866d0e6dfc",
      "job": "Design and render YouTube thumbnails and vertical video covers.",
      "scopes": [
        "external:higgsfield"
      ]
    },
    "plugin:ponytail:ponytail:ponytail": {
      "candidate": "plugin:ponytail:ponytail:ponytail",
      "description": "Lazy senior dev mode: the smallest change that fully solves the task, and a reply a busy human understands in one read. Use on any coding task (writing, fixing, refactoring, reviewing, choosing dependencies) and when the user says \"ponytail\", \"be lazy\", \"simplest solution\", \"yagni\", or complains about over-engineering or bloat. Levels: lite, full (default), ultra.",
      "description_sha256": "de1f2db1dfbb09257c1ade45fcda93b5a597fedbd1e01064e8d6778d137a3cfe",
      "job": "Minimize implementation scope while finishing the requested coding task and validation.",
      "scopes": [
        "plugin:ponytail@ponytail"
      ]
    },
    "plugin:ponytail:ponytail:ponytail-audit": {
      "candidate": "plugin:ponytail:ponytail:ponytail-audit",
      "description": "Quality audit of a whole repo: bugs, security holes, what breaks under real load, risky code without tests, slow paths, and what to delete, merge or split. Ranked, each finding explained in plain English. One-shot report, changes nothing. Use for \"audit this codebase\", \"review the whole repo\", \"find bloat\", \"what can I delete\", /ponytail-audit.",
      "description_sha256": "8f77ee4a693d97da2d57c553f910253d7b2080d0f012e0d2c8ba2ee207c08b8b",
      "job": "Audit an entire repository for correctness, security, performance and unnecessary code.",
      "scopes": [
        "plugin:ponytail@ponytail"
      ]
    },
    "plugin:ponytail:ponytail:ponytail-debt": {
      "candidate": "plugin:ponytail:ponytail:ponytail-debt",
      "description": "List every `shortcut:` comment (and older `ponytail:` ones) as a debt ledger. One-shot report, changes nothing. Use for \"ponytail debt\", \"what did ponytail defer\", \"list the shortcuts\", /ponytail-debt.",
      "description_sha256": "5ed37fba8ec8941aa34bee75287f8b0dd848e45d2f9690fdb3bcec99629a0b9e",
      "job": "List recorded shortcut comments as a debt ledger.",
      "scopes": [
        "plugin:ponytail@ponytail"
      ]
    },
    "plugin:ponytail:ponytail:ponytail-gain": {
      "candidate": "plugin:ponytail:ponytail:ponytail-gain",
      "description": "Show ponytail's measured savings (code, cost, speed) from the benchmark. One-shot display. Use for /ponytail-gain, \"what does ponytail save\", \"ponytail impact\".",
      "description_sha256": "5b8b52a47dd6063c4ac968648e9cf2a20fa484798416904df4f9bc94fa1ba1ae",
      "job": "Report measured code, cost and speed savings from benchmarks.",
      "scopes": [
        "plugin:ponytail@ponytail"
      ]
    },
    "plugin:ponytail:ponytail:ponytail-help": {
      "candidate": "plugin:ponytail:ponytail:ponytail-help",
      "description": "Quick reference for ponytail levels, skills and commands. One-shot display. Use for /ponytail-help, \"ponytail help\", \"how do I use ponytail\".",
      "description_sha256": "eb61b1dfe5dc3fea2493e7aceef5e9a7b612d2daa1cd595b07788e7e2d161da4",
      "job": "Explain Ponytail modes, levels and commands.",
      "scopes": [
        "plugin:ponytail@ponytail"
      ]
    },
    "plugin:ponytail:ponytail:ponytail-review": {
      "candidate": "plugin:ponytail:ponytail:ponytail-review",
      "description": "Quality review of a change: is the logic right, is it safe, does it hold under real load, is risky code tested, is it fast enough, and is every line needed. Reads the connected code, not only the diff. Each finding is explained in plain English. Use for \"review this\", \"code review\", \"review the last commit\", \"review my PR\", \"is this over-engineered\", /ponytail-review.",
      "description_sha256": "0cfc3691a350f43862104dd4fd6e7fdaa2d0991a915b073b6d458095cb13a52c",
      "job": "Review a code change for correctness, risk, performance and unnecessary code.",
      "scopes": [
        "plugin:ponytail@ponytail"
      ]
    },
    "repo-mirror:brand-system-designer": {
      "candidate": "existing:brand-system-designer",
      "description": "Use this skill when the user wants logo design, brand identity, visual direction, color palette selection, typography pairing, SVG logo concepts, favicon creation, Open Graph assets, or a lightweight brand guide for a product, app, website, startup, or repo. Do not use this skill for general UI implementation unless the task is specifically about brand identity or visual language.",
      "description_sha256": "62053598dcf13f707849300c232f06155924a9e29af455b78ea9c25fb57a99e3",
      "job": "Design brand identity, logo, typography, favicon and social assets.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-mirror"
      ]
    },
    "repo:ai-workflow-doctor": {
      "candidate": "existing:ai-workflow-doctor",
      "description": "Use to audit repo AI instructions, skill catalogs, references, provenance, duplication, context size or workflow drift; before/after instruction optimization.",
      "description_sha256": "b9306117b7d2f25a27432994699ccbb4060de57ac7a5d44d43420c83c1905e39",
      "job": "Audit AI instructions, skill catalogs, duplication and workflow drift.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:blood-app": {
      "candidate": "existing:blood-app",
      "description": "Use when porting or rewriting a project into Blood, or starting a new Blood app in Kevin's house style. Triggers on \"rewrite X in Blood\", \"Blood port\", \"port picom/fondly to Blood\", a new Blood project under /home/kevin/coding/blood, a checkout with workspace.blood, or any work that must match the bond, bitty, blooddisk, bls, burst and bvid conventions.",
      "description_sha256": "fd3131256da678e67b9481bd791dfb72ece34d39371d125e662598826322b443",
      "job": "Build Blood apps and port projects with pinned dependencies and tested platform boundaries.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:sound-create": {
      "candidate": "existing:sound-create",
      "description": "Use when composing original beats, scoring animation or rendering MIDI and sound effects with blood-sound.",
      "description_sha256": "f70e7ae4df1252ea1d026b526d8a040e6bc1626c7eacd50eb3fdaa0cde4d4eb5",
      "job": "Render original blood-sound beats and synchronize motion.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:blood-cli": {
      "candidate": "existing:blood-cli",
      "description": "Use when adding or changing a Blood CLI entry point, its flags, help text, exit codes or stdout and stderr output. Not for script emoji hierarchy and NO_COLOR rules outside Blood (cli-output).",
      "description_sha256": "911913ee65b2932e03fc45947bc4f74ba4cb1cf6c64148759349d90227be25db",
      "job": "Own the Blood CLI entry, flags, help, exit codes and stdout contract.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:blood-gui": {
      "candidate": "existing:blood-gui",
      "description": "Use when building or changing a native X11 or desktop GUI in Blood, including a change to the first-party pkg/ui stack. Not for choosing or using the BloodHeroUI component API (blood-heroui).",
      "description_sha256": "499e546cfd95941bd9ea169f9c049590337caf96cda7afd7a539b692955834f2",
      "job": "Own vendored pkg/ui, patches, focus and desktop theme sources.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:blood-heroui": {
      "candidate": "existing:blood-heroui",
      "description": "Use when a Blood GUI needs many typed controls, charts or icons and you must choose between first-party pkg/ui and BloodHeroUI (PoraUI) on Linux, macOS, Windows or web. Not for retheming the shared Blood palette (blood-ux).",
      "description_sha256": "f812c9d7a9afda7d58e2103d97eecaabd3116bedbc8f50d921873221d04e5f93",
      "job": "Own the BloodHeroUI choice, Linux setup and typed component API.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:blood-publish": {
      "candidate": "existing:blood-publish",
      "description": "Use when publishing or refreshing a Blood project's public surfaces (blood-stack origin, Blink audit, OG card, bloodstack.dev inventory, changelog, live check). Not for README, About or topic polish on its own (gh-publish).",
      "description_sha256": "158541015654f84c5fa5c982099341ee41a6bddc07f8f96b6472693bdf2c088f",
      "job": "Own the Blood publish layer: org, Blink audit, card, inventory, changelog.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:blood-shot": {
      "candidate": "existing:blood-shot",
      "description": "Use when a Blood project needs a launch trailer, demo film, README hero video or recorded walkthrough. Bloodshot is the code-first film studio, a film is a function of time to image, and this skill carries the Linux install, the film project shape and proof by frame hash. Not for stills, GIFs or OG cards (img-gen).",
      "description_sha256": "7197450dbfd392756966ad778bda8ccdb1e3a8219faa7ebab15a74c77b34c6c9",
      "job": "Own Bloodshot films, Linux install and film project shape.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:blood-taste": {
      "candidate": "existing:blood-taste",
      "description": "Use when naming, commenting on, or writing help, README, CHANGELOG or commit text in Kevin's Blood projects, so short b-names, one-sentence comments, measured status and terse help match the house voice. Not for chat voice (caveman).",
      "description_sha256": "c0134d91e1431b7745c9d150e452e0bd4753ace71dc218ad03ba99c2974903d6",
      "job": "Own Blood naming, comments, help, README and changelog voice.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:blood-tui": {
      "candidate": "existing:blood-tui",
      "description": "Use when building or changing a Blood terminal UI that draws a full-screen frame. Not for one-shot script output (cli-output) or TypeScript and Rust TUIs (tui).",
      "description_sha256": "0862e249e20114abdf96d5aa10d3ef316472c03654a1411c8b28e7410834c4c9",
      "job": "Own Blood pkg/tui frames, keys, states and the scriptable path.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:blood-ux": {
      "candidate": "existing:blood-ux",
      "description": "Use when styling or adding interaction to any Blood surface, web, GUI, TUI or CLI, so it keeps the fixed identity and the cross-cutting UX floor. Not for Lavish artifacts or dashboards (dark-theme).",
      "description_sha256": "d7395543e98fe4ff7817852758688ffcf999dec1f370aa1f4278bc72cea4e324",
      "job": "Own the Blood identity tokens and the cross-cutting UX floor.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:blood-web": {
      "candidate": "existing:blood-web",
      "description": "Use when building, serving or verifying a Blood web app or browser game that compiles to WebAssembly. Not for native desktop windows or GUI toolkits (blood-gui).",
      "description_sha256": "54ff691788c23a1e3c0124bcbc20997c206dab1907c9448827f71b71ace68e43",
      "job": "Own the wasm build, serve, verify and OG card pipeline.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:brand-system-designer": {
      "candidate": "existing:brand-system-designer",
      "description": "Use for logo design, brand identity, color palette, typography pairing, SVG logo, favicon, Open Graph assets or a brand guide for a product or repo. Not for general UI implementation.",
      "description_sha256": "3bb6fec8b3f7094a31be0ae5e3b429804aa61796ecd1210f8db66c32ff1462a6",
      "job": "Design brand identity, logo, typography, favicon and social assets.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:browser-game-feel": {
      "candidate": "existing:browser-game-feel",
      "description": "Use when a browser game feels stiff, floaty or like a demo: object pooling, fixed-timestep gameplay, screen shake, camera lerp with deadzone, spatial-hashed collisions, state-machine enemies, predictive aiming, pitch-varied sound. Also for frame-rate-dependent movement, weightless hits, jittery camera, collision scaling, or stutter under load. Not frame-rate or quality presets: see web-fps.",
      "description_sha256": "8a57035352523c8afd145756662dc3578fd8826cfb39a51758bc42533db94683",
      "job": "Route a game-feel complaint to one gameplay system and fix its cause.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:game-visual-fidelity": {
      "candidate": "existing:game-visual-fidelity",
      "description": "Use when a game scene, prop, character or generated asset looks flat, plastic or washed out. Covers PBR response, normal maps, weathering, decals, HDRI, contact shadows, AO, rim light, subsurface, micro-bevels, panel seams, silhouette, clutter, ACES, fog, bloom, DOF, plus prompts for textures, models and renders. Not gameplay feel (browser-game-feel) or frame budget (web-fps).",
      "description_sha256": "4335aa8561aaa84f9c4b2679e70fc122a882f6b689b520d63593ff9faa870f9e",
      "job": "Run the material, lighting, geometry and camera fidelity pass on game looks and asset prompts.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:cli-output": {
      "candidate": "existing:cli-output",
      "description": "Use when asked to build, create, change or review any script or CLI that prints human-facing terminal output, to apply emoji hierarchy, aligned labels and actionable errors.",
      "description_sha256": "dfaa86507b15d3d200e6a564baed607c5991c46e6fc0029532beea08292325cc",
      "job": "Guide human-facing CLI/script output UX with emoji hierarchy, aligned labels and --plain/--details.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:commit-dirty": {
      "candidate": "existing:commit-dirty",
      "description": "Use only for current dirty Git commits/pushes: commit dirty, commit all dirty, commit and push this, or ship these changes. Excludes planning/history rewrites.",
      "description_sha256": "b0d9e9166445b9e475b6bbfe05c0995ba5240855caf0a6e3ce335c3684f3ee6f",
      "job": "Verify and ship all authorized dirty work in one commit.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:commit-plan-push": {
      "candidate": "existing:commit-plan-push",
      "description": "Use when planning dirty Git commits (`commit-plan`) or explicitly asked to plan, commit, and push or split and ship changes. Planning-only stays read-only.",
      "description_sha256": "5b9fdd09fd41fc1d6fb68369d96b8fb4f5b13dfe1ce5daf0ac644623dabd6b4e",
      "job": "Plan coherent dirty-work commits; optionally commit and push.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:commit-session": {
      "candidate": "existing:commit-session",
      "description": "Use for `commit-session`, `ship this session`, or committing only this Codex session: commit and push session-owned Git changes, preserving pre-existing or other-session dirty work. Excludes planning-only all-dirty shipping and history rewrites.",
      "description_sha256": "24b98538cc1e4d3df6271a6df737481a85ced74ff30990f4f6f342765e07cea1",
      "job": "Commit only changes attributable to the current session.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:context-handoff": {
      "candidate": "existing:context-handoff",
      "description": "Use for multi-session work, `harness this`, progress.md, or handing off and resuming work after interruption, context compression, agent transfer, or a context-window boundary.",
      "description_sha256": "81f914caced234c543b5d872cd770f32958b5527e5715d81e23a79d89333e679",
      "job": "Maintain acceptance criteria, evidence and handoff for long tasks.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:coordinated-plan": {
      "candidate": "repo:coordinated-plan",
      "description": "Use for a Dot and Firstmate coordinated plan with an Astra Max planning pass and a decision-complete Sol implementation handoff. Plans only; does not start execution.",
      "description_sha256": "11a21454a03770aa7d8efe322cc13501db40d6c1b073a4f64731d04dcc8186bf",
      "job": "Coordinate a decision-complete Dot/Firstmate plan for a separate executor.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:dark-theme": {
      "candidate": "existing:dark-theme",
      "description": "Use whenever you build or restyle a Lavish artifact, HTML page, dashboard, mockup, chart, slide or web UI and the user named no other look, so every surface lands on the GitHub dark palette (#0d1117 canvas, #161b22 panels, #30363d borders, #f0f6fc text).",
      "description_sha256": "08e0d6ad1f654fcdaaf580d9aa42890297a7b73eccd1752b359c62e05bf6b82c",
      "job": "Own the GitHub dark palette for Lavish artifacts, dashboards, charts and pages.",
      "kind": "repo",
      "name": "dark-theme",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ],
      "verdict": "KEEP"
    },
    "repo:discord-msg": {
      "candidate": "existing:discord-msg",
      "description": "Use when the user wants a short casual Discord message for friends summarizing anything (\"discord-msg\", \"tldr for the group chat\", \"make it a Discord msg\"); not bot alerts or webhooks.",
      "description_sha256": "df25a7b08e00fed2e4f91abb9c5400498952884b3e52ebedee02000814b22a37",
      "job": "Draft short casual friend-facing Discord summary messages from arbitrary input.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:discord-output": {
      "candidate": "existing:discord-output",
      "description": "Use when writing, changing or reviewing Discord messages, bot replies, webhooks, embeds or alerts to apply emoji hierarchy, concise scannable structure and safe mentions.",
      "description_sha256": "c7f0d47a29a994e8ae1c2a835e3bad89ed09b489bdd716b30294d4005474d7a3",
      "job": "Format Discord bot replies, webhooks, embeds and alerts for scannable chat UX.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:feedback-memory": {
      "candidate": "existing:feedback-memory",
      "description": "Use for durable user corrections or preferences about workflow, formatting, style, tooling, review or communication, and sessions needing prior feedback.log guidance.",
      "description_sha256": "e6a890ddb8d77fec31f35369d2faa1dc8f0d0427ab9570b5877b39bafec84845",
      "job": "Persist durable user preferences separately from bug lessons.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:fish-alias": {
      "candidate": "existing:fish-alias",
      "description": "Use when adding or replacing a fish command, directory or file shortcut from an abbreviation plus a command or path in linux-config.",
      "description_sha256": "04c55686785f8025848ba3c5b06abf7d4487cf8d23433aef6e560fe189bb0586",
      "job": "Maintain fish command, directory and file shortcuts.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:frontend-design": {
      "candidate": "existing:frontend-design",
      "description": "Use when building or redesigning frontend web interfaces such as pages, components, dashboards, or app UI.",
      "description_sha256": "cce7632448296bbc47ef49dee12318071242eafddaafa6b6c2dbfa058da63050",
      "job": "Generate or redesign frontend web interfaces; prepare design context.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:gauntlet": {
      "candidate": "existing:gauntlet",
      "description": "Use for a gauntlet or hill climb across scored cases. Evaluate, then optimize unless asked to evaluate only.",
      "description_sha256": "12b1ebca639a6df6b981d5ec8b2a6076df103c846f8b59ddf31961e404af7f66",
      "job": "Compare single changes across cases and validate the winner on unseen inputs.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:gh-prior-repos": {
      "candidate": "existing:gh-prior-repos",
      "description": "Use before building a new tool, feature or integration, or when asked to find open-source GitHub repos with code relevant to a task; search, rank, license-check and extract what to reuse.",
      "description_sha256": "373d3cca33513345c009541af2cc89f27a5b483e8e3d35b6cfe03340d9085711",
      "job": "Find, rank, license-check and reuse prior-art GitHub repositories and code.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:gh-publish": {
      "candidate": "existing:gh-publish",
      "description": "Polish a GitHub repository’s README, About, topics, screenshots and release presentation. Create, update or critique its social preview image with feedback at sharing size. Excludes app deployment and marketing sites.",
      "description_sha256": "4cb61d14db4883375e423a20e9eb5601c23b55290a9b423748d0cdc3dc22e035",
      "job": "Own public GitHub launch surfaces: README truth, About, topics, screenshots and social preview.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:github-vercel": {
      "candidate": "repo:github-vercel",
      "description": "Use when publishing a local web app to GitHub and linking it to a Vercel project for automatic production deployments.",
      "description_sha256": "dd14e0093474a0f8b33bf80c3d5c82d9353db6f31f7689080b056395ea312ae4",
      "job": "Provision and verify automatic Vercel production deployments from GitHub.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:grok-cli-handoff": {
      "candidate": "pr-12:grok-cli-handoff",
      "description": "Use for Grok Bot or remote assistant delegation to local Codex or Claude Code, cross-host CLI transfers, or delegated STOP.",
      "description_sha256": "51a859aef86fb9894e623565ac8dde7e38f7d064f6c3a19f68e137f920e66f12",
      "job": "Use for Grok Bot or remote assistant delegation to local Codex or Claude Code, cross-host CLI transfers, or delegated STOP.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:hallmark": {
      "candidate": "repo:hallmark",
      "description": "Use only when asked for Hallmark to design new websites/pages or audit/redesign existing designs.",
      "description_sha256": "5a15bb41e21b4964f5698e0f0e65afc167167b49a775e711951f5f310cb34307",
      "job": "Explicit deterministic Hallmark theme/scaffold/lint workflow.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:handoff-sa": {
      "candidate": "existing:handoff-sa",
      "description": "Use for handoff-sa, \"1214 sa\", or after plan approval: hand plan cards to 1214 opencode workers, monitor, verify done-checks, retry once, report.",
      "description_sha256": "58b59f7d9bb6deb40604f8e72c38cabfaeb82f74e61d3d7205d8b5a3235551d4",
      "job": "Run git-tracked plan cards through 1214 subagents with monitored verification.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:img-gen": {
      "candidate": "existing:img-gen",
      "description": "Use for /img-gen or to hand an image generation job to Gemini with a context dir of pics, plans and prompts.",
      "description_sha256": "79b88f4620d82a54eb023fb2dd4c519583bd1b1782dc002ff5b8290848bbbf2d",
      "job": "Package and run a Gemini image job from a context dir.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:impeccable": {
      "candidate": "pr-38:impeccable",
      "description": "Explicit Impeccable design commands: critique, audit, refine, and build frontend interfaces.",
      "description_sha256": "77839f528784bb4f45ab98936eae86ae83463a1a109351000cb6971fe2ef5249",
      "job": "Explicit Impeccable design commands: critique, audit, refine, and build frontend interfaces.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:last30days": {
      "candidate": "existing:last30days",
      "description": "Research what people actually say about any topic in the last 30 days. Pulls posts and engagement from Reddit, X, YouTube, TikTok, Hacker News, Polymarket, GitHub, and the web. Includes a doctor health check to diagnose broken or missing sources.",
      "description_sha256": "1debbdc65d6ac766411250eec739ba7cd3bfaa07b9aafc1f97d08c542dbfc5a3",
      "job": "Research recent public discussion and digest evidence.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:login-rescue": {
      "candidate": "existing:login-rescue",
      "description": "Use when the login screen, GDM, bouncer or the desktop session is broken, frozen or missing, or when asked to revert to the Ubuntu login or start i3 directly: runs login-rescue.",
      "description_sha256": "6fc1fc754dfdc8cdb8ce3edeb40cd387a6590bd82708a77300ee72598b08fa31",
      "job": "Restore Ubuntu login or start i3 while protecting open desktop sessions.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:malicious-skill-check": {
      "candidate": "existing:malicious-skill-check",
      "description": "Use before installing any third-party agent skill, or when asked to vet, audit or rescan installed skills for malicious content; static read-only triage returns PASS, REVIEW or DENY with file and line evidence.",
      "description_sha256": "fb39c272ca954f849b0905b9986e16075f3970aa903a7c7b7c55abc7641f4796",
      "job": "Vet third-party agent skills before install and rescan installed skill trees for malicious content.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:metaprompt": {
      "candidate": "existing:metaprompt",
      "description": "Use for /metaprompt, \"make me a prompt\", or requests to create, sharpen, deepen, audit, or template prompts for models and agents.",
      "description_sha256": "23ab6ee876987228dd851e3fff4f4bdd94e08e5aac0a45a5689294e0569b5ba6",
      "job": "Create and improve prompts for models and agents.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:metaprompt-run": {
      "candidate": "existing:metaprompt-run",
      "description": "Use when the user invokes $metaprompt-run, /metaprompt-run, or Metaprompt & Run, or explicitly requests prompt optimization followed by execution of the resulting task immediately in a new conversation with fresh context.",
      "description_sha256": "8faefb02ea232c78a629dccf8d7838d761ed0e8e2fa738765627efba244381a3",
      "job": "Improve a prompt then execute the resulting task in fresh context.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:morning": {
      "candidate": "existing:morning",
      "description": "Use only when I explicitly invoke `morning` to pick up after a `night` run. Read `NIGHT_NOTE.md` and the night branch's git history, summarize what happened, list up to five numbered A/B/C questions with recommendations, then act only on the answers I give.",
      "description_sha256": "6ff313a4db2612c497d96e1e6c5d1a839693c7971d02e4e98771863a6240d984",
      "job": "Review an overnight handoff and resume on explicit invocation.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:next-tasks": {
      "candidate": "existing:next-tasks",
      "description": "Use only for explicit `next-tasks` or leftover weekly quota: propose evidence-backed tasks, wait for a choice, then execute it.",
      "description_sha256": "78174a5682b63a6e419a92bd11b0af59377c4c9de733865e3c8b6adf93e16105",
      "job": "Propose evidence-backed tasks for remaining quota on explicit invocation.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:night": {
      "candidate": "existing:night",
      "description": "Use only for explicit `night` before stepping away: build one self-verifiable task unattended, commit and push checkpoints, and leave NIGHT_NOTE.md.",
      "description_sha256": "4891392cb2d6a88d868cda4e668e35980a65318b102cbddf21a6d2d474ad54cd",
      "job": "Run a bounded unattended task and leave an overnight handoff.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:orch-eco": {
      "candidate": "repo:orch-eco",
      "description": "Use for `orch-eco N`, \"orch-eco swarm\" (max 3) or \"orch-eco zerg\" (10x): the current session becomes orchestrator of eco subagents, fans out, verifies each report, and never implements a shard itself.",
      "description_sha256": "a783e640e0ccbe03adba58bf17737ee1dca847105c95a0a0d1b74783816ba517",
      "job": "Orchestrate a user-sized fan-out of eco subagents without implementing a shard.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:personal-context": {
      "candidate": "existing:personal-context",
      "description": "Use automatically for personal or cross-project development/design choices: direction, scope, architecture, tooling, milestones or collaboration; explicit $personal-context discussions of motivations, tastes, goals and working experiences. Skip mechanical work.",
      "description_sha256": "94e43f944c2a1acfd277cb792a70217aea88a7f1bd422a4385ac804635466522",
      "job": "Retrieve relevant private context for cross-project decisions.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:plan": {
      "candidate": "existing:plan",
      "description": "Use in plan mode or when writing any implementation plan that cheaper workers (1214) will execute; write a decision-complete plan file in the repo.",
      "description_sha256": "c96b1d7232b00a77cd54951f89a2524bfc9c74089227ab536d78d8015181cd1f",
      "job": "Write decision-complete repo plans with worker cards for cheap 1214 executors.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:plan-metaprompt": {
      "candidate": "existing:plan-metaprompt",
      "description": "Use for /plan-metaprompt, \"plan + metaprompt\", or when a rough idea or pasted AI plan needs both a repo plan and a ready-to-run worker prompt.",
      "description_sha256": "2532124ded8145a616bf22717cac875fd903f5c2e0e543b6178c2bbd6b793e9b",
      "job": "Combine worker-ready repo planning with one compiled worker prompt.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:playwright": {
      "candidate": "existing:playwright",
      "description": "Use when the task requires automating a real browser from the terminal (navigation, form filling, snapshots, screenshots, data extraction, UI-flow debugging) via `playwright-cli` or the bundled wrapper script.",
      "description_sha256": "a81d91c721c00bfe6e5f2a714848dc3436549ab28f34aac5d54886c42e87e4bc",
      "job": "Automate browser navigation, capture, extraction and UI-flow checks.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:postmortem-fix": {
      "candidate": "existing:postmortem-fix",
      "description": "Alias for the postmortem-memory-fix skill; load that skill for incident postmortems, lookup and stored fixes.",
      "description_sha256": "08ec4eb835210feeb59260c5cf5f9b15efe6c66c369913ee7fd0d9f56da1d30f",
      "job": "Alias that resolves the short name to postmortem-memory-fix.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:postmortem-memory": {
      "candidate": "existing:postmortem-memory",
      "description": "Legacy alias for the renamed postmortem-memory-fix skill; load that skill for incident postmortems, lookup and stored fixes.",
      "description_sha256": "792a09e94ecda82bd713301cb56813269cd2717bb62d3c001e32adbf172cb6f1",
      "job": "Legacy alias that resolves the old name to postmortem-memory-fix.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:postmortem-memory-fix": {
      "candidate": "existing:postmortem-memory-fix",
      "description": "Use for reported bugs, unexpected test failures, failed commands or deployments, and postmortem creation/updates.",
      "description_sha256": "41d2f160b39feea455ff0708e1941a9200ba71ec20ad0e3b9a32c9b6e0009190",
      "job": "Retrieve incident evidence, run a registered permanent fix, and keep learning current.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:recap": {
      "candidate": "existing:recap",
      "description": "Use for `recap`, \"status\", \"where are we\" or \"summarize this conversation\": read-only recap of this conversation with open loops and proof commands. Not commit summaries (`work-done`) or resume briefs (`context-handoff`).",
      "description_sha256": "40bb1614d17ac2fd2cd1c7ce2a975ea1db217ac668a16b523db65299f49b21a1",
      "job": "Summarize the running conversation read-only: status now, most recent work, overarching work, open loops and verified proof commands.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:reusable-script": {
      "candidate": "existing:reusable-script",
      "description": "Use when creating, editing or generating any script file (shell, Python, Node/JS/TS, PowerShell), including application script files, and when the user just says `script`. Add usage/help, safe args, defaults, dry-run, exit codes, dependency checks and a smoke run.",
      "description_sha256": "811389539be54b18e5e1a7e153dddca026784ccb34d55875f23684173ae81f48",
      "job": "Create and verify reusable standalone scripts, application script modules, and task-to-script conversions.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:second-brain-session": {
      "candidate": "existing:second-brain-session",
      "description": "Use when starting, continuing, capturing, or closing a example-user work session that needs established project/session context, ExampleProject progress, persistent instructions, or Second Brain retrieval. Personal-context retrieval and learning are a separate private workflow.",
      "description_sha256": "43d76f7cf25b0d1737424a9fe51a38f13944d60f2ca64f195eea1a1ede5d6c6b",
      "job": "Retrieve and capture established project and session context.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:shadcn": {
      "candidate": "pr-46:shadcn",
      "description": "Manage shadcn/ui components, project context, registries, presets and updates with the pinned CLI.",
      "description_sha256": "97e7636e1c1e596678ef4b6eb841cbb04e89e148a2b4c0e75034f440cd7f7fff",
      "job": "Manage shadcn/ui components, project context, registries, presets and updates with the pinned CLI.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:skill-audit": {
      "candidate": "repo:skill-audit",
      "description": "Use to audit, trim or cull all skills, or before adding, editing or removing a skill or AGENTS.md rule.",
      "description_sha256": "d536265bd0463cd0eb04a9b0d2e438fd1effb119382b61240e1c8c569249fee4",
      "job": "Measure, admit, trim and remove instructions and skills.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:skill-eval": {
      "candidate": "pr-33:skill-eval",
      "description": "Evaluate and improve a named skill with real tasks, human-calibrated binary grading, and blind comparisons.",
      "description_sha256": "c6144be44eabc029a12f286e2d8ea4ec1404b0c183cf4dd034457f9b3ebab07d",
      "job": "Evaluate and improve a named skill with real tasks, human-calibrated binary grading, and blind comparisons.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:smoke-test-capture": {
      "candidate": "existing:smoke-test-capture",
      "description": "Use when work in this repo introduces a concrete manual verification step, changes the expected outcome of an existing manual check, or exposes an obvious gap in the shared smoke-test checklist.",
      "description_sha256": "013afacdd9de2634a504e466c4d9d5a8682184ef233ceb4dc585a7a613076cc9",
      "job": "Maintain reusable manual verification actions and expected results.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:systemd-service": {
      "candidate": "existing:systemd-service",
      "description": "Use when creating, installing, hardening, testing or reviving a long-running service or daemon on this machine — bot, API, watcher, tunnel, agent loop — with systemd units that must survive crashes, logout and reboot and keep passing a health probe.",
      "description_sha256": "1c342fc35605413730faf7b03b3077ae8a24a65a490f6fc68ec7e6965c36c34f",
      "job": "Create, install and prove systemd services that survive crashes, logout and reboot and keep passing a health probe.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:tailscale-preview": {
      "candidate": "existing:tailscale-preview",
      "description": "Use whenever a local web app, dev server or static build is ready to preview on a phone, tablet or laptop over Tailscale or mobile data, or to serve a site on the phone. Prints and verifies the tailnet URL.",
      "description_sha256": "d85352bd9f7aa22e4b19f3c1dd7264171aac1ff8865426886999158dac25ae3c",
      "job": "Serve local web apps to phones over Tailscale with a free port, wildcard bind and verified tailnet URL.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:tui": {
      "candidate": "existing:tui",
      "description": "Use whenever asked to make, build, change, review or debug a TUI, terminal UI, interactive terminal app or full-screen dashboard; builds it with OpenTUI from a tested starter.",
      "description_sha256": "427476ab332da86b50d3c5464b83acd8ba709b273f4af0ee5d64acab937e64d0",
      "job": "Build and verify terminal UIs with OpenTUI from a tested starter.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:twitter-docs": {
      "candidate": "existing:twitter-docs",
      "description": "Use for \"capture tweet images\", \"tweet into docs\" or \"unfurl thread images\". Resolve Discord message IDs through Discord unfurls to save X/Twitter originals from pbs.twimg.com with source links when public mirrors return 404 or no body for hidden posts.",
      "description_sha256": "3816544998d7ab6c2f1f8ccfc7eb9f89e691527755897610a603fa176c4fd034",
      "job": "Capture X/Twitter post media into repository docs through Discord unfurls.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:user-doc": {
      "candidate": "existing:user-doc",
      "description": "Use when asked to write a simple feature-specific testing doc: usage close to current flow, smoke check, expected output and Markdown viewer steps.",
      "description_sha256": "6739f519ba5dac17251e402efa8a5eaf6bee693de4f79de5c2dfc8d7f13063fa",
      "job": "Write a short feature-specific testing doc with workflow usage, smoke check, expected output and Markdown viewer steps.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:vercel-react-best-practices": {
      "candidate": "pr-39:vercel-react-best-practices",
      "description": "Review React and Next.js performance using pinned Vercel Engineering guidance.",
      "description_sha256": "a83ac2dbcab5dcb077c1d6e9ac9cc5ad6ef1e2251858774ef6ad8e7b9e5fe986",
      "job": "Review React and Next.js performance using pinned Vercel Engineering guidance.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:vocab-suggestions": {
      "candidate": "existing:vocab-suggestions",
      "description": "Use before a plan, design direction or prompt is confirmed, or when asked for `vocab-suggestions`, lingo, terminology or jargon: name the 3 specialist terms that would sharpen it, with example usage and a rewritten prompt for it.",
      "description_sha256": "705076b94fa447b5c32e0f2c9bdd72a097a932aac1822b6fce89adce9992d8ef",
      "job": "Name the specialist vocabulary that sharpens a plan or prompt before confirmation, with example usage and a rewritten request per term.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:web-fps": {
      "candidate": "existing:web-fps",
      "description": "Use when a web page or game stutters, drops below 60 fps, needs an on-screen FPS meter, or needs Low/Medium/High/Epic graphics presets with auto detection: add a frame meter and hold 60 Hz by scaling resolution and effects from measured frame time.",
      "description_sha256": "7d04eb2a2953b41a570f59affbc6930ee0faea1e4353ec5a03c8e027444e5c8d",
      "job": "Measure web frame delivery, show an FPS meter, and scale graphics levels to hold 60 fps.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:web-handoff": {
      "candidate": "existing:web-handoff",
      "description": "Use when asked \"to web ai\" to hand off context or a diagnostic to a web AI (Gemini, ChatGPT, Claude web) and draft a paste-ready prompt with one decision question.",
      "description_sha256": "7e7b443e5b4568be203eb20fedeb0f0c57bd00ca62b9726ebbc7cabbe0587100",
      "job": "Turn current sanitized context into a paste-ready web-AI diagnostic prompt with one decision question.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:work-done": {
      "candidate": "existing:work-done",
      "description": "Use when asked `work-done` or to summarize commits and work done on GitHub for a day, week, date or date range (\"what did I work on\", \"summarize my commits this week\"); not local uncommitted changes, PR review or planning.",
      "description_sha256": "59640adcc87e62fb21620ebc6566a77418c4bd58501148e5dc31c8dc36f81e27",
      "job": "Summarize GitHub commits and work done over a requested period.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    },
    "repo:xqc-swarm": {
      "candidate": "repo:xqc-swarm",
      "description": "Use for $XQC-SWARM, /swarm, /xqc-swarm, xQc coding slang (bare swarm, swarm it harder, giga cook, Astra'd/Astrid), or before you launch 2+ parallel subagents; resolve the task, coordinate agents, execute code and show proof.",
      "description_sha256": "aee6996a6f506f43061e9806cc00784814b7218b222efb19d918587197f99f26",
      "job": "Fan one named task out to bounded parallel subagents, verify each report, merge as one writer.",
      "scopes": [
        "installer:run_after_install-claude-skills.sh.tmpl",
        "repo-authored"
      ]
    }
  },
  "history": [
    {
      "candidate": "existing:adapt",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 143 description B retired",
      "reason": "Covered by retained frontend-design and external impeccable; approved cull.",
      "scope": "repo source removed",
      "survivor": "existing:impeccable"
    },
    {
      "candidate": "existing:animate",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 134 description B retired",
      "reason": "Covered by retained frontend-design and external impeccable; approved cull.",
      "scope": "repo source removed",
      "survivor": "existing:impeccable"
    },
    {
      "candidate": "existing:arrange",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 151 description B retired",
      "reason": "Covered by retained frontend-design and external impeccable; approved cull.",
      "scope": "repo source removed",
      "survivor": "existing:impeccable"
    },
    {
      "candidate": "existing:audit",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 194 description B retired",
      "reason": "Covered by retained frontend-design and external impeccable; approved cull.",
      "scope": "repo source removed",
      "survivor": "existing:impeccable"
    },
    {
      "candidate": "existing:bolder",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 132 description B retired",
      "reason": "Covered by retained frontend-design and external impeccable; approved cull.",
      "scope": "repo source removed",
      "survivor": "existing:impeccable"
    },
    {
      "candidate": "existing:clarify",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 124 description B retired",
      "reason": "Covered by retained frontend-design and external impeccable; approved cull.",
      "scope": "repo source removed",
      "survivor": "existing:impeccable"
    },
    {
      "candidate": "existing:colorize",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 130 description B retired",
      "reason": "Covered by retained frontend-design and external impeccable; approved cull.",
      "scope": "repo source removed",
      "survivor": "existing:impeccable"
    },
    {
      "candidate": "existing:commit-plan",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 343 description B retired",
      "reason": "Planning-only mode merges into commit-plan-push.",
      "scope": "repo source removed",
      "survivor": "existing:commit-plan-push"
    },
    {
      "candidate": "existing:critique",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 179 description B retired",
      "reason": "Covered by retained frontend-design and external impeccable; approved cull.",
      "scope": "repo source removed",
      "survivor": "existing:impeccable"
    },
    {
      "candidate": "existing:delight",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 143 description B retired",
      "reason": "Covered by retained frontend-design and external impeccable; approved cull.",
      "scope": "repo source removed",
      "survivor": "existing:impeccable"
    },
    {
      "candidate": "existing:design-taste-frontend",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 202 description B retired",
      "reason": "Covered by retained frontend-design and external impeccable; approved cull.",
      "scope": "repo source removed",
      "survivor": "existing:frontend-design"
    },
    {
      "candidate": "existing:distill",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 111 description B retired",
      "reason": "Covered by retained frontend-design and external impeccable; approved cull.",
      "scope": "repo source removed",
      "survivor": "existing:impeccable"
    },
    {
      "candidate": "existing:extract",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 180 description B retired",
      "reason": "Covered by retained frontend-design and external impeccable; approved cull.",
      "scope": "repo source removed",
      "survivor": "existing:impeccable"
    },
    {
      "candidate": "existing:find-skills",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 303 description B retired",
      "reason": "Unused discovery workflow; approved cull.",
      "scope": "repo source removed",
      "survivor": "none"
    },
    {
      "candidate": "existing:full-output-enforcement",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 203 description B retired",
      "reason": "Unused generic output workflow; approved cull.",
      "scope": "repo source removed",
      "survivor": "none"
    },
    {
      "candidate": "existing:gh-fix-ci",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 313 description B retired",
      "reason": "Low-use CI workflow; approved cull.",
      "scope": "repo source removed",
      "survivor": "none"
    },
    {
      "candidate": "existing:harden",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 169 description B retired",
      "reason": "Covered by retained frontend-design and external impeccable; approved cull.",
      "scope": "repo source removed",
      "survivor": "existing:impeccable"
    },
    {
      "candidate": "existing:high-end-visual-design",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 234 description B retired",
      "reason": "Covered by retained frontend-design and external impeccable; approved cull.",
      "scope": "repo source removed",
      "survivor": "existing:frontend-design"
    },
    {
      "candidate": "existing:leetcode-init",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 216 description B retired",
      "reason": "Unused practice scaffolder; approved cull.",
      "scope": "repo source removed",
      "survivor": "none"
    },
    {
      "candidate": "existing:long-task-harness",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 365 description B retired",
      "reason": "Acceptance, evidence review and progress procedure merges into context-handoff.",
      "scope": "repo source removed",
      "survivor": "existing:context-handoff"
    },
    {
      "candidate": "existing:metaprompt-alxve",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 488 description B retired",
      "reason": "Overlaps retained metaprompt and metaprompt-run.",
      "scope": "repo source removed",
      "survivor": "existing:metaprompt"
    },
    {
      "candidate": "existing:minimalist-ui",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 145 description B retired",
      "reason": "Covered by retained frontend-design and external impeccable; approved cull.",
      "scope": "repo source removed",
      "survivor": "existing:frontend-design"
    },
    {
      "candidate": "existing:normalize",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 67 description B retired",
      "reason": "Covered by retained frontend-design and external impeccable; approved cull.",
      "scope": "repo source removed",
      "survivor": "existing:impeccable"
    },
    {
      "candidate": "existing:onboard",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 149 description B retired",
      "reason": "Covered by retained frontend-design and external impeccable; approved cull.",
      "scope": "repo source removed",
      "survivor": "existing:impeccable"
    },
    {
      "candidate": "existing:open-pr",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 286 description B retired",
      "reason": "Low-use PR authoring workflow; approved cull.",
      "scope": "repo source removed",
      "survivor": "none"
    },
    {
      "candidate": "existing:optimize",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 138 description B retired",
      "reason": "Covered by retained frontend-design and external impeccable; approved cull.",
      "scope": "repo source removed",
      "survivor": "existing:impeccable"
    },
    {
      "candidate": "existing:overdrive",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 228 description B retired",
      "reason": "Covered by retained frontend-design and external impeccable; approved cull.",
      "scope": "repo source removed",
      "survivor": "existing:impeccable"
    },
    {
      "candidate": "existing:pdf",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 248 description B retired",
      "reason": "Unused PDF workflow; approved cull.",
      "scope": "repo source removed",
      "survivor": "none"
    },
    {
      "candidate": "existing:playwright-interactive",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 94 description B retired",
      "reason": "Browser coverage retained in playwright.",
      "scope": "repo source removed",
      "survivor": "existing:playwright"
    },
    {
      "candidate": "existing:polish",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 123 description B retired",
      "reason": "Covered by retained frontend-design and external impeccable; approved cull.",
      "scope": "repo source removed",
      "survivor": "existing:impeccable"
    },
    {
      "candidate": "existing:quieter",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 116 description B retired",
      "reason": "Covered by retained frontend-design and external impeccable; approved cull.",
      "scope": "repo source removed",
      "survivor": "existing:impeccable"
    },
    {
      "candidate": "existing:redesign-existing-projects",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 225 description B retired",
      "reason": "Covered by retained frontend-design and external impeccable; approved cull.",
      "scope": "repo source removed",
      "survivor": "existing:frontend-design"
    },
    {
      "candidate": "existing:screenshot",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 220 description B retired",
      "reason": "Browser capture coverage retained in playwright.",
      "scope": "repo source removed",
      "survivor": "existing:playwright"
    },
    {
      "candidate": "existing:teach-impeccable",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 148 description B retired",
      "reason": "Design context preparation merges into frontend-design.",
      "scope": "repo source removed",
      "survivor": "existing:frontend-design"
    },
    {
      "candidate": "existing:transcribe",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 216 description B retired",
      "reason": "Unused transcription workflow; approved cull.",
      "scope": "repo source removed",
      "survivor": "none"
    },
    {
      "candidate": "existing:typeset",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 140 description B retired",
      "reason": "Covered by retained frontend-design and external impeccable; approved cull.",
      "scope": "repo source removed",
      "survivor": "existing:impeccable"
    },
    {
      "candidate": "existing:ui-ux-pro-max",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 147 description B retired",
      "reason": "Unused explicit design search workflow; approved cull.",
      "scope": "repo source removed",
      "survivor": "existing:impeccable, existing:frontend-design"
    },
    {
      "candidate": "existing:imagegen",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 328 description B retired",
      "reason": "Duplicate of retained Codex .system built-in.",
      "scope": "repo source removed",
      "survivor": "system:imagegen"
    },
    {
      "candidate": "existing:openai-docs",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Approved manifest; 372 description B retired",
      "reason": "Duplicate of retained Codex .system built-in.",
      "scope": "repo source removed",
      "survivor": "system:openai-docs"
    },
    {
      "candidate": "existing:21st-ai",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Repo external configuration and exposure templates retired; L0 in supplied audit",
      "reason": "Approved unused external cull; install source/exposure removed.",
      "scope": "config retired; installed copy may remain",
      "survivor": "none"
    },
    {
      "candidate": "existing:21st-cli-use",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Repo external configuration and exposure templates retired; L0 in supplied audit",
      "reason": "Approved unused external cull; install source/exposure removed.",
      "scope": "config retired; installed copy may remain",
      "survivor": "none"
    },
    {
      "candidate": "existing:21st-design-sync",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Repo external configuration and exposure templates retired; L0 in supplied audit",
      "reason": "Approved unused external cull; install source/exposure removed.",
      "scope": "config retired; installed copy may remain",
      "survivor": "none"
    },
    {
      "candidate": "existing:21st-registry",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Repo external configuration and exposure templates retired; L0 in supplied audit",
      "reason": "Approved unused external cull; install source/exposure removed.",
      "scope": "config retired; installed copy may remain",
      "survivor": "none"
    },
    {
      "candidate": "existing:review-animations",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Repo external configuration and exposure templates retired; L0 in supplied audit",
      "reason": "Approved unused external cull; install source/exposure removed.",
      "scope": "config retired; installed copy may remain",
      "survivor": "existing:impeccable"
    },
    {
      "candidate": "existing:scroll-world",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Repo external configuration and exposure templates retired; L0 in supplied audit",
      "reason": "Approved unused external cull; install source/exposure removed.",
      "scope": "config retired; installed copy may remain",
      "survivor": "none"
    },
    {
      "candidate": "external:superpowers:brainstorming",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Disabled release installer/timer; individual effectiveness unscored",
      "reason": "Approved bundle disable; compatibility sync is read-only.",
      "scope": "config retired; installed copy may remain",
      "survivor": "none"
    },
    {
      "candidate": "external:superpowers:diagnosing-superpowers",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Disabled release installer/timer; individual effectiveness unscored",
      "reason": "Approved bundle disable; compatibility sync is read-only.",
      "scope": "config retired; installed copy may remain",
      "survivor": "none"
    },
    {
      "candidate": "external:superpowers:dispatching-parallel-agents",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Disabled release installer/timer; individual effectiveness unscored",
      "reason": "Approved bundle disable; compatibility sync is read-only.",
      "scope": "config retired; installed copy may remain",
      "survivor": "none"
    },
    {
      "candidate": "external:superpowers:executing-plans",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Disabled release installer/timer; individual effectiveness unscored",
      "reason": "Approved bundle disable; compatibility sync is read-only.",
      "scope": "config retired; installed copy may remain",
      "survivor": "none"
    },
    {
      "candidate": "external:superpowers:finishing-a-development-branch",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Disabled release installer/timer; individual effectiveness unscored",
      "reason": "Approved bundle disable; compatibility sync is read-only.",
      "scope": "config retired; installed copy may remain",
      "survivor": "none"
    },
    {
      "candidate": "external:superpowers:receiving-code-review",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Disabled release installer/timer; individual effectiveness unscored",
      "reason": "Approved bundle disable; compatibility sync is read-only.",
      "scope": "config retired; installed copy may remain",
      "survivor": "none"
    },
    {
      "candidate": "external:superpowers:requesting-code-review",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Disabled release installer/timer; individual effectiveness unscored",
      "reason": "Approved bundle disable; compatibility sync is read-only.",
      "scope": "config retired; installed copy may remain",
      "survivor": "none"
    },
    {
      "candidate": "external:superpowers:subagent-driven-development",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Disabled release installer/timer; individual effectiveness unscored",
      "reason": "Approved bundle disable; compatibility sync is read-only.",
      "scope": "config retired; installed copy may remain",
      "survivor": "none"
    },
    {
      "candidate": "external:superpowers:systematic-debugging",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Disabled release installer/timer; individual effectiveness unscored",
      "reason": "Approved bundle disable; compatibility sync is read-only.",
      "scope": "config retired; installed copy may remain",
      "survivor": "none"
    },
    {
      "candidate": "external:superpowers:test-driven-development",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Disabled release installer/timer; individual effectiveness unscored",
      "reason": "Approved bundle disable; compatibility sync is read-only.",
      "scope": "config retired; installed copy may remain",
      "survivor": "none"
    },
    {
      "candidate": "external:superpowers:using-git-worktrees",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Disabled release installer/timer; individual effectiveness unscored",
      "reason": "Approved bundle disable; compatibility sync is read-only.",
      "scope": "config retired; installed copy may remain",
      "survivor": "none"
    },
    {
      "candidate": "external:superpowers:using-superpowers",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Disabled release installer/timer; individual effectiveness unscored",
      "reason": "Approved bundle disable; compatibility sync is read-only.",
      "scope": "config retired; installed copy may remain",
      "survivor": "none"
    },
    {
      "candidate": "external:superpowers:verification-before-completion",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Disabled release installer/timer; individual effectiveness unscored",
      "reason": "Approved bundle disable; compatibility sync is read-only.",
      "scope": "config retired; installed copy may remain",
      "survivor": "none"
    },
    {
      "candidate": "external:superpowers:writing-plans",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Disabled release installer/timer; individual effectiveness unscored",
      "reason": "Approved bundle disable; compatibility sync is read-only.",
      "scope": "config retired; installed copy may remain",
      "survivor": "none"
    },
    {
      "candidate": "external:superpowers:writing-skills",
      "commit": "bc0360c9a59610469526c45d83efefb82f296382",
      "date": "2026-10-22",
      "evidence": "Disabled release installer/timer; individual effectiveness unscored",
      "reason": "Approved bundle disable; compatibility sync is read-only.",
      "scope": "config retired; installed copy may remain",
      "survivor": "none"
    },
    {
      "candidate": "existing:impeccable",
      "commit": "60c6e70f6ba63e6902aa6da76761f0fd550f4e06",
      "date": "2026-10-22",
      "evidence": "Approved same-slot swap; local4.5.2 source and bounded trim reviewed.",
      "reason": "Replace moving external source with approved pinned web skill; preserve upstream installed copies.",
      "scope": "config retired; pinned local replacement",
      "survivor": "pr-38:impeccable"
    },
    {
      "candidate": "repo:ai-ux-deslop",
      "commit": "pending: refactor(skills): consolidate AI UX review checks",
      "date": "2026-11-01",
      "evidence": "plans/consolidate-ai-ux-deslop.md; original source at978696a",
      "installed_cleanup": "Verified unchanged installed copy removed; hash and recovery evidence in plan.",
      "reason": "User approved merging secondary-text and comprehension checks into frontend-design.",
      "scope": "repo source consolidated",
      "survivor": "frontend-design"
    },
    {
      "candidate": "repo:postmortem-memory-fix",
      "commit": "pending: refactor(skills): rename postmortem memory and add permanent fixes",
      "date": "2026-12-21",
      "evidence": "plans/postmortem-memory-fix.md; trigger baseline swarm-baseline-pre-rename.json",
      "reason": "User approved rename with a thin alias plus a permanent-fix registry.",
      "scope": "repo source renamed; alias kept",
      "survivor": "postmortem-memory-fix"
    },
    {
      "candidate": "repo:postmortem-fix",
      "commit": "pending: feat(skills): alias postmortem-fix to postmortem-memory-fix",
      "date": "2026-12-22",
      "evidence": "dot_agents/skills/postmortem-fix/SKILL.md; admission gate alias exception",
      "reason": "User requested the short postmortem-fix name as an alias of postmortem-memory-fix.",
      "scope": "repo alias added",
      "survivor": "postmortem-memory-fix"
    }
  ],
  "schema_version": 1,
  "unranked": {
    "builtin:imagegen": {
      "description": "Generate or edit raster images when the task benefits from AI-created bitmap visuals such as photos, illustrations, textures, sprites, mockups, or transparent-background cutouts. Use when Codex should create a brand-new image, transform an existing image, or derive visual variants from references, and the output should be a bitmap asset rather than repo-native code or vector. Do not use when the task is better handled by editing existing SVG/vector/code-native assets, extending an established icon or logo system, or building the visual directly in HTML/CSS/canvas.",
      "description_basis": "detected public skill frontmatter",
      "job": "Generate or edit raster images when the task benefits from AI-created bitmap visuals such as photos, illustrations, textures, sprites, mockups, or transparent-background cutouts.",
      "verdict": "UNSCORED"
    },
    "builtin:openai-docs": {
      "description": "Use for Codex models/pricing, scheduled tasks, skills, settings, setup, troubleshooting, customization, automations, and self-knowledge—including 'you,' 'your,' 'this app,' or 'this coding agent' when they refer to Codex—and for OpenAI APIs/products and ChatGPT Work. Also use for model choice/migration, prompting, SDKs, Responses, Realtime, agents, evals, and Chat/Work/Codex comparisons. Do not use for generic app/software tasks that merely mention Codex.",
      "description_basis": "detected public skill frontmatter",
      "job": "Use for Codex models/pricing, scheduled tasks, skills, settings, setup, troubleshooting, customization, automations, and self-knowledge—including 'you,' 'your,' 'this app,' or 'this coding agent' when they refer to Codex—and for OpenAI APIs/products and ChatGPT Work.",
      "verdict": "UNSCORED"
    },
    "builtin:review-agent": {
      "description": "Perform a read-only, defect-first review of a specified code change and return every actionable finding. Use when another agent delegates review of uncommitted changes, a base-branch diff, a commit, or custom review instructions.",
      "description_basis": "detected public skill frontmatter",
      "job": "Perform a read-only, defect-first review of a specified code change and return every actionable finding.",
      "verdict": "UNSCORED"
    },
    "builtin:skill-creator": {
      "description": "Create or update a Codex skill with appropriately scoped instructions and any needed supporting resources.",
      "description_basis": "detected public skill frontmatter",
      "job": "Create or update a Codex skill with appropriately scoped instructions and any needed supporting resources.",
      "verdict": "UNSCORED"
    },
    "builtin:skill-installer": {
      "description": "Install Codex skills into $CODEX_HOME/skills from a curated list or a GitHub repo path. Use when a user asks to list installable skills, install a curated skill, or install a skill from another repo (including private repos).",
      "description_basis": "detected public skill frontmatter",
      "job": "Install Codex skills into $CODEX_HOME/skills from a curated list or a GitHub repo path.",
      "verdict": "UNSCORED"
    },
    "external:21st:21st-ui-build": {
      "description": "Build or substantially change production UI using the current project's design context, existing components, and grounded 21st inspiration. Use when implementing a page, section, component, responsive redesign, or visual polish in an existing web project. Trigger for requests such as \"build this UI\", \"implement this screen\", \"make this page production-ready\", or \"use 21st to create the interface\". Use 21st-ui-explore first when the visual direction is intentionally undecided, and 21st-ui-review for critique-only work.",
      "description_basis": "detected public skill frontmatter",
      "job": "Build or substantially change production UI using the current project's design context, existing components, and grounded 21st inspiration.",
      "verdict": "UNSCORED"
    },
    "external:21st:21st-ui-explore": {
      "description": "Explore and compare multiple meaningfully different UI directions grounded in the current project's design system and 21st inspiration. Use when the user wants options, variants, concepts, a redesign direction, visual experimentation, or is unsure how a new interface should look. Trigger for requests such as \"show me three directions\", \"explore alternatives\", \"what could this page look like\", or \"generate variants\". Do not use for a straightforward implementation with an already-selected direction.",
      "description_basis": "detected public skill frontmatter",
      "job": "Explore and compare multiple meaningfully different UI directions grounded in the current project's design system and 21st inspiration.",
      "verdict": "UNSCORED"
    },
    "external:21st:21st-ui-review": {
      "description": "Review existing UI against the project's design context, accessibility expectations, responsive behavior, interaction quality, and high-confidence production rules. Use for UI audits, design QA, frontend review, accessibility review, consistency checks, or requests to find and safely fix visual defects. Trigger for requests such as \"review this UI\", \"audit this page\", \"find design issues\", \"check responsiveness\", or \"fix obvious UX problems\". Use 21st-ui-build when the request is primarily to create new UI.",
      "description_basis": "detected public skill frontmatter",
      "job": "Review existing UI against the project's design context, accessibility expectations, responsive behavior, interaction quality, and high-confidence production rules.",
      "verdict": "UNSCORED"
    },
    "external:higgsfield:higgsfield-brandkit": {
      "description": "Create and extend complete visual brand systems through the Higgsfield CLI and bundled deterministic local tooling: palettes, SVG logo marks, typography, mockups, social graphics, packaging, signage, merchandise, posters, presentation decks, and editable PPTX/PDF brandbooks. Preserves official supplied assets, persists approvals locally, and regenerates only dependent outputs. Use when: \"create a brand kit\", \"make a visual identity\", \"design a logo and brandbook\", \"apply this logo to branded assets\", \"make packaging or signage\", or \"extend our existing branding\". Chain with higgsfield-generate for general image production and Marketing Studio brand-kits when importing website metadata for ads. NOT for unbranded image generation (use higgsfield-generate), product catalog photography (use higgsfield-product-photoshoot), website implementation (use higgsfield-websites), or native Figma/Canva/PSD/AI delivery.",
      "description_basis": "detected public skill frontmatter",
      "job": "Create visual brand systems, brandbooks and branded assets.",
      "verdict": "UNSCORED"
    },
    "external:higgsfield:higgsfield-generate": {
      "description": "Generate images/videos/3D assets/audio via Higgsfield AI. Defaults: GPT Image 2.5 for image/design/text, Seedance 2.5 for video, Nano Banana 2 for cartoon characters, Marketing Studio for ads, Seed Audio 1.0 for audio. Use when: \"generate an image\", \"make a video\", \"animate this photo\", \"image-to-video\", \"edit/stylize/remix this image\", \"reframe this video\", \"edit this video from a sketch\", \"create a 3D model/GLB\", \"create a sound effect\", \"make music\", \"text-to-audio\", \"create an ad\", \"make a UGC video\", \"unboxing\", \"presenter video\", \"import product from URL\", or \"analyze video virality\". Supports generic generation, workflows, Marketing Studio, and Virality Predictor. Chain with higgsfield-soul-id for face/identity consistency. NOT for: Soul training, brand systems/brandbooks (use higgsfield-brandkit), photoshoots, cards, YouTube thumbnails (use higgsfield-youtube-thumbnail), explainers (use higgsfield-video-explainer), playable games/assets (use higgsfield-websites), or TTS.",
      "description_basis": "detected public skill frontmatter",
      "job": "Generate images, videos, 3D assets and audio through hosted media workflows.",
      "verdict": "UNSCORED"
    },
    "external:higgsfield:higgsfield-marketplace-cards": {
      "description": "Generate marketplace product image cards through Higgsfield: compliant main image, secondary product images, and A+ style content modules. Use when the user asks for marketplace listing images, product detail cards, secondary product images, product infographics, lifestyle listing shots, A+ style content, marketplace image sets, or sales-ready product visuals. Backend owns marketplace compliance references and prompt templates; this skill only routes user intent to the CLI. NOT for generic brand product photography without marketplace/listing context (use higgsfield-product-photoshoot), video generation or UGC ads (use higgsfield-generate), or Soul Character training (use higgsfield-soul-id).",
      "description_basis": "detected public skill frontmatter",
      "job": "Produce compliant product-listing image sets and marketplace cards.",
      "verdict": "UNSCORED"
    },
    "external:higgsfield:higgsfield-product-photoshoot": {
      "description": "Generate brand-quality product images through Higgsfield product-photoshoot prompt enhancement on GPT Image 2 / gpt_image_2. Entry point for professional brand/product visuals. Use when: \"product photo\", \"studio shot\", \"lifestyle image\", \"Pinterest pin\", \"hero/banner\", \"carousel\", \"ad creative\", \"Meta ads\", \"virtual try-on\", \"model wearing\", \"person holding product\", \"closeup with hands\", \"levitating/floating/splash product\", \"CGI/surreal product\", \"restyle\", \"seasonal/aesthetic variation\", or any product, brand, or paid-social creative. Modes: product_shot, lifestyle_scene, closeup_product_with_person, moodboard_pin, hero_banner, social_carousel, ad_creative_pack, virtual_model_tryout, conceptual_product, restyle. Backend assembles the final prompt; never freehand it. NOT for: no-product text-to-image (use higgsfield-generate), branded avatar video (use higgsfield-generate Marketing Studio), marketplace listing cards (use higgsfield-marketplace-cards), Soul Character training (use higgsfield-soul-id).",
      "description_basis": "detected public skill frontmatter",
      "job": "Generate studio and lifestyle product photography and advertising creative.",
      "verdict": "UNSCORED"
    },
    "external:higgsfield:higgsfield-soul-id": {
      "description": "Train a Soul Character — a personalized model on a person's face that Higgsfield uses for identity-faithful image and video generation. Use when: \"create my Soul\", \"train my face\", \"make my digital twin\", \"build me an avatar\", \"learn my appearance\", \"create a character of me\", \"set up identity for video\", \"I want my face in generated images\". Chain: train Soul (one-time, returns reference_id) → use in higgsfield-generate via `--soul-id <id>` with models like `text2image_soul_v2` or `soul_cinematic`. NOT for: one-shot face swaps (use higgsfield-generate with --image), named-character / non-photo avatars (use higgsfield-generate with prompt).",
      "description_basis": "detected public skill frontmatter",
      "job": "Train a personalized face model for consistent identity in generated media.",
      "verdict": "UNSCORED"
    },
    "external:higgsfield:higgsfield-video-explainer": {
      "description": "Build a complete non-photoreal narrated explainer or story video from ordered 10-second blocks: one narrator, one universal style key, one Seed Audio take and one Gemini Omni clip per block, then server-side assembly with explainer_video. Use when: \"make an explainer video\", \"explain this in a video\", \"turn this topic or document into a narrated video\", \"tell this story as an animated video\", \"make a faceless narrated video\", or \"show me explainer styles\". Supports live CMS presets, custom style references, mascot/faceless modes, two aspects, and optional burned subtitles. NOT for: photoreal films, ads/UGC, talking heads, podcasts, motion typography reels, one-off clips without narration, or editing a finished video.",
      "description_basis": "detected public skill frontmatter",
      "job": "Assemble narrated non-photoreal explainer videos from ordered blocks.",
      "verdict": "UNSCORED"
    },
    "external:higgsfield:higgsfield-websites": {
      "description": "Build, edit, and deploy full-stack websites, apps and games via the Higgsfield CLI (`higgsfield website …`). Each is a React 19 + TanStack Start SSR app in one Cloudflare Worker (D1/R2/KV/DO/Containers). THREE product types, picked via `--type` on create: `website` (standalone, no Higgsfield integration — references/website-flow.md), `app` (Sign in with Higgsfield + fnf SDK, Quanta — references/app-flow.md), `game` (realtime multiplayer rooms — references/game-flow.md). Routes to the right flow; each carries its own rules and deploy/publish gates. Use when: \"build me a website\", \"make a landing page\", \"create a web app\", \"build a SaaS dashboard / portfolio\", \"make me a game\", \"deploy this site\", \"publish\". Also owns GAME ART: \"make a spritesheet\", \"tileable texture\", \"animate a 3D character\", game music/SFX — see the game-* references. NOT for: single image/video/audio generation (higgsfield-generate), product photos (higgsfield-product-photoshoot), marketplace cards (higgsfield-marketplace-cards).",
      "description_basis": "detected public skill frontmatter",
      "job": "Build and deploy websites, web apps and games through a hosted CLI.",
      "verdict": "UNSCORED"
    },
    "external:higgsfield:higgsfield-youtube-thumbnail": {
      "description": "Create high-click-through YouTube thumbnails and vertical video covers through the Higgsfield CLI. Builds a truthful information-gap concept, preserves up to three referenced identities, supports logos and controlled variants, renders the main image with Nano Banana Pro, and applies focused Seedream edits. Use when: \"make a YouTube thumbnail\", \"thumbnail for this video\", \"MrBeast-style cover\", \"Shorts cover\", or \"Instagram video cover\". Chain after any video workflow once its truthful topic and visual direction are known. NOT for producing the video itself (use higgsfield-generate), product catalog photos (use higgsfield-product-photoshoot), or marketplace cards (use higgsfield-marketplace-cards).",
      "description_basis": "detected public skill frontmatter",
      "job": "Design and render YouTube thumbnails and vertical video covers.",
      "verdict": "UNSCORED"
    },
    "external:review-animations:animate": {
      "description": "Build an animation from scratch, making the decisions in the order that determines whether it feels right — should it animate at all, what purpose, which tool, which properties, which curve and duration, how it interrupts, how it exits. Writes the implementation. Use when asked to animate something, add motion, make a component feel alive, or build a transition. For critiquing existing motion use review-animations; for auditing a whole codebase use improve-animations.",
      "description_basis": "detected public skill frontmatter",
      "job": "Build an animation from scratch, making the decisions in the order that determines whether it feels right — should it animate at all, what purpose, which tool, which properties, which curve and duration, how it interrupts, how it exits.",
      "verdict": "UNSCORED"
    },
    "external:review-animations:animate-expo": {
      "description": "Build animations in React Native and Expo, making the decisions in the order that determines whether they feel right — should it animate, which thread it runs on, which properties, spring or timing, how the gesture hands off, how it degrades. Writes the implementation with Reanimated, Gesture Handler, Expo Router and expo-haptics. Use when animating anything in an Expo app, adding gestures, sheets, screen transitions, press feedback or haptics, or fixing motion that stutters on device. For web animation use `animate`.",
      "description_basis": "detected public skill frontmatter",
      "job": "Build animations in React Native and Expo, making the decisions in the order that determines whether they feel right — should it animate, which thread it runs on, which properties, spring or timing, how the gesture hands off, how it degrades.",
      "verdict": "UNSCORED"
    },
    "external:review-animations:animation-performance": {
      "description": "Keep web animations inside the frame budget — animate composite-only properties, keep motion off the main thread when the page is busy, and find the cause when an animation drops frames. Covers the layout/paint/composite pipeline, cheaper property swaps, CSS vs WAAPI vs requestAnimationFrame, Framer Motion's hardware-accelerated path, React re-rendering per frame, inherited CSS variable recalculation, blur cost, and when `will-change` actually helps. Use when an animation is janky, choppy, stutters, or drops frames; when choosing which property to animate; when deciding between CSS and JS animation on performance grounds; or when reaching for `will-change` or GPU layers. For choosing easing, duration, or whether to animate at all use animate; for reviewing motion as a whole use review-animations.",
      "description_basis": "detected public skill frontmatter",
      "job": "Keep web animations inside the frame budget — animate composite-only properties, keep motion off the main thread when the page is busy, and find the cause when an animation drops frames.",
      "verdict": "UNSCORED"
    },
    "external:review-animations:animation-vocabulary": {
      "description": "Reverse-lookup glossary that turns a vague description of a web animation or motion effect into its exact term (\"the bouncy thing when a popover opens\" → Pop in; \"the iOS rubber-band scroll\" → Rubber-banding). Use when the user asks \"what's it called when…\", or describes a motion effect without knowing its name and wants the right word to prompt an AI or designer with. For naming an effect, not designing or building one.",
      "description_basis": "detected public skill frontmatter",
      "job": "Reverse-lookup glossary that turns a vague description of a web animation or motion effect into its exact term (\"the bouncy thing when a popover opens\" → Pop in; \"the iOS rubber-band scroll\" → Rubber-banding).",
      "verdict": "UNSCORED"
    },
    "external:review-animations:apple-design": {
      "description": "Apple's approach to interface design and fluid, physical motion, translated for the web. Use when building or reviewing gesture-driven UI, spring animations, drag/swipe/sheet interactions, momentum and interruptible transitions, translucent materials and depth, typography (optical sizing, tracking, leading), reduced-motion, or the design foundations (feedback, spatial consistency, restraint) behind Apple-style interfaces.",
      "description_basis": "detected public skill frontmatter",
      "job": "Apple's approach to interface design and fluid, physical motion, translated for the web.",
      "verdict": "UNSCORED"
    },
    "external:review-animations:ask-sonner": {
      "description": "Guide to Sonner, the React toast library — install and wire up the Toaster, pick the right toast() call, promise and loading toasts, updating, dismissing and persisting toasts, styling, theming and icons, positioning and multiple toasters. Use when working with Sonner or troubleshooting it — toasts that don't appear, appear twice, lose their styles, ignore Tailwind classes, sit behind a modal, or don't follow dark mode.",
      "description_basis": "detected public skill frontmatter",
      "job": "Guide to Sonner, the React toast library — install and wire up the Toaster, pick the right toast() call, promise and loading toasts, updating, dismissing and persisting toasts, styling, theming and icons, positioning and multiple toasters.",
      "verdict": "UNSCORED"
    },
    "external:review-animations:break-ui": {
      "description": "Try to break a piece of UI by feeding it worst-case data — long names, unbreakable emails, one-letter names, missing fields, huge counts, zero items, long labels, non-Latin text, emoji, extreme numbers — then render it behind a \"Demo data / Worst case\" toggle and report everything that broke, with the fix for each. Use when the user asks to stress-test, break, or find edge cases in a component or screen, or to \"try the worst case\". For visual design critique use emil-design-eng; for motion use review-animations.",
      "description_basis": "detected public skill frontmatter",
      "job": "Try to break a piece of UI by feeding it worst-case data — long names, unbreakable emails, one-letter names, missing fields, huge counts, zero items, long labels, non-Latin text, emoji, extreme numbers — then render it behind a \"Demo data / Worst case\" toggle and report everything that broke, with the fix for each.",
      "verdict": "UNSCORED"
    },
    "external:review-animations:emil-design-eng": {
      "description": "This skill encodes Emil Kowalski's philosophy on UI polish, component design, animation decisions, and the invisible details that make software feel great.",
      "description_basis": "detected public skill frontmatter",
      "job": "This skill encodes Emil Kowalski's philosophy on UI polish, component design, animation decisions, and the invisible details that make software feel great.",
      "verdict": "UNSCORED"
    },
    "external:review-animations:find-animation-opportunities": {
      "description": "Search a codebase or UI for places that don't animate but should, and reject everything that shouldn't. Read-only; it proposes motion with exact values, it does not implement it. Use when the user asks \"what could be animated here?\" or wants to \"make this feel more alive\". For fixing existing animations, use improve-animations or review-animations instead.",
      "description_basis": "detected public skill frontmatter",
      "job": "Search a codebase or UI for places that don't animate but should, and reject everything that shouldn't.",
      "verdict": "UNSCORED"
    },
    "external:review-animations:improve-animations": {
      "description": "Survey a codebase's animation and motion code as a senior motion advisor, then produce a prioritized audit and self-contained implementation plans for other agents (or cheaper models) to execute. Read-only on source code — it plans improvements, it does not apply them. Use when the user asks to \"improve the animations\", \"audit the motion\", \"make this app feel better\", or wants a roadmap of animation fixes rather than a review of a single diff.",
      "description_basis": "detected public skill frontmatter",
      "job": "Survey a codebase's animation and motion code as a senior motion advisor, then produce a prioritized audit and self-contained implementation plans for other agents (or cheaper models) to execute.",
      "verdict": "UNSCORED"
    },
    "external:review-animations:mobile-native": {
      "description": "Make a web app feel native on a phone — the small CSS and meta-tag fixes that separate \"a website in a browser\" from something that feels installed. Covers sticky hover states, tap highlight flashes, the 100vh bug, inputs that zoom the page, laggy taps, pull-to-refresh hijacking scroll, content under the notch, long-press selecting button text, carousels that scroll the wrong way, mismatched status bars, and the rule that you test on real hardware. Use when a web app is being built for or reviewed on mobile, when something \"works in Chrome but feels wrong on my phone\", when building a PWA, a bottom sheet, a carousel, a full-screen layout, or any touch interaction. For motion itself use animate; for React Native use animate-expo.",
      "description_basis": "detected public skill frontmatter",
      "job": "Make a web app feel native on a phone — the small CSS and meta-tag fixes that separate \"a website in a browser\" from something that feels installed.",
      "verdict": "UNSCORED"
    },
    "external:review-animations:pick-ui-library": {
      "description": "Pick the right library for a given frontend task from a curated, opinionated list — numbers, OTP inputs, charts, command menus, virtualization, drag and drop, toasts, state, styling, and more. Only runs when explicitly invoked; it does not trigger on its own.",
      "description_basis": "detected public skill frontmatter",
      "job": "Pick the right library for a given frontend task from a curated, opinionated list — numbers, OTP inputs, charts, command menus, virtualization, drag and drop, toasts, state, styling, and more.",
      "verdict": "UNSCORED"
    },
    "external:review-animations:prototype": {
      "description": "Build multiple genuinely different versions of a UI piece you describe, rendered behind a visual picker so you can flip through them live and promote the one that feels right. Only runs when explicitly invoked; it does not trigger on its own.",
      "description_basis": "detected public skill frontmatter",
      "job": "Build multiple genuinely different versions of a UI piece you describe, rendered behind a visual picker so you can flip through them live and promote the one that feels right.",
      "verdict": "UNSCORED"
    },
    "external:review-animations:write-swift": {
      "description": "How to write modern Swift well — modeling with value types, Swift 6 data-race safety and approachable concurrency (@concurrent, main-actor-by-default, actors, task groups), protocols and generics (some vs any), API design, performance and ARC, Swift Testing, macros, and the modern language features agents don't know about yet. Use when writing, reviewing, or migrating Swift, or when a concurrency error, a hang, a data race, a retain cycle, or a performance problem needs fixing.",
      "description_basis": "detected public skill frontmatter",
      "job": "How to write modern Swift well — modeling with value types, Swift 6 data-race safety and approachable concurrency (@concurrent, main-actor-by-default, actors, task groups), protocols and generics (some vs any), API design, performance and ARC, Swift Testing, macros, and the modern language features agents don't know about yet.",
      "verdict": "UNSCORED"
    },
    "external:superpowers:brainstorming": {
      "description": "You MUST use this before any creative work - creating features, building components, adding functionality, modifying behavior, or planning anything new, in software or out of it (a talk, a business, a renovation).",
      "description_basis": "detected public skill frontmatter",
      "job": "You MUST use this before any creative work - creating features, building components, adding functionality, modifying behavior, or planning anything new, in software or out of it (a talk, a business, a renovation).",
      "verdict": "CULL"
    },
    "external:superpowers:diagnosing-superpowers": {
      "description": "Use when a superpowers session went wrong and your human partner wants to know why — repeated work, ignored plans, stumbles, poor results, a skill that didn't fire, \"it took too long\", \"why is it so expensive\", \"what is it doing\" — or wants to build a bug report for the superpowers maintainers, for the current session or a past one identified by id or path, on any harness.",
      "description_basis": "detected public skill frontmatter",
      "job": "Use when a superpowers session went wrong and your human partner wants to know why — repeated work, ignored plans, stumbles, poor results, a skill that didn't fire, \"it took too long\", \"why is it so expensive\", \"what is it doing\" — or wants to build a bug report for the superpowers maintainers, for the current session or a past one identified by id or path, on any harness.",
      "verdict": "CULL"
    },
    "external:superpowers:dispatching-parallel-agents": {
      "description": "Use when facing 2+ independent tasks that can be worked on without shared state or sequential dependencies",
      "description_basis": "detected public skill frontmatter",
      "job": "Use when facing 2+ independent tasks that can be worked on without shared state or sequential dependencies.",
      "verdict": "CULL"
    },
    "external:superpowers:executing-plans": {
      "description": "Use when executing an implementation plan in the current session as the implementer yourself — your human partner chose inline execution, or no subagent tool is available",
      "description_basis": "detected public skill frontmatter",
      "job": "Use when executing an implementation plan in the current session as the implementer yourself — your human partner chose inline execution, or no subagent tool is available.",
      "verdict": "CULL"
    },
    "external:superpowers:finishing-a-development-branch": {
      "description": "Use when implementation is complete, all tests pass, and you need to decide how to integrate the work",
      "description_basis": "detected public skill frontmatter",
      "job": "Use when implementation is complete, all tests pass, and you need to decide how to integrate the work.",
      "verdict": "CULL"
    },
    "external:superpowers:receiving-code-review": {
      "description": "Use when receiving code review feedback, before implementing suggestions, especially if feedback seems unclear or technically questionable - requires technical rigor and verification, not performative agreement or blind implementation",
      "description_basis": "detected public skill frontmatter",
      "job": "Use when receiving code review feedback, before implementing suggestions, especially if feedback seems unclear or technically questionable - requires technical rigor and verification, not performative agreement or blind implementation.",
      "verdict": "CULL"
    },
    "external:superpowers:requesting-code-review": {
      "description": "Use when completing tasks, implementing major features, or before merging to verify work meets requirements",
      "description_basis": "detected public skill frontmatter",
      "job": "Use when completing tasks, implementing major features, or before merging to verify work meets requirements.",
      "verdict": "CULL"
    },
    "external:superpowers:subagent-driven-development": {
      "description": "Use when executing implementation plans with independent tasks in the current session",
      "description_basis": "detected public skill frontmatter",
      "job": "Use when executing implementation plans with independent tasks in the current session.",
      "verdict": "CULL"
    },
    "external:superpowers:systematic-debugging": {
      "description": "Use when encountering any bug, test failure, or unexpected behavior, before proposing fixes",
      "description_basis": "detected public skill frontmatter",
      "job": "Use when encountering any bug, test failure, or unexpected behavior, before proposing fixes.",
      "verdict": "CULL"
    },
    "external:superpowers:test-driven-development": {
      "description": "Use when implementing any feature or bugfix, before writing implementation code",
      "description_basis": "detected public skill frontmatter",
      "job": "Use when implementing any feature or bugfix, before writing implementation code.",
      "verdict": "CULL"
    },
    "external:superpowers:using-git-worktrees": {
      "description": "Use when starting feature work that needs isolation from current workspace or before executing implementation plans - ensures an isolated workspace exists via native tools or git worktree fallback",
      "description_basis": "detected public skill frontmatter",
      "job": "Use when starting feature work that needs isolation from current workspace or before executing implementation plans - ensures an isolated workspace exists via native tools or git worktree fallback.",
      "verdict": "CULL"
    },
    "external:superpowers:using-superpowers": {
      "description": "Use when starting any conversation - establishes how to find and use skills, requiring skill invocation before ANY response including clarifying questions",
      "description_basis": "detected public skill frontmatter",
      "job": "Use when starting any conversation - establishes how to find and use skills, requiring skill invocation before ANY response including clarifying questions.",
      "verdict": "CULL"
    },
    "external:superpowers:verification-before-completion": {
      "description": "Use when about to claim work is complete, fixed, or passing, before committing or creating PRs - requires running verification commands and confirming output before making any success claims; evidence before assertions always",
      "description_basis": "detected public skill frontmatter",
      "job": "Use when about to claim work is complete, fixed, or passing, before committing or creating PRs - requires running verification commands and confirming output before making any success claims; evidence before assertions always.",
      "verdict": "CULL"
    },
    "external:superpowers:writing-plans": {
      "description": "Use when you have a spec or requirements for a multi-step task, before touching code",
      "description_basis": "detected public skill frontmatter",
      "job": "Use when you have a spec or requirements for a multi-step task, before touching code.",
      "verdict": "CULL"
    },
    "external:superpowers:writing-skills": {
      "description": "Use when creating new skills, editing existing skills, or verifying skills work before deployment",
      "description_basis": "detected public skill frontmatter",
      "job": "Use when creating new skills, editing existing skills, or verifying skills work before deployment.",
      "verdict": "CULL"
    },
    "installed:agents:blood-cli": {
      "job": "Source mirror.",
      "verdict": "UNSCORED"
    },
    "installed:agents:blood-gui": {
      "job": "Source mirror.",
      "verdict": "UNSCORED"
    },
    "installed:agents:blood-heroui": {
      "job": "Source mirror.",
      "verdict": "UNSCORED"
    },
    "installed:agents:blood-publish": {
      "job": "Source mirror.",
      "verdict": "UNSCORED"
    },
    "installed:agents:blood-shot": {
      "job": "Source mirror.",
      "verdict": "UNSCORED"
    },
    "installed:agents:blood-taste": {
      "job": "Source mirror.",
      "verdict": "UNSCORED"
    },
    "installed:agents:blood-tui": {
      "job": "Source mirror.",
      "verdict": "UNSCORED"
    },
    "installed:agents:blood-ux": {
      "job": "Source mirror.",
      "verdict": "UNSCORED"
    },
    "installed:agents:blood-web": {
      "job": "Source mirror.",
      "verdict": "UNSCORED"
    },
    "installed:agents:coordinated-plan": {
      "job": "Source mirror.",
      "verdict": "UNSCORED"
    },
    "installed:agents:github-vercel": {
      "description": "Use when publishing a local web app to GitHub and linking it to a Vercel project for automatic production deployments.",
      "description_basis": "detected public skill frontmatter",
      "job": "Source mirror.",
      "verdict": "UNSCORED"
    },
    "installed:agents:grok-cli-handoff": {
      "description": "Use for Grok Bot or remote assistant delegation to local Codex or Claude Code, cross-host CLI transfers, or delegated STOP.",
      "description_basis": "detected public skill frontmatter",
      "job": "Source mirror.",
      "verdict": "UNSCORED"
    },
    "installed:agents:hallmark": {
      "description": "Use only when asked for Hallmark to design new websites/pages or audit/redesign existing designs.",
      "description_basis": "detected public skill frontmatter",
      "job": "Design skill for websites and new pages that look designed, not generated. Use when the user asks to build or design something new, or names Hallmark. Never use it on an existing design unless the user names Hallmark, as in `/hallmark redesign <path>`.",
      "verdict": "UNSCORED"
    },
    "installed:agents:shadcn": {
      "description": "Manage shadcn/ui components, project context, registries, presets and updates with the pinned CLI.",
      "description_basis": "detected public skill frontmatter",
      "job": "Source mirror.",
      "verdict": "UNSCORED"
    },
    "installed:agents:skill-audit": {
      "description": "Use to audit, trim or cull all skills, or before adding, editing or removing a skill or AGENTS.md rule.",
      "description_basis": "detected public skill frontmatter",
      "job": "Source mirror.",
      "verdict": "UNSCORED"
    },
    "installed:agents:skill-eval": {
      "description": "Evaluate and improve a named skill with real tasks, human-calibrated binary grading, and blind comparisons.",
      "description_basis": "detected public skill frontmatter",
      "job": "Source mirror.",
      "verdict": "UNSCORED"
    },
    "installed:agents:twitter-docs": {
      "job": "Source mirror.",
      "verdict": "UNSCORED"
    },
    "installed:agents:vercel-react-best-practices": {
      "description": "Review React and Next.js performance using pinned Vercel Engineering guidance.",
      "description_basis": "detected public skill frontmatter",
      "job": "Source mirror.",
      "verdict": "UNSCORED"
    },
    "installed:agents:xqc-swarm": {
      "description": "Use for $XQC-SWARM, /swarm, /xqc-swarm, xQc coding slang (bare swarm, swarm it harder, giga cook, Astra'd/Astrid), or before you launch 2+ parallel subagents; resolve the task, coordinate agents, execute code and show proof.",
      "description_basis": "detected public skill frontmatter",
      "job": "Source mirror.",
      "verdict": "UNSCORED"
    },
    "installed:claude:blood-cli": {
      "job": "Source mirror.",
      "verdict": "UNSCORED"
    },
    "installed:claude:blood-gui": {
      "job": "Source mirror.",
      "verdict": "UNSCORED"
    },
    "installed:claude:blood-heroui": {
      "job": "Source mirror.",
      "verdict": "UNSCORED"
    },
    "installed:claude:blood-publish": {
      "job": "Source mirror.",
      "verdict": "UNSCORED"
    },
    "installed:claude:blood-shot": {
      "job": "Source mirror.",
      "verdict": "UNSCORED"
    },
    "installed:claude:blood-taste": {
      "job": "Source mirror.",
      "verdict": "UNSCORED"
    },
    "installed:claude:blood-tui": {
      "job": "Source mirror.",
      "verdict": "UNSCORED"
    },
    "installed:claude:blood-ux": {
      "job": "Source mirror.",
      "verdict": "UNSCORED"
    },
    "installed:claude:blood-web": {
      "job": "Source mirror.",
      "verdict": "UNSCORED"
    },
    "installed:claude:github-vercel": {
      "description": "Use when publishing a local web app to GitHub and linking it to a Vercel project for automatic production deployments.",
      "description_basis": "detected public skill frontmatter",
      "job": "Source mirror.",
      "verdict": "UNSCORED"
    },
    "installed:claude:twitter-docs": {
      "job": "Source mirror.",
      "verdict": "UNSCORED"
    },
    "installed:claude:xqc-swarm": {
      "description": "Use for $XQC-SWARM, /swarm, /xqc-swarm, xQc coding slang (bare swarm, swarm it harder, giga cook, Astra'd/Astrid), or before you launch 2+ parallel subagents; resolve the task, coordinate agents, execute code and show proof.",
      "description_basis": "detected public skill frontmatter",
      "job": "Source mirror.",
      "verdict": "UNSCORED"
    },
    "plugin:ponytail:ponytail:ponytail": {
      "description": "Lazy senior dev mode: the smallest change that fully solves the task, and a reply a busy human understands in one read. Use on any coding task (writing, fixing, refactoring, reviewing, choosing dependencies) and when the user says \"ponytail\", \"be lazy\", \"simplest solution\", \"yagni\", or complains about over-engineering or bloat. Levels: lite, full (default), ultra.",
      "description_basis": "detected public skill frontmatter",
      "job": "Minimize implementation scope while finishing the requested coding task and validation.",
      "verdict": "UNSCORED"
    },
    "plugin:ponytail:ponytail:ponytail-audit": {
      "description": "Quality audit of a whole repo: bugs, security holes, what breaks under real load, risky code without tests, slow paths, and what to delete, merge or split. Ranked, each finding explained in plain English. One-shot report, changes nothing. Use for \"audit this codebase\", \"review the whole repo\", \"find bloat\", \"what can I delete\", /ponytail-audit.",
      "description_basis": "detected public skill frontmatter",
      "job": "Audit an entire repository for correctness, security, performance and unnecessary code.",
      "verdict": "UNSCORED"
    },
    "plugin:ponytail:ponytail:ponytail-debt": {
      "description": "List every `shortcut:` comment (and older `ponytail:` ones) as a debt ledger. One-shot report, changes nothing. Use for \"ponytail debt\", \"what did ponytail defer\", \"list the shortcuts\", /ponytail-debt.",
      "description_basis": "detected public skill frontmatter",
      "job": "List recorded shortcut comments as a debt ledger.",
      "verdict": "UNSCORED"
    },
    "plugin:ponytail:ponytail:ponytail-gain": {
      "description": "Show ponytail's measured savings (code, cost, speed) from the benchmark. One-shot display. Use for /ponytail-gain, \"what does ponytail save\", \"ponytail impact\".",
      "description_basis": "detected public skill frontmatter",
      "job": "Report measured code, cost and speed savings from benchmarks.",
      "verdict": "UNSCORED"
    },
    "plugin:ponytail:ponytail:ponytail-help": {
      "description": "Quick reference for ponytail levels, skills and commands. One-shot display. Use for /ponytail-help, \"ponytail help\", \"how do I use ponytail\".",
      "description_basis": "detected public skill frontmatter",
      "job": "Explain Ponytail modes, levels and commands.",
      "verdict": "UNSCORED"
    },
    "plugin:ponytail:ponytail:ponytail-review": {
      "description": "Quality review of a change: is the logic right, is it safe, does it hold under real load, is risky code tested, is it fast enough, and is every line needed. Reads the connected code, not only the diff. Each finding is explained in plain English. Use for \"review this\", \"code review\", \"review the last commit\", \"review my PR\", \"is this over-engineered\", /ponytail-review.",
      "description_basis": "detected public skill frontmatter",
      "job": "Review a code change for correctness, risk, performance and unnecessary code.",
      "verdict": "UNSCORED"
    },
    "repo:coordinated-plan": {
      "description": "Use for a Dot and Firstmate coordinated plan with an Astra Max planning pass and a decision-complete Sol implementation handoff. Plans only; does not start execution.",
      "job": "Coordinate a decision-complete Dot/Firstmate plan for a separate executor.",
      "verdict": "PASS"
    },
    "repo:github-vercel": {
      "description": "Use when publishing a local web app to GitHub and linking it to a Vercel project for automatic production deployments.",
      "description_basis": "detected public skill frontmatter",
      "job": "Provision and verify automatic Vercel production deployments from GitHub.",
      "verdict": "PASS"
    },
    "repo:hallmark": {
      "description": "Use only when asked for Hallmark to design new websites/pages or audit/redesign existing designs.",
      "description_basis": "detected public skill frontmatter",
      "job": "Explicit deterministic Hallmark theme/scaffold/lint workflow.",
      "verdict": "PASS"
    },
    "repo:orch-eco": {
      "description": "Use for `orch-eco N`, \"orch-eco swarm\" (max 3) or \"orch-eco zerg\" (10x): the current session becomes orchestrator of eco subagents, fans out, verifies each report, and never implements a shard itself.",
      "description_basis": "detected public skill frontmatter",
      "job": "Orchestrate a user-sized fan-out of eco subagents without implementing a shard.",
      "verdict": "PASS"
    },
    "repo:skill-audit": {
      "description": "Use to audit, trim or cull all skills, or before adding, editing or removing a skill or AGENTS.md rule.",
      "description_basis": "detected public skill frontmatter",
      "job": "Measure, admit, trim and remove instructions and skills.",
      "verdict": "UNSCORED"
    },
    "repo:xqc-swarm": {
      "description": "Use for $XQC-SWARM, /swarm, /xqc-swarm, xQc coding slang (bare swarm, swarm it harder, giga cook, Astra'd/Astrid), or before you launch 2+ parallel subagents; resolve the task, coordinate agents, execute code and show proof.",
      "description_basis": "detected public skill frontmatter",
      "job": "Fan one named task out to bounded parallel subagents, verify each report, merge as one writer.",
      "verdict": "PASS"
    }
  }
}
```
