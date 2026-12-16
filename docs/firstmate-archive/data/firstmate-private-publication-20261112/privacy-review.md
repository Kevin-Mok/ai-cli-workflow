# Private exact privacy review

Exact matched values and contexts stay in this mode-0600 report.
These are source-context classifications, not a gate waiver.

## Occurrence 1: .agents/skills/updatefirstmate/SKILL.md:58

Category: email

Exact value: <EMAIL>`

Context:
```text
   **Read `AGENTS.md` now** (CLAUDE.md is a real `@AGENTS.md` pointer to it) to refresh your operating instructions before doing anything else, so you are acting on the new instructions rather than the stale ones you were started with.
```

Explanation: Claude import-pointer syntax misidentified as an email; repository protocol text rather than a contact address.

Disposition: gate still blocks.

## Occurrence 2: .github/workflows/ci.yml:521

Category: email

Exact value: <EMAIL>`

Context:
```text
            '@AGENTS.md' >"$tmp"
```

Explanation: Claude import-pointer syntax misidentified as an email; repository protocol text rather than a contact address.

Disposition: gate still blocks.

## Occurrence 3: CONTRIBUTING.md:19

Category: email

Exact value: <EMAIL>`

Context:
```text
1. Fork the repo, then clone the parent repo or set your local `origin` back to the parent (<EMAIL>:kunchenguid/firstmate.git`).
```

Explanation: Public Git SSH clone URL syntax matched as email; intended source transport example.

Disposition: gate still blocks.

## Occurrence 4: CONTRIBUTING.md:21

Category: email

Exact value: <EMAIL>`

Context:
```text
3. Initialize the gate with your fork as the push target: `no-mistakes init --fork-url git@github.com:<you>/firstmate.git` (contributing to firstmate requires **no-mistakes v1.46.0+** for structured attestation; without a fork, plain `no-mistakes init` still works for maintainers with push access).
```

Explanation: Public Git SSH clone URL syntax matched as email; intended source transport example.

Disposition: gate still blocks.

## Occurrence 5: CONTRIBUTING.md:59

Category: email

Exact value: <EMAIL>`

Context:
```text
  [`AGENTS.md`](AGENTS.md) owns the supervisor contract, role boundary, and bundled firstmate skill triggers; `CLAUDE.md` is a real `@AGENTS.md` pointer to it, and `.claude/skills` is a symlink to `.agents/skills`.
```

Explanation: Claude import-pointer syntax misidentified as an email; repository protocol text rather than a contact address.

Disposition: gate still blocks.

## Occurrence 6: bin/fm-git-strip-ai-trailers.sh:117

Category: email

Exact value: <EMAIL>`

Context:
```text
  noreply@anthropic.com | cursoragent@* | noreply@openai.com | copilot@github.com)
```

Explanation: Bot/human trailer identity literal used by stripping logic or regression assertions. Email heuristic matches supported identity example; not mailbox content or a credential.

Disposition: gate still blocks.

## Occurrence 7: bin/fm-git-strip-ai-trailers.sh:117

Category: email

Exact value: <EMAIL>`

Context:
```text
  noreply@anthropic.com | cursoragent@* | noreply@openai.com | copilot@github.com)
```

Explanation: Bot/human trailer identity literal used by stripping logic or regression assertions. Email heuristic matches supported identity example; not mailbox content or a credential.

Disposition: gate still blocks.

## Occurrence 8: bin/fm-git-strip-ai-trailers.sh:117

Category: email

Exact value: <EMAIL>`

Context:
```text
  noreply@anthropic.com | cursoragent@* | noreply@openai.com | copilot@github.com)
```

Explanation: Bot/human trailer identity literal used by stripping logic or regression assertions. Email heuristic matches supported identity example; not mailbox content or a credential.

Disposition: gate still blocks.

## Occurrence 9: tests/fm-calm-pi-extension.test.sh:2209

Category: credential

Exact value: `<CREDENTIAL>`

Context:
```text
    apiKey: "<CREDENTIAL>",
```

Explanation: apiKey property in controlled local test provider/model fixture. Credential-assignment heuristic matches the literal even though the test uses a dummy key. No live credential verified.

Disposition: gate still blocks.

## Occurrence 10: tests/fm-calm-pi-extension.test.sh:2579

Category: credential

Exact value: `<CREDENTIAL>`

Context:
```text
    apiKey: "<CREDENTIAL>",
```

Explanation: apiKey property in controlled local test provider/model fixture. Credential-assignment heuristic matches the literal even though the test uses a dummy key. No live credential verified.

Disposition: gate still blocks.

## Occurrence 11: tests/fm-calm-pi-extension.test.sh:2796

Category: credential

Exact value: `<CREDENTIAL>`

Context:
```text
    apiKey: "<CREDENTIAL>",
