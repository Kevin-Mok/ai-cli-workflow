# Pinned upstream exact findings

Unchanged gate: blocked, 40 file/category groups, 114 occurrence records.
These are unapproved new upstream bytes; no claim of a live credential is made.
Exact contexts below are private review evidence, not publication content.

## 1. .agents/skills/harness-adapters/references/harness/commandcode.md
Category: email
Line 22; exact value: <EMAIL>`
Context: | Commit attribution | Command Code adds `Co-authored-by: CommandCodeBot <noreply@commandcode.ai>` by default and only its settings files can turn that off, so the fleet commit-msg strip removes it unless the home sets `config/keep-ai-trailers` (`../../../docs/configuration.md` "Commit attribution"). |

## 2. .agents/skills/harness-adapters/references/harness/cortex.md
Category: email
Line 24; exact value: <EMAIL>`
Context: | Commit attribution | The model, not a client setting, writes a `Generated with Snowflake CoCo` line and a `Co-authored-by: Snowflake CoCo <noreply@snowflake.com>` trailer; the spawn-owned commit-msg strip (`../../../../../bin/fm-git-strip-ai-trailers.sh`) removes both unless the home sets `config/keep-ai-trailers`. |

## 3. .agents/skills/updatefirstmate/SKILL.md
Category: email
Line 59; exact value: <EMAIL>`
Context:    **Read `AGENTS.md` now** (CLAUDE.md is a real `@AGENTS.md` pointer to it) to refresh your operating instructions before doing anything else, so you are acting on the new instructions rather than the stale ones you were started with.

## 4. .github/workflows/ci.yml
Category: email
Line 608; exact value: <EMAIL>`
Context:             '@AGENTS.md' >"$tmp"

## 5. CONTRIBUTING.md
Category: email
Line 19; exact value: <EMAIL>`
Context: 1. Fork the repo, then clone the parent repo or set your local `origin` back to the parent (<EMAIL>:kunchenguid/firstmate.git`).
Line 21; exact value: <EMAIL>`
Context: 3. Initialize the gate with your fork as the push target: `no-mistakes init --fork-url git@github.com:<you>/firstmate.git` (contributing to firstmate requires **no-mistakes v1.46.0+** for structured attestation; without a fork, plain `no-mistakes init` still works for maintainers with push access).
Line 69; exact value: <EMAIL>`
Context:   [`AGENTS.md`](AGENTS.md) owns the supervisor contract, role boundary, and bundled firstmate skill triggers; `CLAUDE.md` is a real `@AGENTS.md` pointer to it, and `.claude/skills` is a symlink to `.agents/skills`.

## 6. bin/fm-git-strip-ai-trailers.sh
Category: email
Line 54; exact value: <EMAIL>`
Context: # Command Code adds `Co-authored-by: CommandCodeBot <noreply@commandcode.ai>`
Line 134; exact value: <EMAIL>`
Context:   noreply@anthropic.com | cursoragent@* | noreply@openai.com | copilot@github.com | noreply@commandcode.ai | noreply@snowflake.com)
Line 134; exact value: <EMAIL>`
Context:   noreply@anthropic.com | cursoragent@* | noreply@openai.com | copilot@github.com | noreply@commandcode.ai | noreply@snowflake.com)
Line 134; exact value: <EMAIL>`
Context:   noreply@anthropic.com | cursoragent@* | noreply@openai.com | copilot@github.com | noreply@commandcode.ai | noreply@snowflake.com)
Line 134; exact value: <EMAIL>`
Context:   noreply@anthropic.com | cursoragent@* | noreply@openai.com | copilot@github.com | noreply@commandcode.ai | noreply@snowflake.com)
Line 134; exact value: <EMAIL>`
Context:   noreply@anthropic.com | cursoragent@* | noreply@openai.com | copilot@github.com | noreply@commandcode.ai | noreply@snowflake.com)

