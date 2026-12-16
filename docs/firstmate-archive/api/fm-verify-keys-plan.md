# Firstmate key verification tooling and web-search allowance

## Purpose and observable outcome

One command, `fm-verify-keys`, that guards the $5.00 Anthropic prepaid
credit, bootstraps `~/.config/firstmate/keys.env`, and confirms both API
keys are live with Anthropic usage billing the prepaid credit. Standing
rule in `dot_codex/AGENTS.md` plus an OpenCode permission so web search
is always allowed and quality-first.

## Context and scope

- Source of the flow: user-supplied Firstmate conversion doc (fish guard,
  `fm-plan-review` install, smoke tests, prepaid-credit confirmation).
- `~/.local/bin` is chezmoi-managed from `dot_local/bin/`; both tools are
  `executable_` sources. `keys.env` holds secrets and stays outside Git
  and chezmoi (created at runtime, mode 600).
- No commit or push (user's doc: "Do not commit, push, or touch unrelated
  dirty files"). Pre-existing dirty state preserved; edits to shared
  tracked files are append-only.
- Non-goal: the Claude Code stop-hook wiring step — that belongs to the
  user's Claude Code session.
- No public Anthropic endpoint returns a prepaid balance with a standard
  key (verified Dec 2026: SDK issue #1942); a 200 on a billable call is
  the billing proof, since zero balance returns 400
  `credit_balance_too_low`.

## Checklist

- [x] Capture baseline: fish `ANTHROPIC_API_KEY` UNSET; no `keys.env`; no
      `fm-plan-review`; unittest 7/7 OK; sync-vetted-skills 8 pre-existing
      missing/stale (unchanged by this work).
- [x] lean-instructions gate for the AGENTS.md rule: measured 263 B /
      65.75 tokens, value 4, uniqueness 2, score 15.21 → PASS recorded
      before adding in `docs/skill-admissions-web-search-rule.md`
      (satellite file; main ledger is 12 B under its 20000 B test cap).
- [x] Add the caveman response-style + 3-command-proof rule (211 B /
      52.75 tokens, score 18.96, PASS in
      `docs/skill-admissions-caveman-response-rule.md`; satisfies the
      denied caveman skill's would_change condition).
- [x] Sync `~/.codex/AGENTS.md` from the canonical source so Codex,
      Claude Code (via `~/.claude/CLAUDE.md` include) and OpenCode (via
      repo shims) all read the same rules — "across all harnesses".
- [x] Add the web-search rule to `dot_codex/AGENTS.md` (one bullet).
- [x] Add `websearch` allow permission to `dot_config/opencode/`
      `opencode.json` (repo + live identical, hot-reloaded by OpenCode).
- [x] Install `dot_local/bin/executable_fm-plan-review` (verbatim from the
      user's doc) and `executable_fm-verify-keys` (guard, bootstrap,
      smoke, billing probe; emojis, `--plain`, `--details`, heartbeat
      progress to stderr; masked keys only).
- [x] Append the smoke-test group to `docs/smoke-tests.md`.
- [x] Apply scoped targets via `chezmoi apply` (full `rf` deferred: the
      tree has unrelated MM drift; refresh-config would import it).

## Verification evidence

- `python3 -m unittest discover -s tests -p test_skill_admissions.py` →
  7 tests OK before and after the rule addition; `scripts/
  sync-vetted-skills --check` → 8 missing/stale, identical to baseline.
- `python3 -m py_compile` both scripts → OK; `fm-plan-review --help` OK.
- `chezmoi apply` of `~/.local/bin/fm-plan-review`,
  `~/.local/bin/fm-verify-keys`, `~/.config/opencode/opencode.json` →
  APPLY_OK; live opencode.json verified to contain the allow rule.
  `~/.codex/AGENTS.md` is not chezmoi-managed (manual copy) and was left
  for the user's own sync flow.
- Live `fm-verify-keys` run → fish guard clear, `keys.env` created
  mode 600 with placeholders, exit 2 with paste instructions. After real
  keys were pasted, the first live run exposed a Fable thinking-schema
  400 (`enabled` unsupported; model requires `adaptive` +
  `output_config.effort`); both scripts were fixed, applied, and the
  fresh run passed end-to-end: NEON_OK, FABLE_OK, and billing probe 200
  `req_011ChxPKhpFQLkmQkLRZcTkp` (23 input + 9 output tokens billed —
  prepaid-credit billing proof). Exit 0. Incident recorded in
  `docs/postmortem/2026-12-12-fm-verify-fable-thinking-schema.md`.

## Risks and review notes

- Live API verification pending the user pasting real keys; expected cost
  is one tiny Neon call plus two minimal Fable calls (cents at most).
- Billing confirmation boundary: balance numbers are Console-only; the
  script prints request ID + token usage for cross-checking instead of
  inventing amounts.
- Provider quality: OpenCode's selectable engines are exa/firecrawl/
  parallel/tavily/tinyfish/claude-agent; no Google option. `claude-agent`
  rides the existing Claude Pro plan (needs `/claude-agent` connect);
  Exa/Tavily need one pasted API key env var. Not configured blindly to
  avoid breaking the working default.
- Rollback: delete the two `dot_local/bin/executable_*` sources and
  applied targets, remove the AGENTS.md bullet, permissions block, smoke
  section, this plan, and the satellite PASS record.