```

Explanation: apiKey property in controlled local test provider/model fixture. Credential-assignment heuristic matches the literal even though the test uses a dummy key. No live credential verified.

Disposition: gate still blocks.

## Occurrence 12: tests/fm-calm-pi-extension.test.sh:4116

Category: credential

Exact value: `<CREDENTIAL>`

Context:
```text
    apiKey: "<CREDENTIAL>",
```

Explanation: apiKey property in controlled local test provider/model fixture. Credential-assignment heuristic matches the literal even though the test uses a dummy key. No live credential verified.

Disposition: gate still blocks.

## Occurrence 13: tests/fm-calm-pi-queue-retention-live-e2e.test.sh:90

Category: credential

Exact value: `<CREDENTIAL>`

Context:
```text
    apiKey: "<CREDENTIAL>",
```

Explanation: apiKey property in controlled local test provider/model fixture. Credential-assignment heuristic matches the literal even though the test uses a dummy key. No live credential verified.

Disposition: gate still blocks.

## Occurrence 14: tests/fm-forge-detect.test.sh:23

Category: email

Exact value: <EMAIL>`

Context:
```text
  git -C "$clone" remote add origin ssh:<EMAIL>:29418/group/apps/console
```

Explanation: Controlled remote URL/security/project-origin test literal; email heuristic matches SSH identity, userinfo or hostile-URL example. Not evidence of a real external session.

Disposition: gate still blocks.

## Occurrence 15: tests/fm-forge-detect.test.sh:48

Category: email

Exact value: <EMAIL>`

Context:
```text
  git -C "$clone" remote add origin git@github.com:owner/repo.git
```

Explanation: Controlled remote URL/security/project-origin test literal; email heuristic matches SSH identity, userinfo or hostile-URL example. Not evidence of a real external session.

Disposition: gate still blocks.

## Occurrence 16: tests/fm-forge-detect.test.sh:53

Category: email

Exact value: <EMAIL>`

Context:
```text
  git -C "$clone" remote add origin ssh:<EMAIL>:2222/group/project.git
```

Explanation: Controlled remote URL/security/project-origin test literal; email heuristic matches SSH identity, userinfo or hostile-URL example. Not evidence of a real external session.

Disposition: gate still blocks.

## Occurrence 17: tests/fm-forge-detect.test.sh:59

Category: email

Exact value: <EMAIL>`

Context:
```text
  git -C "$clone" remote add origin ssh:<EMAIL>/29418/project.git
```

Explanation: Controlled remote URL/security/project-origin test literal; email heuristic matches SSH identity, userinfo or hostile-URL example. Not evidence of a real external session.

Disposition: gate still blocks.

## Occurrence 18: tests/fm-forge-detect.test.sh:72

Category: email

Exact value: <EMAIL>`

Context:
```text
  git -C "$clone" remote add origin ssh:<EMAIL>:29418/proj
```

Explanation: Controlled remote URL/security/project-origin test literal; email heuristic matches SSH identity, userinfo or hostile-URL example. Not evidence of a real external session.

Disposition: gate still blocks.

## Occurrence 19: tests/fm-git-strip-ai-trailers.test.sh:41

Category: email

Exact value: <EMAIL>`

Context:
```text
  with_hooks_env "$hooks" git -C "$repo" commit -q --trailer 'Co-authored-by: Cursor <cursoragent@cursor.com>' -m 'fix: keep the typed message clean'
```

Explanation: Bot/human trailer identity literal used by stripping logic or regression assertions. Email heuristic matches supported identity example; not mailbox content or a credential.

Disposition: gate still blocks.

## Occurrence 20: tests/fm-git-strip-ai-trailers.test.sh:45

Category: email

Exact value: <EMAIL>`

Context:
```text
  assert_not_contains "$body" "cursoragent@cursor.com" "Cursor email reached the commit object"
```

Explanation: Bot/human trailer identity literal used by stripping logic or regression assertions. Email heuristic matches supported identity example; not mailbox content or a credential.

Disposition: gate still blocks.

## Occurrence 21: tests/fm-git-strip-ai-trailers.test.sh:60

Category: email

Exact value: <EMAIL>`

Context:
```text
  with_hooks_env "$hooks" git -C "$repo" commit -q --trailer 'Co-authored-by: Cursor <cursoragent@cursor.com>' --trailer 'Co-authored-by: Jane Doe <jane@example.com>' -m 'fix: mixed trailers'
```

Explanation: Bot/human trailer identity literal used by stripping logic or regression assertions. Email heuristic matches supported identity example; not mailbox content or a credential.

Disposition: gate still blocks.

## Occurrence 22: tests/fm-git-strip-ai-trailers.test.sh:76

Category: email

Exact value: <EMAIL>`

