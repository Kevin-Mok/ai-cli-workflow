# no-mistakes v1.84.0 Codex-selection evidence

Applies to installed binary built from `github.com/kunchenguid/no-mistakes` v1.84.0, commit `4822244e763fd4c3d7f48be6433f92df10bb5b33` (build metadata reported by task owner). Primary sources are pinned to that tag.

## Result

A feature-branch `.no-mistakes.yaml` cannot select Codex for this run under the default trust policy. The repo schema supports `agent: codex`, but daemon config resolution takes `agent` only from the trusted default-branch copy unless `allow_repo_commands: true` is already enabled in that trusted copy. A branch cannot enable the exception itself. The task owner reports no local config and global `agent: auto`; therefore the branch-local file alone cannot prevent Claude fallback. Parent should not launch the pipeline until an authorized machine-level Codex-only selection is resolved.

## Source details

- [`repo-config.md`, lines 5–15](https://github.com/kunchenguid/no-mistakes/blob/v1.84.0/docs/src/content/docs/reference/repo-config.md#L5-L15): `commands` and `agent` are read from the trusted default branch; `allow_repo_commands: true` is read only from that same trusted copy.
- [`repo-config.md`, lines 112–123](https://github.com/kunchenguid/no-mistakes/blob/v1.84.0/docs/src/content/docs/reference/repo-config.md#L112-L123): repo `agent` accepts a string or list and otherwise inherits global selection.
- [`config.go`, lines 275–291](https://github.com/kunchenguid/no-mistakes/blob/v1.84.0/internal/config/config.go#L275-L291): `RepoConfig` has `Agent` and `AllowRepoCommands`, but no `AgentConfig`/`ReviewAgents`. The opt-in is trusted-default-branch-only.
- [`config.go`, lines 508–553](https://github.com/kunchenguid/no-mistakes/blob/v1.84.0/internal/config/config.go#L508-L553): `repoConfigRaw` enumerates accepted YAML fields and confirms no repo-level `agent_config` or `review_agents`.
- [`config.go`, lines 2294–2319](https://github.com/kunchenguid/no-mistakes/blob/v1.84.0/internal/config/config.go#L2294-L2319): `LoadRepo` reads `.no-mistakes.yaml`; `LoadRepoFromBytes` is the trusted-ref entry point.
- [`config.go`, lines 2475–2593](https://github.com/kunchenguid/no-mistakes/blob/v1.84.0/internal/config/config.go#L2475-L2593): `EffectiveRepoConfig` makes pushed config effective only under trusted `allowRepoCommands`; otherwise it sources `Agent`/`Agents` from trusted config or empties them, inheriting global config.
- [`config.go`, lines 2913–2935](https://github.com/kunchenguid/no-mistakes/blob/v1.84.0/internal/config/config.go#L2913-L2935): `Merge`/`merge` combines configs; comments specify a non-empty repo agent overrides global after trusted repo config has been resolved.
- [`config.go`, lines 134–156](https://github.com/kunchenguid/no-mistakes/blob/v1.84.0/internal/config/config.go#L134-L156): global `GlobalConfig` defines `AgentConfig` (`agent_config`) and `ReviewAgents` (`review_agents`) as explicitly global-only.
- [`global-config.md`, lines 116–142](https://github.com/kunchenguid/no-mistakes/blob/v1.84.0/docs/src/content/docs/reference/global-config.md#L116-L142): global `agent` accepts a string/list; default `auto` probes in Claude-first order; to guarantee Codex, use the single scalar `agent: codex`, not `auto` or a mixed fallback list.
- [`global-config.md`, lines 305–328](https://github.com/kunchenguid/no-mistakes/blob/v1.84.0/docs/src/content/docs/reference/global-config.md#L305-L328): all review roles (`reviewer`, `fixer`, optional `reviewer_after_round`, `fixer_after_round`) are global-only; omitted roles inherit the main agent. To guarantee all roles remain Codex, make sure none of these configured roles select another harness.
- [`global-config.md`, lines 260–289](https://github.com/kunchenguid/no-mistakes/blob/v1.84.0/docs/src/content/docs/reference/global-config.md#L260-L289): `--model`/`--effort` pins are explicitly Pi-only, require Pi-only effective agent selection, and apply across every duty. They cannot serve as a Codex selector.

## Doctor behavior

[`doctor.go`, lines 103–123](https://github.com/kunchenguid/no-mistakes/blob/v1.84.0/internal/cli/doctor.go#L103-L123) checks agent executables via `exec.LookPath`. Lines 129–143 load global config, merge it with an empty repo config and call `ResolveAgent(..., exec.LookPath)`; “is runnable” means path resolution, not process launch/authentication. The doctor does run `git --version` at lines 46–58; this does not apply to agent binaries. It may check configured forge profiles at lines 157 onward. The owner already observed doctor resolving Claude before detecting the inherited auto selection; source indicates that agent check did not execute Claude.

## Non-model verification

After an authorized Codex-only configuration is in effect, `no-mistakes doctor` is the supported non-model check: inspect `gate validation codex is runnable` and verify no Claude selection is reported. It checks PATH/config resolution only, not Codex auth or model availability. Do not interpret it as a model/provider smoke test.