## 7. bin/fm-pr-health.sh
Category: email
Line 266; exact value: <EMAIL>`
Context:     git@github.com:*) remote="https://github.com/${remote#git@github.com:}" ;;
Line 266; exact value: <EMAIL>`
Context:     git@github.com:*) remote="https://github.com/${remote#git@github.com:}" ;;
Line 267; exact value: <EMAIL>`
Context:     ssh://git@github.com/*) remote="https://github.com/${remote#ssh://git@github.com/}" ;;
Line 267; exact value: <EMAIL>`
Context:     ssh://git@github.com/*) remote="https://github.com/${remote#ssh://git@github.com/}" ;;

## 8. docs/verification/commandcode.md
Category: email
Line 65; exact value: <EMAIL>`
Context: A worker commit composed by the model carried `Co-authored-by: CommandCodeBot <noreply@commandcode.ai>`, which the fleet commit-msg strip now removes.

## 9. docs/verification/cortex.md
Category: email
Line 96; exact value: <EMAIL>`
Context: The model writes `Generated with [Snowflake CoCo](https://docs.snowflake.com/en/user-guide/cortex-code/cortex-code)` and a `Co-authored-by: Snowflake CoCo <noreply@snowflake.com>` trailer into commit messages it composes; the built-in `/commit` command writes `Generated with [Cortex Code](https://docs.snowflake.com/user-guide/snowflake-cortex/cortex-agents)`.