Context:
```text
    --trailer 'Co-authored-by: Claude <noreply@anthropic.com>' \
```

Explanation: Bot/human trailer identity literal used by stripping logic or regression assertions. Email heuristic matches supported identity example; not mailbox content or a credential.

Disposition: gate still blocks.

## Occurrence 23: tests/fm-git-strip-ai-trailers.test.sh:77

Category: email

Exact value: <EMAIL>`

Context:
```text
    --trailer 'Co-authored-by: Jane Doe <<EMAIL>>' \
```

Explanation: Bot/human trailer identity literal used by stripping logic or regression assertions. Email heuristic matches supported identity example; not mailbox content or a credential.

Disposition: gate still blocks.

## Occurrence 24: tests/fm-git-strip-ai-trailers.test.sh:78

Category: email

Exact value: <EMAIL>`

Context:
```text
    --trailer 'Co-authored-by: Sam Roe <<EMAIL>>' -m 'fix: vendor staff co-authors'
```

Explanation: Bot/human trailer identity literal used by stripping logic or regression assertions. Email heuristic matches supported identity example; not mailbox content or a credential.

Disposition: gate still blocks.

## Occurrence 25: tests/fm-git-strip-ai-trailers.test.sh:80

Category: email

Exact value: <EMAIL>`

Context:
```text
  assert_not_contains "$body" "noreply@anthropic.com" "the Claude bot trailer reached the commit object"
```

Explanation: Bot/human trailer identity literal used by stripping logic or regression assertions. Email heuristic matches supported identity example; not mailbox content or a credential.

Disposition: gate still blocks.

## Occurrence 26: tests/fm-git-strip-ai-trailers.test.sh:81

Category: email

Exact value: <EMAIL>`

Context:
```text
  assert_contains "$body" "Co-authored-by: Jane Doe <<EMAIL>>" "a human at a vendor domain was stripped"
```

Explanation: Bot/human trailer identity literal used by stripping logic or regression assertions. Email heuristic matches supported identity example; not mailbox content or a credential.

Disposition: gate still blocks.

## Occurrence 27: tests/fm-git-strip-ai-trailers.test.sh:82

Category: email

Exact value: <EMAIL>`

Context:
```text
  assert_contains "$body" "Co-authored-by: Sam Roe <<EMAIL>>" "a human at a vendor domain was stripped"
```

Explanation: Bot/human trailer identity literal used by stripping logic or regression assertions. Email heuristic matches supported identity example; not mailbox content or a credential.

Disposition: gate still blocks.

## Occurrence 28: tests/fm-git-strip-ai-trailers.test.sh:106

Category: email

Exact value: <EMAIL>`

Context:
```text
  with_hooks_env "$hooks" git -C "$repo" commit -q --trailer 'Co-authored-by: Cursor <cursoragent@cursor.com>' -m 'fix: after a manager tried'
```

Explanation: Bot/human trailer identity literal used by stripping logic or regression assertions. Email heuristic matches supported identity example; not mailbox content or a credential.

Disposition: gate still blocks.

## Occurrence 29: tests/fm-git-strip-ai-trailers.test.sh:108

Category: email

Exact value: <EMAIL>`

Context:
```text
  assert_not_contains "$body" "cursoragent@cursor.com" "Cursor trailer survived a hook manager's install attempt"
```

Explanation: Bot/human trailer identity literal used by stripping logic or regression assertions. Email heuristic matches supported identity example; not mailbox content or a credential.

Disposition: gate still blocks.

## Occurrence 30: tests/fm-git-strip-ai-trailers.test.sh:121

Category: email

Exact value: <EMAIL>`

Context:
```text
  with_hooks_env "$hooks" git -C "$repo" commit -q --trailer 'Co-authored-by: Cursor <cursoragent@cursor.com>' -m 'fix: after reinstall'
```

Explanation: Bot/human trailer identity literal used by stripping logic or regression assertions. Email heuristic matches supported identity example; not mailbox content or a credential.

Disposition: gate still blocks.

## Occurrence 31: tests/fm-git-strip-ai-trailers.test.sh:123

Category: email

Exact value: <EMAIL>`

Context:
```text
  assert_not_contains "$body" "cursoragent@cursor.com" "Cursor trailer survived after a reinstall"
```

Explanation: Bot/human trailer identity literal used by stripping logic or regression assertions. Email heuristic matches supported identity example; not mailbox content or a credential.

Disposition: gate still blocks.

## Occurrence 32: tests/fm-git-strip-ai-trailers.test.sh:147

Category: email

Exact value: <EMAIL>`

