# Archived API-based planner/reviewer and key verifier

These scripts are preserved for reference only. They are **not** part of the
current workflow and no tracked script loads their credentials.

Archived 2026-12-16 when active AI tooling moved fully to flat-rate Claude Code
subscription usage (no per-token API keys):

- `executable_fm-plan-review`: old planner/reviewer that called the Gemini
  Neon API (`GEMINI_API_KEY`, `generativelanguage.googleapis.com`) and the
  Anthropic Fable API (`ANTHROPIC_FABLE_API_KEY`, `api.anthropic.com`).
- `executable_fm-verify-keys`: old key bootstrap/guard that created
  `~/.config/firstmate/keys.env`, probed both APIs, and recorded prepaid
  Anthropic billing.
- `fm-verify-keys-plan.md`: the original plan for that API-key verifier.

The fish `OPENAI_API_KEY` loader from `dot_config/fish/config.fish.tmpl` is also
commented out in both the template and the migration-preserved live config;
uncomment that block (and restore `~/.config/firstmate/keys.env`) to bring the
API-key path back.

Current replacements live at:

- `dot_local/bin/executable_fm-plan-review` (Claude Sonnet medium via
  `claude --model sonnet --effort medium --print`; no API keys).
- `dot_local/bin/executable_fm-verify-keys` (guard against exported
  `ANTHROPIC_API_KEY`; smoke-test the flat-rate `fm-plan-review`).

The machine-local key file `~/.config/firstmate/keys.env` (mode 600, never
tracked) is left untouched so the archived API path can be restored later if
desired. Restore a script by copying it back to `dot_local/bin/` with its
`executable_` name and running `rf`; re-add the documented API-key setup from
`docs/firstmate-archive/api/fm-verify-keys-plan.md`.