## 10. tests/fixtures/fm-read-repetition-live.mjs
Category: credential
Line 35; exact value: `synthetic-placeholder`
Context:   pi.registerProvider("read-guard-probe", { baseUrl: "http://127.0.0.1/unused", apiKey: "synthetic-placeholder",

## 11. tests/fixtures/fm-read-repetition-sdk.mjs
Category: credential
Line 35; exact value: `synthetic-placeholder`
Context:       [provider]: { baseUrl: "https://read-replay.invalid/v1", api: "openai-completions", apiKey: "synthetic-placeholder",

## 12. tests/fm-busy-state.test.sh
Category: ip_address
Line 579; exact value: `<IP_ADDRESS>`
Context:   for version in '' 1.1.9 0.82.0 1.2 1.2.1 1.3.0 1.10.0 2.0.0 1.4.0 1.x.0 <IP_ADDRESS> 1.2.0-beta.3 1.2.0+build .1.2.0 1.2.0. 1000000000.0.0 'pi 1.4.0'; do

## 13. tests/fm-calm-pi-extension.test.sh
Category: credential
Line 2210; exact value: `<CREDENTIAL>`
Context:     apiKey: "<CREDENTIAL>",
Line 2580; exact value: `<CREDENTIAL>`
Context:     apiKey: "<CREDENTIAL>",
Line 2797; exact value: `<CREDENTIAL>`
Context:     apiKey: "<CREDENTIAL>",
Line 4117; exact value: `<CREDENTIAL>`
Context:     apiKey: "<CREDENTIAL>",

## 14. tests/fm-capacity-auto.test.sh
Category: ip_address
Line 396; exact value: `<IP_ADDRESS>`
Context:   printf 'Linux version <IP_ADDRESS>-microsoft-standard-WSL2\n' > "$proc/version"

## 15. tests/fm-ci-workflow.test.sh
Category: email
Line 94; exact value: <EMAIL>`
Context:     raise "unexpected trailing token: #{@tokens.first.inspect}" unless @tokens.empty?

## 16. tests/fm-claude-tool-exclude-live.test.sh
Category: provider_token
Line 65; exact value: `sk-ant-synthetic-capture-only`
Context:       ANTHROPIC_API_KEY=sk-ant-synthetic-capture-only \

## 17. tests/fm-contributions.test.sh
Category: ip_address
Line 1001; exact value: `<IP_ADDRESS>`
Context:     'coredns/coredns|dial tcp <IP_ADDRESS>:443: connect: connection refused|connection error' \
Line 1002; exact value: `<IP_ADDRESS>`
Context:     'openssl/openssl|read tcp <IP_ADDRESS>:50000-><IP_ADDRESS>:443: read: connection reset by peer|connection error' \
Line 1002; exact value: `<IP_ADDRESS>`
Context:     'openssl/openssl|read tcp <IP_ADDRESS>:50000-><IP_ADDRESS>:443: read: connection reset by peer|connection error' \

## 18. tests/fm-dispatch-resolve.test.sh
Category: email
Line 488; exact value: <EMAIL>`
Context:   https://user:password@gateway.example/typesafe \
Line 521; exact value: <EMAIL>`
Context: printf '%s\n' 'TYPESAFE_BASE=https://user:password@dotenv.example' > "$HOME_DIR/.env"

## 19. tests/fm-dispatch-resolve.test.sh
Category: ip_address
Line 975; exact value: `<IP_ADDRESS>`
Context: printf '%s\n' 'FM_DISPATCH_PROVIDER=systemone' 'FM_DISPATCH_MODEL=clef' 'FM_DISPATCH_BASE_URL=http://<IP_ADDRESS>:8080' \
Line 980; exact value: `<IP_ADDRESS>`
Context: assert_contains "$(cat "$LOG/argv")" 'http://<IP_ADDRESS>:8080/v1/systemone' ".env base URL is used"
Line 997; exact value: `<IP_ADDRESS>`
Context: printf '%s\n' '<IP_ADDRESS>' > "$HOME_DIR/config/dispatch-never-send"
Line 998; exact value: `<IP_ADDRESS>`
Context: FM_DISPATCH_PROVIDER=systemone FM_DISPATCH_MODEL=clef FM_DISPATCH_BASE_URL=http://<IP_ADDRESS>:8080 \

## 20. tests/fm-git-strip-ai-trailers.test.sh
Category: email
Line 41; exact value: <EMAIL>`
Context:   with_hooks_env "$hooks" git -C "$repo" commit -q --trailer 'Co-authored-by: Cursor <cursoragent@cursor.com>' -m 'fix: keep the typed message clean'
Line 45; exact value: <EMAIL>`
Context:   assert_not_contains "$body" "cursoragent@cursor.com" "Cursor email reached the commit object"
Line 60; exact value: <EMAIL>`
Context:   with_hooks_env "$hooks" git -C "$repo" commit -q --trailer 'Co-authored-by: Cursor <cursoragent@cursor.com>' --trailer 'Co-authored-by: Jane Doe <jane@example.com>' -m 'fix: mixed trailers'
Line 76; exact value: <EMAIL>`
Context:     --trailer 'Co-authored-by: Claude <noreply@anthropic.com>' \
Line 77; exact value: <EMAIL>`
Context:     --trailer 'Co-authored-by: Jane Doe <<EMAIL>>' \
Line 78; exact value: <EMAIL>`
Context:     --trailer 'Co-authored-by: Sam Roe <<EMAIL>>' -m 'fix: vendor staff co-authors'
Line 80; exact value: <EMAIL>`
Context:   assert_not_contains "$body" "noreply@anthropic.com" "the Claude bot trailer reached the commit object"
Line 81; exact value: <EMAIL>`
Context:   assert_contains "$body" "Co-authored-by: Jane Doe <<EMAIL>>" "a human at a vendor domain was stripped"
Line 82; exact value: <EMAIL>`
Context:   assert_contains "$body" "Co-authored-by: Sam Roe <<EMAIL>>" "a human at a vendor domain was stripped"
Line 106; exact value: <EMAIL>`
Context:   with_hooks_env "$hooks" git -C "$repo" commit -q --trailer 'Co-authored-by: Cursor <cursoragent@cursor.com>' -m 'fix: after a manager tried'
Line 108; exact value: <EMAIL>`
Context:   assert_not_contains "$body" "cursoragent@cursor.com" "Cursor trailer survived a hook manager's install attempt"
Line 121; exact value: <EMAIL>`
Context:   with_hooks_env "$hooks" git -C "$repo" commit -q --trailer 'Co-authored-by: Cursor <cursoragent@cursor.com>' -m 'fix: after reinstall'
Line 123; exact value: <EMAIL>`
Context:   assert_not_contains "$body" "cursoragent@cursor.com" "Cursor trailer survived after a reinstall"
Line 147; exact value: <EMAIL>`
Context:   with_hooks_env "$hooks" git -C "$repo" commit -q --trailer 'Co-authored-by: Cursor <cursoragent@cursor.com>' -m 'fix: chain'
Line 174; exact value: <EMAIL>`
Context:   with_hooks_env "$hooks" git -C "$repo" commit -q --trailer 'Co-authored-by: Cursor <cursoragent@cursor.com>' -m 'fix: husky relative'
Line 211; exact value: <EMAIL>`
Context:   with_hooks_env "$hooks" git -C "$repo" commit -q --trailer 'Co-authored-by: Cursor <cursoragent@cursor.com>' -m 'fix: late husky'
Line 247; exact value: <EMAIL>`
Context:   err=$(with_hooks_env "$hooks" git -C "$repo" commit -q --trailer 'Co-authored-by: Cursor <cursoragent@cursor.com>' -m 'fix: empty hooksPath' 2>&1) ||
Line 342; exact value: <EMAIL>`
Context:   git -C "$repo" -c core.hooksPath="$hooks" commit -q --trailer 'Co-authored-by: Cursor <cursoragent@cursor.com>' -m 'fix: git -c override'
Line 375; exact value: <EMAIL>`
Context:         git -C "$repo" commit -q --trailer 'Co-authored-by: Cursor <cursoragent@cursor.com>' -m "fix: $layout"
Line 381; exact value: <EMAIL>`
Context:         git -C "$repo" commit -q --trailer 'Co-authored-by: Cursor <cursoragent@cursor.com>' -m "fix: $layout"
Line 388; exact value: <EMAIL>`
Context:         git -C "$repo" commit -q --trailer 'Co-authored-by: Cursor <cursoragent@cursor.com>' -m "fix: $layout"
Line 446; exact value: <EMAIL>`
Context:     -m 'Co-authored-by: Snowflake CoCo <noreply@snowflake.com>' \
Line 447; exact value: <EMAIL>`
Context:     -m 'Co-authored-by: Jane Doe <<EMAIL>>' \
Line 451; exact value: <EMAIL>`
Context:   assert_not_contains "$body" "noreply@snowflake.com" "Cortex bot address reached the commit object"
Line 453; exact value: <EMAIL>`
Context:   assert_contains "$body" "Co-authored-by: Jane Doe <<EMAIL>>" "a human at the vendor domain was stripped"
Line 461; exact value: <EMAIL>`
Context:   printf '%s\n' 'fix: subject' '' 'Co-authored-by: Cursor <cursoragent@cursor.com>' >"$msg"
Line 471; exact value: <EMAIL>`
Context:   printf '%s\n' 'Add computed sum to answer.txt' '' 'Co-authored-by: CommandCodeBot <noreply@commandcode.ai>' >"$msg"
Line 493; exact value: <EMAIL>`
Context:   with_hooks_env "$hooks" git -C "$repo" commit -q --trailer 'Co-authored-by: Cursor <cursoragent@cursor.com>' -m 'fix: kept trailer'
Line 495; exact value: <EMAIL>`
Context:   assert_contains "$body" "cursoragent@cursor.com" "install --no-strip still stripped the trailer"

## 21. tests/fm-lane-vitals.test.sh
Category: ip_address
Line 78; exact value: `<IP_ADDRESS>`
Context:   printf 'Linux version <IP_ADDRESS>-microsoft-standard-WSL2\n' > "$proc/version"

## 22. tests/fm-lavish-url.test.sh
Category: email
Line 446; exact value: `secret@plain.example.test`
Context:   for url in "file:///etc/passwd" "ftp://plain.example.test/" "https://user:secret@plain.example.test/" "javascript:alert(1)" "https:///nohost"; do

## 23. tests/fm-pi-branch-live-e2e.test.sh
Category: credential
Line 130; exact value: `fm-live-placeholder`
Context:     baseUrl: "https://fm-live-main.invalid/v1", api: "openai-completions", apiKey: "fm-live-placeholder",
Line 324; exact value: `fm-live-placeholder`
Context:       "apiKey": "fm-live-placeholder",
Line 494; exact value: `fm-live-placeholder`
Context:       "apiKey": "fm-live-placeholder",
Line 582; exact value: `fm-live-placeholder`
Context:       "apiKey": "fm-live-placeholder",
Line 860; exact value: `fm-live-placeholder`
Context:       "apiKey": "fm-live-placeholder",

## 24. tests/fm-pi-worker-stream-live-e2e.test.sh
Category: credential
Line 84; exact value: `synthetic-local-only`
Context: {"providers":{"fm-worker-stream":{"baseUrl":"https://fm-worker-stream.invalid/v1","api":"openai-completions","apiKey":"synthetic-local-only","models":[{"id":"stream","name":"stream","contextWindow":8192,"maxTokens":512}]}}}

## 25. tests/fm-polytoken-harness.test.sh
Category: email
Line 1066; exact value: `fixture@firstmate.test`
Context:   git -C "$PROJ_DIR" -c user.email=fixture@firstmate.test -c user.name=fixture \

## 26. tests/fm-pr-check-security.test.sh
Category: email
Line 441; exact value: <EMAIL>`
Context:   'https://user@gitlab.com/g/p/-/merge_requests/1'
Line 472; exact value: <EMAIL>`
Context:   'https://user@gerrit.example/c/proj/+/1'
Line 489; exact value: <EMAIL>`
Context:   'https://user@github.com/o/r/pull/1'
Line 490; exact value: <EMAIL>`
Context:   'https://user:pass@github.com/o/r/pull/1'

## 27. tests/fm-pr-health.test.sh
Category: email
Line 242; exact value: <EMAIL>`
Context:   git -C "$wt" remote add origin git@github.com:o/r.git
Line 327; exact value: <EMAIL>`
Context:   git -C "$home/mate-copy" remote add origin git@github.com:o/r.git
Line 350; exact value: <EMAIL>`
Context:   git -C "$wt" remote add origin git@github.com:o/r.git
Line 373; exact value: <EMAIL>`
Context:   git -C "$wt" remote add origin git@github.com:o/r.git
Line 402; exact value: <EMAIL>`
Context:   git -C "$wt" remote add origin git@github.com:o/r.git
Line 467; exact value: <EMAIL>`
Context:   git -C "$wt" remote add origin git@github.com:o/r.git
Line 489; exact value: <EMAIL>`
Context:   git -C "$wt" remote add origin git@github.com:o/r.git
Line 623; exact value: <EMAIL>`
Context:   git -C "$home/copy" remote add origin git@gitlab.com:o/r.git
Line 653; exact value: <EMAIL>`
Context:       git -C "$home/copy$n" remote add origin git@github.com:o/r.git

## 28. tests/fm-procevent.test.sh
Category: ip_address
Line 3120; exact value: `<IP_ADDRESS>`
Context: printf '%s\n' '<IP_ADDRESS>' > "$HOST_HOME/config/lavish-axi-host"

## 29. tests/fm-public-followup.test.sh
Category: email
Line 3571; exact value: <EMAIL>`
Context: pr-merged|["pr_url"]|pr-merged|{"pr_url":"https://user@github.com/example/repo/pull/12"}|reject

## 30. tests/fm-remote-doctor.test.sh
Category: ip_address
Line 65; exact value: `<IP_ADDRESS>`
Context: hold SSH_CONNECTION='<IP_ADDRESS> 51234 <IP_ADDRESS> 22' SSH_CLIENT='<IP_ADDRESS> 51234 22'
Line 65; exact value: `<IP_ADDRESS>`
Context: hold SSH_CONNECTION='<IP_ADDRESS> 51234 <IP_ADDRESS> 22' SSH_CLIENT='<IP_ADDRESS> 51234 22'
Line 65; exact value: `<IP_ADDRESS>`
Context: hold SSH_CONNECTION='<IP_ADDRESS> 51234 <IP_ADDRESS> 22' SSH_CLIENT='<IP_ADDRESS> 51234 22'

## 31. tests/fm-remote-herdr-guard.test.sh
Category: ip_address
Line 234; exact value: `<IP_ADDRESS>`
Context: hold SSH_CONNECTION='<IP_ADDRESS> 51234 <IP_ADDRESS> 22' SSH_CLIENT='<IP_ADDRESS> 51234 22'
Line 234; exact value: `<IP_ADDRESS>`
Context: hold SSH_CONNECTION='<IP_ADDRESS> 51234 <IP_ADDRESS> 22' SSH_CLIENT='<IP_ADDRESS> 51234 22'
Line 234; exact value: `<IP_ADDRESS>`
Context: hold SSH_CONNECTION='<IP_ADDRESS> 51234 <IP_ADDRESS> 22' SSH_CLIENT='<IP_ADDRESS> 51234 22'

## 32. tests/fm-remote-secondmate-lifecycle-e2e.test.sh
Category: email
Line 763; exact value: <EMAIL>`
Context: forge_project gitlab-app 'ssh:<EMAIL>:2222/group/subgroup/gitlab-app.git'
Line 764; exact value: <EMAIL>`
Context: forge_project scp-app <EMAIL>:group/scp-app.git'
Line 792; exact value: <EMAIL>`
Context:   'gitlab-app=ssh:<EMAIL>:2222/group/subgroup/gitlab-app.git' \
Line 793; exact value: <EMAIL>`
Context:   'scp-app=<EMAIL>:group/scp-app.git' 2>&1) \
Line 815; exact value: <EMAIL>`
Context:   'served from <EMAIL>:group/scp-app.git' ] \

## 33. tests/fm-self-repo-role.test.sh
Category: email
Line 240; exact value: <EMAIL>`
Context:     git@github.com:kunchenguid/firstmate.git/; do

## 34. tests/fm-sessionstart-hook-live-e2e.test.sh
Category: credential
Line 433; exact value: `<CREDENTIAL>`
Context:     apiKey: "<CREDENTIAL>",

## 35. tests/fm-spawn-dispatch-profile.test.sh
Category: email
Line 846; exact value: <EMAIL>`
Context:     "$id" "$PROJ_DIR" "cd . && git commit -q --allow-empty --trailer 'Co-authored-by: Cursor <cursoragent@cursor.com>' -m 'fix: chained raw launch'")
Line 858; exact value: <EMAIL>`
Context:   assert_not_contains "$body" "cursoragent@cursor.com" "the AI trailer reached a commit made after the first step of a chained raw launch"

## 36. tests/fm-spawn-dispatch-profile.test.sh
Category: ip_address
Line 2155; exact value: `<IP_ADDRESS>`
Context:   printf '%s\n' '<IP_ADDRESS>' > "$HOME_DIR/config/lavish-axi-host"
Line 2160; exact value: `<IP_ADDRESS>`
Context:   assert_contains "$launch" "export LAVISH_AXI_HOST='<IP_ADDRESS>';" \

## 37. tests/fm-stow-guard.test.sh
Category: email
Line 18; exact value: `fixture@example.test`
Context: git -C "$PRIMARY" config user.email fixture@example.test

## 38. tests/fm-task-delivery.test.sh
Category: email
Line 1261; exact value: <EMAIL>`
Context:     printf '@AGENTS.md\n' > "$proj/CLAUDE.md"
Line 1285; exact value: <EMAIL>`
Context:       [ "$(cat "$proj/CLAUDE.md")" = '@AGENTS.md' ] || fail "spawn changed the project import"

## 39. tests/fm-tool-update-check.test.sh
Category: ip_address
Line 1176; exact value: `<IP_ADDRESS>`
Context: 0.10.0 <IP_ADDRESS> newer

## 40. tests/opencode-v2-live-fixture.py
Category: credential
Line 89; exact value: `isolated-test-not-a-secret`
Context:         "providers": {"fixture": {"package": "@opencode/ai/providers/openai-compatible", "settings": {"baseURL": f"http://127.0.0.1:{provider.server_port}/v1", "apiKey": "isolated-test-not-a-secret"}, "models": {"native": {"capabilities": {"tools": True, "input": ["text"], "output": ["text"]}, "limit": {"context": 100000, "output": 1000}, "variants": [{"id": "proof", "body": {"fixture_variant": "proof"}}]}}}},
Line 128; exact value: `<CREDENTIAL>`
Context:         password = <CREDENTIAL> next((line.removeprefix("server password ") for line in logpath.read_text().splitlines() if line.startswith("server password ")), None), "server readiness")