Context:
```text
  with_hooks_env "$hooks" git -C "$repo" commit -q --trailer 'Co-authored-by: Cursor <cursoragent@cursor.com>' -m 'fix: chain'
```

Explanation: Bot/human trailer identity literal used by stripping logic or regression assertions. Email heuristic matches supported identity example; not mailbox content or a credential.

Disposition: gate still blocks.

## Occurrence 33: tests/fm-git-strip-ai-trailers.test.sh:174

Category: email

Exact value: <EMAIL>`

Context:
```text
  with_hooks_env "$hooks" git -C "$repo" commit -q --trailer 'Co-authored-by: Cursor <cursoragent@cursor.com>' -m 'fix: husky relative'
```

Explanation: Bot/human trailer identity literal used by stripping logic or regression assertions. Email heuristic matches supported identity example; not mailbox content or a credential.

Disposition: gate still blocks.

## Occurrence 34: tests/fm-git-strip-ai-trailers.test.sh:211

Category: email

Exact value: <EMAIL>`

Context:
```text
  with_hooks_env "$hooks" git -C "$repo" commit -q --trailer 'Co-authored-by: Cursor <cursoragent@cursor.com>' -m 'fix: late husky'
```

Explanation: Bot/human trailer identity literal used by stripping logic or regression assertions. Email heuristic matches supported identity example; not mailbox content or a credential.

Disposition: gate still blocks.

## Occurrence 35: tests/fm-git-strip-ai-trailers.test.sh:247

Category: email

Exact value: <EMAIL>`

Context:
```text
  err=$(with_hooks_env "$hooks" git -C "$repo" commit -q --trailer 'Co-authored-by: Cursor <cursoragent@cursor.com>' -m 'fix: empty hooksPath' 2>&1) ||
```

Explanation: Bot/human trailer identity literal used by stripping logic or regression assertions. Email heuristic matches supported identity example; not mailbox content or a credential.

Disposition: gate still blocks.

## Occurrence 36: tests/fm-git-strip-ai-trailers.test.sh:342

Category: email

Exact value: <EMAIL>`

Context:
```text
  git -C "$repo" -c core.hooksPath="$hooks" commit -q --trailer 'Co-authored-by: Cursor <cursoragent@cursor.com>' -m 'fix: git -c override'
```

Explanation: Bot/human trailer identity literal used by stripping logic or regression assertions. Email heuristic matches supported identity example; not mailbox content or a credential.

Disposition: gate still blocks.

## Occurrence 37: tests/fm-git-strip-ai-trailers.test.sh:375

Category: email

Exact value: <EMAIL>`

Context:
```text
        git -C "$repo" commit -q --trailer 'Co-authored-by: Cursor <cursoragent@cursor.com>' -m "fix: $layout"
```

Explanation: Bot/human trailer identity literal used by stripping logic or regression assertions. Email heuristic matches supported identity example; not mailbox content or a credential.

Disposition: gate still blocks.

## Occurrence 38: tests/fm-git-strip-ai-trailers.test.sh:381

Category: email

Exact value: <EMAIL>`

Context:
```text
        git -C "$repo" commit -q --trailer 'Co-authored-by: Cursor <cursoragent@cursor.com>' -m "fix: $layout"
```

Explanation: Bot/human trailer identity literal used by stripping logic or regression assertions. Email heuristic matches supported identity example; not mailbox content or a credential.

Disposition: gate still blocks.

## Occurrence 39: tests/fm-git-strip-ai-trailers.test.sh:388

Category: email

Exact value: <EMAIL>`

Context:
```text
        git -C "$repo" commit -q --trailer 'Co-authored-by: Cursor <cursoragent@cursor.com>' -m "fix: $layout"
```

Explanation: Bot/human trailer identity literal used by stripping logic or regression assertions. Email heuristic matches supported identity example; not mailbox content or a credential.

Disposition: gate still blocks.

## Occurrence 40: tests/fm-git-strip-ai-trailers.test.sh:436

Category: email

Exact value: <EMAIL>`

Context:
```text
  printf '%s\n' 'fix: subject' '' 'Co-authored-by: Cursor <cursoragent@cursor.com>' >"$msg"
```

Explanation: Bot/human trailer identity literal used by stripping logic or regression assertions. Email heuristic matches supported identity example; not mailbox content or a credential.

Disposition: gate still blocks.

## Occurrence 41: tests/fm-mail.test.sh:1324

Category: email

Exact value: <EMAIL>`

Context:
```text
            return ('OK', [(b'', b'Subject: recovered\r\nFrom: <EMAIL>\r\n\r\n')])
