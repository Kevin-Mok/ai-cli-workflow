# Check OpenVFX before creating assets

Extend the existing global sourcing rule and identify Brightwick candidates. Leave game files and unrelated dirty changes untouched. A listing does not prove in-game fit.

- [x] Confirm OpenVFX absent and check the catalog against existing props.
- [x] Update the rule, exact assertion and admission records.
- [x] Compare admission checks against baseline and verify the installed policy.

## Review

Revert the scoped commit and refresh to roll back. Preserve Quixel and open-source checks.

The [camp pack](https://openvfx.ai/assets/cozy-camping-and-garden-cafe-props/) lists CC0. Curl and glTF accessors confirm 826 triangles for the hurricane lantern, 504 for the festoon poles and 104 for the tent. Try the lantern first while retaining the mine lamp draw range. Keep the tent and existing sleeping interaction. No in-game import tested.

The exact assertion failed before the edit. Run python3 -m unittest discover -s tests -p test_skill_admissions.py (7 passed). Under scripts/, trigger-eval --check passed at 87/96. trim-benchmark --check returned 1 despite reducing rule size by eight bytes. Baseline already exceeded budgets. sync-vetted-skills --check still reports 25 stale or missing entries. Scoped refresh succeeded and the live Codex rule includes both links. The postmortem checker remains blocked by an unrelated missing backup reference anchor even against the staged ledger. Compare the report SHA-256 directly.
