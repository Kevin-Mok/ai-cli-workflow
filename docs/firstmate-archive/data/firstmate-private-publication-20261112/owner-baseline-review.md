# Exact existing-baseline privacy review

Review these existing tracked values before any initial private publication to Kevin-Mok/firstmate. These records are already in the public source tree, but the unchanged gate blocks them. Private visibility does not waive the check. No new dirty-file values or future changed bytes are covered.

Primary HEAD: 138cf11a0d56403e2b20dfbfa5fc1a58b37e92b2
Records: 84; file/category groups: 25; distinct files: 23

| # | File / lines | Category | Exact matched values | Why flagged |
|---|---|---|---|---|
| 1 | [SKILL.md](/home/kevin/coding/firstmate/.agents/skills/updatefirstmate/SKILL.md:58)<br>58 | email | <code><EMAIL></code> | Import syntax mistaken for email. |
| 2 | [ci.yml](/home/kevin/coding/firstmate/.github/workflows/ci.yml:521)<br>521 | email | <code>&#x27;@AGENTS.md</code> | Import syntax mistaken for email. |
| 3 | [CONTRIBUTING.md](/home/kevin/coding/firstmate/CONTRIBUTING.md:19)<br>19, 21, 59 | email | <code><EMAIL></code><br><code><EMAIL></code><br><code><EMAIL></code> | Git SSH URLs/import syntax. |
| 4 | [fm-git-strip-ai-trailers.sh](/home/kevin/coding/firstmate/bin/fm-git-strip-ai-trailers.sh:117)<br>117 | email | <code>noreply@anthropic.com</code><br><code>noreply@openai.com</code><br><code>copilot@github.com</code> | Public bot identities used for trailer removal. |
| 5 | [fm-calm-pi-extension.test.sh](/home/kevin/coding/firstmate/tests/fm-calm-pi-extension.test.sh:2209)<br>2209, 2579, 2796, 4116 | credential | <code>test-only</code> | Dummy API key in tests. |
| 6 | [fm-calm-pi-queue-retention-live-e2e.test.sh](/home/kevin/coding/firstmate/tests/fm-calm-pi-queue-retention-live-e2e.test.sh:90)<br>90 | credential | <code>test-only</code> | Dummy API key in tests. |
| 7 | [fm-forge-detect.test.sh](/home/kevin/coding/firstmate/tests/fm-forge-detect.test.sh:23)<br>23, 48, 53, 59, 72 | email | <code><EMAIL></code><br><code><EMAIL></code><br><code><EMAIL></code><br><code><EMAIL></code> | SSH/forge URL test cases. |
| 8 | [fm-git-strip-ai-trailers.test.sh](/home/kevin/coding/firstmate/tests/fm-git-strip-ai-trailers.test.sh:41)<br>41, 45, 60, 76, 77, 78, 80, 81, 82, 106, 108, 121, 123, 147, 174, 211, 247, 342, 375, 381, 388, 436 | email | <code>cursoragent@cursor.com</code><br><code>noreply@anthropic.com</code><br><code><EMAIL></code><br><code><EMAIL></code> | Bot/example coauthor trailer tests. |
| 9 | [fm-mail.test.sh](/home/kevin/coding/firstmate/tests/fm-mail.test.sh:1324)<br>1324, 1351, 1362, 1695, 1808, 1834 | email | <code><EMAIL></code><br><code><EMAIL></code> | Mock IMAP sender test data. |
| 10 | [fm-pi-branch-live-e2e.test.sh](/home/kevin/coding/firstmate/tests/fm-pi-branch-live-e2e.test.sh:277)<br>277, 447, 535, 813 | credential | <code>fm-live-placeholder</code> | Placeholder API key test data. |
| 11 | [fm-pr-check-security.test.sh](/home/kevin/coding/firstmate/tests/fm-pr-check-security.test.sh:333)<br>333, 364, 381, 382 | email | <code><EMAIL></code><br><code><EMAIL></code><br><code><EMAIL></code><br><code><EMAIL></code> | Credentialed URL rejection tests. |
| 12 | [fm-procevent.test.sh](/home/kevin/coding/firstmate/tests/fm-procevent.test.sh:2967)<br>2967 | ip_address | <code><IP_ADDRESS></code> | Hardcoded host in existing Lavish fixture. |
| 13 | [fm-project-origin.test.sh](/home/kevin/coding/firstmate/tests/fm-project-origin.test.sh:38)<br>38, 42, 43, 51 | email | <code><EMAIL></code><br><code><EMAIL></code><br><code>&#x27;<EMAIL></code><br><code>&#x27;<EMAIL></code> | SSH/credentialed URL test cases. |
| 14 | [fm-project-origin.test.sh](/home/kevin/coding/firstmate/tests/fm-project-origin.test.sh:46)<br>46 | ip_address | <code><IP_ADDRESS></code> | Private-network host in accepted-origin fixture. |
| 15 | [fm-public-followup.test.sh](/home/kevin/coding/firstmate/tests/fm-public-followup.test.sh:3568)<br>3568 | email | <code><EMAIL></code> | URL userinfo rejection test. |
| 16 | [fm-remote-doctor.test.sh](/home/kevin/coding/firstmate/tests/fm-remote-doctor.test.sh:61)<br>61 | ip_address | <code><IP_ADDRESS></code><br><code><IP_ADDRESS></code> | Fabricated SSH environment test data. |
| 17 | [fm-remote-herdr-guard.test.sh](/home/kevin/coding/firstmate/tests/fm-remote-herdr-guard.test.sh:221)<br>221 | ip_address | <code><IP_ADDRESS></code><br><code><IP_ADDRESS></code> | Fabricated SSH environment test data. |
| 18 | [fm-remote-secondmate-lifecycle-e2e.test.sh](/home/kevin/coding/firstmate/tests/fm-remote-secondmate-lifecycle-e2e.test.sh:724)<br>724, 725, 753, 754, 776 | email | <code><EMAIL></code><br><code>&#x27;<EMAIL></code><br><code><EMAIL></code> | SSH URL clone-routing tests. |
| 19 | [fm-self-repo-role.test.sh](/home/kevin/coding/firstmate/tests/fm-self-repo-role.test.sh:239)<br>239 | email | <code><EMAIL></code> | Git SSH URL example. |
| 20 | [fm-sessionstart-hook-live-e2e.test.sh](/home/kevin/coding/firstmate/tests/fm-sessionstart-hook-live-e2e.test.sh:432)<br>432 | credential | <code>offline-test-only</code> | Offline dummy API key. |
| 21 | [fm-spawn-dispatch-profile.test.sh](/home/kevin/coding/firstmate/tests/fm-spawn-dispatch-profile.test.sh:579)<br>579, 591 | email | <code>cursoragent@cursor.com</code> | Bot coauthor trailer removal tests. |
| 22 | [fm-spawn-dispatch-profile.test.sh](/home/kevin/coding/firstmate/tests/fm-spawn-dispatch-profile.test.sh:1541)<br>1541, 1546 | ip_address | <code><IP_ADDRESS></code> | Hardcoded Lavish host/expected export fixture. |
| 23 | [fm-subagent-pretool-check.test.sh](/home/kevin/coding/firstmate/tests/fm-subagent-pretool-check.test.sh:185)<br>185 | email | <code>fixture@example.test</code> | Explicit example.test Git identity fixture. |
| 24 | [fm-task-delivery.test.sh](/home/kevin/coding/firstmate/tests/fm-task-delivery.test.sh:984)<br>984, 1008 | email | <code>&#x27;@AGENTS.md</code> | Import syntax mistaken for email. |
| 25 | [fm-worker-account-live-e2e.test.sh](/home/kevin/coding/firstmate/tests/fm-worker-account-live-e2e.test.sh:42)<br>42, 44, 47 | provider_token | <code>sk-ant-fm-live-synthetic</code> | Explicitly synthetic account-detection key. |

## Admission scope

A proposed owner approval would authorize only these exact path + content-SHA256 + category bindings for this initial private publication, plus a separate local-only change to /home/kevin/linux-config/scripts/privacy_gate_approvals.json through its supported audited route. No scanner/rule/hook weakening, globs, value-only waivers, future file changes, authored-doc personal data, new upstream contribution, or linux-config push. Existing PR1 approval6938a1e stays local. No such permission has yet been given.

All84 raw records/contexts are preserved in primary-baseline-gate.stdout. Full exact content bindings are owner-baseline-bindings.json. New dirty groups must independently pass the unchanged gate and retain private/generated exclusions.