```

Explanation: Synthetic recovered-mail sender in an in-process fake IMAP response/assertion. Not evidence of a live mailbox message.

Disposition: gate still blocks.

## Occurrence 42: tests/fm-mail.test.sh:1351

Category: email

Exact value: <EMAIL>`

Context:
```text
  assert_contains "$out" $'82\t\<EMAIL>\trecovered\tretry' \
```

Explanation: Synthetic recovered-mail sender in an in-process fake IMAP response/assertion. Not evidence of a live mailbox message.

Disposition: gate still blocks.

## Occurrence 43: tests/fm-mail.test.sh:1362

Category: email

Exact value: <EMAIL>`

Context:
```text
  assert_contains "$out" $'82\t\<EMAIL>\trecovered\tretry' \
```

Explanation: Synthetic recovered-mail sender in an in-process fake IMAP response/assertion. Not evidence of a live mailbox message.

Disposition: gate still blocks.

## Occurrence 44: tests/fm-mail.test.sh:1695

Category: email

Exact value: <EMAIL>`

Context:
```text
            return ('OK', [(b'', b'Subject: recovered\r\nFrom: <EMAIL>\r\n\r\n')])
```

Explanation: Synthetic recovered-mail sender in an in-process fake IMAP response/assertion. Not evidence of a live mailbox message.

Disposition: gate still blocks.

## Occurrence 45: tests/fm-mail.test.sh:1808

Category: email

Exact value: <EMAIL>`

Context:
```text
            return ('OK', [(b'', b'Subject: recovered\r\nFrom: <EMAIL>\r\n\r\n')])
```

Explanation: Synthetic recovered-mail sender in an in-process fake IMAP response/assertion. Not evidence of a live mailbox message.

Disposition: gate still blocks.

## Occurrence 46: tests/fm-mail.test.sh:1834

Category: email

Exact value: <EMAIL>`

Context:
```text
  assert_contains "$out" $'81\t\<EMAIL>\trecovered\tretry' \
```

Explanation: Synthetic recovered-mail sender in an in-process fake IMAP response/assertion. Not evidence of a live mailbox message.

Disposition: gate still blocks.

## Occurrence 47: tests/fm-pi-branch-live-e2e.test.sh:277

Category: credential

Exact value: `fm-live-placeholder`

Context:
```text
      "apiKey": "fm-live-placeholder",
```

Explanation: apiKey property in controlled local test provider/model fixture. Credential-assignment heuristic matches the literal even though the test uses a dummy key. No live credential verified.

Disposition: gate still blocks.

## Occurrence 48: tests/fm-pi-branch-live-e2e.test.sh:447

Category: credential

Exact value: `fm-live-placeholder`

Context:
```text
      "apiKey": "fm-live-placeholder",
```

Explanation: apiKey property in controlled local test provider/model fixture. Credential-assignment heuristic matches the literal even though the test uses a dummy key. No live credential verified.

Disposition: gate still blocks.

## Occurrence 49: tests/fm-pi-branch-live-e2e.test.sh:535

Category: credential

Exact value: `fm-live-placeholder`

Context:
```text
      "apiKey": "fm-live-placeholder",
```

Explanation: apiKey property in controlled local test provider/model fixture. Credential-assignment heuristic matches the literal even though the test uses a dummy key. No live credential verified.

Disposition: gate still blocks.

## Occurrence 50: tests/fm-pi-branch-live-e2e.test.sh:813

Category: credential

Exact value: `fm-live-placeholder`

Context:
```text
      "apiKey": "fm-live-placeholder",
```

Explanation: apiKey property in controlled local test provider/model fixture. Credential-assignment heuristic matches the literal even though the test uses a dummy key. No live credential verified.

Disposition: gate still blocks.

## Occurrence 51: tests/fm-pr-check-security.test.sh:333

Category: email

Exact value: <EMAIL>`

Context:
```text
  'https://user@gitlab.com/g/p/-/merge_requests/1'
```

Explanation: Controlled remote URL/security/project-origin test literal; email heuristic matches SSH identity, userinfo or hostile-URL example. Not evidence of a real external session.

Disposition: gate still blocks.

## Occurrence 52: tests/fm-pr-check-security.test.sh:364

Category: email

Exact value: <EMAIL>`

Context:
```text
  'https://user@gerrit.example/c/proj/+/1'
```

Explanation: Controlled remote URL/security/project-origin test literal; email heuristic matches SSH identity, userinfo or hostile-URL example. Not evidence of a real external session.

Disposition: gate still blocks.

## Occurrence 53: tests/fm-pr-check-security.test.sh:381

Category: email

Exact value: <EMAIL>`

Context:
```text
  'https://user@github.com/o/r/pull/1'
