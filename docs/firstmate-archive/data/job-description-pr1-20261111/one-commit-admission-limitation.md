# PR1 exact-tree approval: admission mechanism unavailable

All listed values ARE APPROVED for exactly one PR1 commit at tree d7b819cea1b75708c1b493e8a32a912d11fd869d. The value-review decision is fully resolved by approval-20261112-0054.md plus the earlier two-occurrence approval. No additional value approval is requested.

Fresh verification: branch fm/job-description-pr1-20261111; HEAD13aae6f4ccd3bc009be675ecef050097813db22f; index treed7b819cea1b75708c1b493e8a32a912d11fd869d; unstaged tracked diff empty. No tracked plan/docs were changed, preserving the exact approved tree.

One authorized fresh command:
/home/kevin/linux-config/scripts/executable_privacy-gate check --repo <exact task worktree> --tree d7b819cea1b75708c1b493e8a32a912d11fd869d --details

Observed: BLOCKED23findings, exit1. Exact receipt: privacy-one-commit-approval-check.log and privacy-one-commit-approval-check.exit. No loop/retry followed.

Mechanism limitation:
- Current canonical and installed CLI help expose check/pre-push/install/status/uninstall/sanitize and inspection/sanitation arguments. There is no approve/admit/one-commit receipt option or approval-file input. Installed help is saved as privacy-installed-interface-20261112.txt.
- Canonical privacy_gate.py:96-113 load_approvals reads ONLY HERE/privacy_gate_approvals.json; records bind path_ref/content_sha256/categories/reason, with no per-tree/per-commit receipt or per-run admission input.
- privacy_gate.py:202-218 check removes approved categories ONLY from that central manifest, then keeps other scanner/private-policy checks active. CLI parser:575-596 has no one-commit approval ingress. --tree selects bytes to inspect; --show-values and --details only change diagnostics. --rules selects private policy, not an auditable one-commit approval, and alternate-policy substitution is prohibited.
- Expressing the decision through the available approval mechanism requires changing the central manifest (explicitly forbidden). Skipping hooks, suppressing findings, alternate wrappers/policies, changing scanner/global rules or hand-rolling commit objects are also explicitly prohibited and were not attempted.

Stopped at the expressly requested mechanism boundary. No commit/no-mistakes run/push/PR/CI/PR2. Prior implementation proof (275tests/28files/zero skips; build0; synthetic CLI/PDF) remains previous-run evidence, not a new run in this turn. Exact tree/patch, all approval records and ignored NIGHT_NOTE are preserved. This is an admission-interface limitation, not unanswered value review or a request to broaden approval.