```

Explanation: Controlled remote URL/security/project-origin test literal; email heuristic matches SSH identity, userinfo or hostile-URL example. Not evidence of a real external session.

Disposition: gate still blocks.

## Occurrence 54: tests/fm-pr-check-security.test.sh:382

Category: email

Exact value: <EMAIL>`

Context:
```text
  'https://user:pass@github.com/o/r/pull/1'
```

Explanation: Controlled remote URL/security/project-origin test literal; email heuristic matches SSH identity, userinfo or hostile-URL example. Not evidence of a real external session.

Disposition: gate still blocks.

## Occurrence 55: tests/fm-procevent.test.sh:2967

Category: ip_address

Exact value: `<IP_ADDRESS>`

Context:
```text
printf '%s\n' '<IP_ADDRESS>' > "$HOST_HOME/config/lavish-axi-host"
```

Explanation: Literal IP in remote/session/host test setup; IP heuristic does not distinguish synthetic transport fixtures from sensitive deployment addresses.

Disposition: gate still blocks.

## Occurrence 56: tests/fm-project-origin.test.sh:38

Category: email

Exact value: <EMAIL>`

Context:
```text
accepts 'ssh:<EMAIL>:2222/group/subgroup/app.git'
```

Explanation: Controlled remote URL/security/project-origin test literal; email heuristic matches SSH identity, userinfo or hostile-URL example. Not evidence of a real external session.

Disposition: gate still blocks.

## Occurrence 57: tests/fm-project-origin.test.sh:42

Category: email

Exact value: <EMAIL>`

Context:
```text
accepts 'https://user:<EMAIL>/org/app.git'
```

Explanation: Controlled remote URL/security/project-origin test literal; email heuristic matches SSH identity, userinfo or hostile-URL example. Not evidence of a real external session.

Disposition: gate still blocks.

## Occurrence 58: tests/fm-project-origin.test.sh:43

Category: email

Exact value: <EMAIL>`

Context:
```text
accepts <EMAIL>:group/app.git'
```

Explanation: Controlled remote URL/security/project-origin test literal; email heuristic matches SSH identity, userinfo or hostile-URL example. Not evidence of a real external session.

Disposition: gate still blocks.

## Occurrence 59: tests/fm-project-origin.test.sh:46

Category: ip_address

Exact value: `<IP_ADDRESS>`

Context:
```text
accepts 'git@<IP_ADDRESS>:/srv/git/app.git'
```

Explanation: Literal IP in remote/session/host test setup; IP heuristic does not distinguish synthetic transport fixtures from sensitive deployment addresses.

Disposition: gate still blocks.

## Occurrence 60: tests/fm-project-origin.test.sh:51

Category: email

Exact value: <EMAIL>`

Context:
```text
accepts <EMAIL>:kunchenguid/firstmate.git'
```

Explanation: Controlled remote URL/security/project-origin test literal; email heuristic matches SSH identity, userinfo or hostile-URL example. Not evidence of a real external session.

Disposition: gate still blocks.

## Occurrence 61: tests/fm-public-followup.test.sh:3568

Category: email

Exact value: <EMAIL>`

Context:
```text
pr-merged|["pr_url"]|pr-merged|{"pr_url":"https://user@github.com/example/repo/pull/12"}|reject
```

Explanation: Controlled remote URL/security/project-origin test literal; email heuristic matches SSH identity, userinfo or hostile-URL example. Not evidence of a real external session.

Disposition: gate still blocks.

## Occurrence 62: tests/fm-remote-doctor.test.sh:61

Category: ip_address

Exact value: `<IP_ADDRESS>`

Context:
```text
hold SSH_CONNECTION='<IP_ADDRESS> 51234 <IP_ADDRESS> 22' SSH_CLIENT='<IP_ADDRESS> 51234 22'
```

Explanation: Literal IP in remote/session/host test setup; IP heuristic does not distinguish synthetic transport fixtures from sensitive deployment addresses.

Disposition: gate still blocks.

## Occurrence 63: tests/fm-remote-doctor.test.sh:61

Category: ip_address

Exact value: `<IP_ADDRESS>`

Context:
```text
hold SSH_CONNECTION='<IP_ADDRESS> 51234 <IP_ADDRESS> 22' SSH_CLIENT='<IP_ADDRESS> 51234 22'
```

Explanation: Literal IP in remote/session/host test setup; IP heuristic does not distinguish synthetic transport fixtures from sensitive deployment addresses.

Disposition: gate still blocks.

## Occurrence 64: tests/fm-remote-doctor.test.sh:61

Category: ip_address

Exact value: `<IP_ADDRESS>`

Context:
```text
hold SSH_CONNECTION='<IP_ADDRESS> 51234 <IP_ADDRESS> 22' SSH_CLIENT='<IP_ADDRESS> 51234 22'
```

Explanation: Literal IP in remote/session/host test setup; IP heuristic does not distinguish synthetic transport fixtures from sensitive deployment addresses.

Disposition: gate still blocks.

## Occurrence 65: tests/fm-remote-herdr-guard.test.sh:221

Category: ip_address

Exact value: `<IP_ADDRESS>`

Context:
```text
hold SSH_CONNECTION='<IP_ADDRESS> 51234 <IP_ADDRESS> 22' SSH_CLIENT='<IP_ADDRESS> 51234 22'
```

Explanation: Literal IP in remote/session/host test setup; IP heuristic does not distinguish synthetic transport fixtures from sensitive deployment addresses.

Disposition: gate still blocks.

## Occurrence 66: tests/fm-remote-herdr-guard.test.sh:221

Category: ip_address

Exact value: `<IP_ADDRESS>`

Context:
```text
hold SSH_CONNECTION='<IP_ADDRESS> 51234 <IP_ADDRESS> 22' SSH_CLIENT='<IP_ADDRESS> 51234 22'
```

Explanation: Literal IP in remote/session/host test setup; IP heuristic does not distinguish synthetic transport fixtures from sensitive deployment addresses.

Disposition: gate still blocks.

## Occurrence 67: tests/fm-remote-herdr-guard.test.sh:221

Category: ip_address

Exact value: `<IP_ADDRESS>`

Context:
```text
hold SSH_CONNECTION='<IP_ADDRESS> 51234 <IP_ADDRESS> 22' SSH_CLIENT='<IP_ADDRESS> 51234 22'
```

Explanation: Literal IP in remote/session/host test setup; IP heuristic does not distinguish synthetic transport fixtures from sensitive deployment addresses.

Disposition: gate still blocks.

## Occurrence 68: tests/fm-remote-secondmate-lifecycle-e2e.test.sh:724

Category: email

Exact value: <EMAIL>`

Context:
```text
forge_project gitlab-app 'ssh:<EMAIL>:2222/group/subgroup/gitlab-app.git'
```

Explanation: Controlled remote URL/security/project-origin test literal; email heuristic matches SSH identity, userinfo or hostile-URL example. Not evidence of a real external session.

Disposition: gate still blocks.

## Occurrence 69: tests/fm-remote-secondmate-lifecycle-e2e.test.sh:725

Category: email

Exact value: <EMAIL>`

Context:
```text
forge_project scp-app <EMAIL>:group/scp-app.git'
```

Explanation: Controlled remote URL/security/project-origin test literal; email heuristic matches SSH identity, userinfo or hostile-URL example. Not evidence of a real external session.

Disposition: gate still blocks.

## Occurrence 70: tests/fm-remote-secondmate-lifecycle-e2e.test.sh:753

Category: email

Exact value: <EMAIL>`

Context:
```text
  'gitlab-app=ssh:<EMAIL>:2222/group/subgroup/gitlab-app.git' \
```

Explanation: Controlled remote URL/security/project-origin test literal; email heuristic matches SSH identity, userinfo or hostile-URL example. Not evidence of a real external session.

Disposition: gate still blocks.

## Occurrence 71: tests/fm-remote-secondmate-lifecycle-e2e.test.sh:754

Category: email

Exact value: <EMAIL>`

Context:
```text
  'scp-app=<EMAIL>:group/scp-app.git' 2>&1) \
```

Explanation: Controlled remote URL/security/project-origin test literal; email heuristic matches SSH identity, userinfo or hostile-URL example. Not evidence of a real external session.

Disposition: gate still blocks.

## Occurrence 72: tests/fm-remote-secondmate-lifecycle-e2e.test.sh:776

Category: email

Exact value: <EMAIL>`

Context:
```text
  'served from <EMAIL>:group/scp-app.git' ] \
```

Explanation: Controlled remote URL/security/project-origin test literal; email heuristic matches SSH identity, userinfo or hostile-URL example. Not evidence of a real external session.

Disposition: gate still blocks.

## Occurrence 73: tests/fm-self-repo-role.test.sh:239

Category: email

Exact value: <EMAIL>`

Context:
```text
    git@github.com:kunchenguid/firstmate.git/; do
```

Explanation: Controlled remote URL/security/project-origin test literal; email heuristic matches SSH identity, userinfo or hostile-URL example. Not evidence of a real external session.

Disposition: gate still blocks.

## Occurrence 74: tests/fm-sessionstart-hook-live-e2e.test.sh:432

Category: credential

Exact value: `<CREDENTIAL>`

Context:
```text
    apiKey: "<CREDENTIAL>",
```

Explanation: apiKey property in controlled local test provider/model fixture. Credential-assignment heuristic matches the literal even though the test uses a dummy key. No live credential verified.

Disposition: gate still blocks.

## Occurrence 75: tests/fm-spawn-dispatch-profile.test.sh:579

Category: email

Exact value: <EMAIL>`

Context:
```text
    "$id" "$PROJ_DIR" "cd . && git commit -q --allow-empty --trailer 'Co-authored-by: Cursor <cursoragent@cursor.com>' -m 'fix: chained raw launch'")
```

Explanation: Bot/human trailer identity literal used by stripping logic or regression assertions. Email heuristic matches supported identity example; not mailbox content or a credential.

Disposition: gate still blocks.

## Occurrence 76: tests/fm-spawn-dispatch-profile.test.sh:591

Category: email

Exact value: <EMAIL>`

Context:
```text
  assert_not_contains "$body" "cursoragent@cursor.com" "the AI trailer reached a commit made after the first step of a chained raw launch"
```

Explanation: Bot/human trailer identity literal used by stripping logic or regression assertions. Email heuristic matches supported identity example; not mailbox content or a credential.

Disposition: gate still blocks.

## Occurrence 77: tests/fm-spawn-dispatch-profile.test.sh:1541

Category: ip_address

Exact value: `<IP_ADDRESS>`

Context:
```text
  printf '%s\n' '<IP_ADDRESS>' > "$HOME_DIR/config/lavish-axi-host"
```

Explanation: Literal IP in remote/session/host test setup; IP heuristic does not distinguish synthetic transport fixtures from sensitive deployment addresses.

Disposition: gate still blocks.

## Occurrence 78: tests/fm-spawn-dispatch-profile.test.sh:1546

Category: ip_address

Exact value: `<IP_ADDRESS>`

Context:
```text
  assert_contains "$launch" "export LAVISH_AXI_HOST='<IP_ADDRESS>';" \
```

Explanation: Literal IP in remote/session/host test setup; IP heuristic does not distinguish synthetic transport fixtures from sensitive deployment addresses.

Disposition: gate still blocks.

## Occurrence 79: tests/fm-subagent-pretool-check.test.sh:185

Category: email

Exact value: `fixture@example.test`

Context:
```text
  git -C "$PRIMARY" config user.email fixture@example.test
```

Explanation: Explicit fixture git user.email in a temporary test repository; not an inspected user credential.

Disposition: gate still blocks.

## Occurrence 80: tests/fm-task-delivery.test.sh:984

Category: email

Exact value: <EMAIL>`

Context:
```text
    printf '@AGENTS.md\n' > "$proj/CLAUDE.md"
```

Explanation: Claude import-pointer syntax misidentified as an email; repository protocol text rather than a contact address.

Disposition: gate still blocks.

## Occurrence 81: tests/fm-task-delivery.test.sh:1008

Category: email

Exact value: <EMAIL>`

Context:
```text
      [ "$(cat "$proj/CLAUDE.md")" = '@AGENTS.md' ] || fail "spawn changed the project import"
```

Explanation: Claude import-pointer syntax misidentified as an email; repository protocol text rather than a contact address.

Disposition: gate still blocks.

## Occurrence 82: tests/fm-worker-account-live-e2e.test.sh:42

Category: provider_token

Exact value: `sk-ant-fm-live-synthetic`

Context:
```text
  printf '{"apiKeyHelper":"echo sk-ant-fm-live-synthetic"}\n' > "$helper/settings.json"
```

Explanation: Literal fake provider tokens in account-precedence fixtures; matching provider-token shape, not evidence of a live credential. Source tests set local fake values and assert selection/refusal.

Disposition: gate still blocks.

## Occurrence 83: tests/fm-worker-account-live-e2e.test.sh:44

Category: provider_token

Exact value: `sk-ant-fm-live-synthetic`

Context:
```text
  env -i HOME="$HOME" PATH="$PATH" CLAUDE_CONFIG_DIR="$empty" ANTHROPIC_API_KEY=sk-ant-fm-live-synthetic \
```

Explanation: Literal fake provider tokens in account-precedence fixtures; matching provider-token shape, not evidence of a live credential. Source tests set local fake values and assert selection/refusal.

Disposition: gate still blocks.

## Occurrence 84: tests/fm-worker-account-live-e2e.test.sh:47

Category: provider_token

Exact value: `sk-ant-fm-live-synthetic`

Context:
```text
  if ANTHROPIC_API_KEY=sk-ant-fm-live-synthetic fm_worker_account_check claude "$empty" "$empty" claude 2>/dev/null; then
```

Explanation: Literal fake provider tokens in account-precedence fixtures; matching provider-token shape, not evidence of a live credential. Source tests set local fake values and assert selection/refusal.

Disposition: gate still blocks.

