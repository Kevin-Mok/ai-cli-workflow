# Installed v1.84 Codex model boundary

The worker is explicitly sol/medium (current turn_context). Machine Codex default is gpt-6.1-sol/xhigh. Native validation has not launched. No configuration or daemon changes performed.

Authoritative evidence: installed `go version -m` identifies no-mistakes modulev1.84.0, build commit4822244. Installed `axi run --help` restricts --model/--effort to immutable Pi-only profiles. Read-only exact-tag sources fetched via gh-axi api, retained as nm184-*.txt.

No task/repo/run-scoped Codex model pin is supported in that version:

- internal/config/config.go RepoConfig has no agent_config/agent_args_override; merge assigns AgentConfig, AgentArgsOverride and ReviewAgents directly from global configuration (lines3168–3170). RepositoryOverride exposes commit/PR only, not model/effort.
- internal/config/config_agent_config_test.go TestRepoConfigCannotSetAgentConfig (lines202–218) proves a repo agent_config is ignored: only global profile persists into resolved configuration.
- internal/agentcfg/agentcfg.go lines17–20 establishes raw agent_args_override wins over model/effort profile. Lines257–261 map Codex profile to -m MODEL and -c model_reasoning_effort="EFFORT". internal/agent/agent.go lines1313–1322 combines those args for all native invocations. Review-role overrides must be absent or explicitly Codex/sol/medium too.
- Project-local .codex config is not reliable for this requirement: gate adapters can suppress project settings and run in separate worktrees. Do not introduce one as a guessed pin.

Supported owner alternatives (NOT executed):

1. Firstmate configuration owner sets only the supported global no-mistakes profile in /home/kevin/.no-mistakes/config.yaml:

    agent: codex
    agent_config:
      codex:
        model: gpt-6.1-sol
        effort: medium

   Preserve all existing content. Confirm no conflicting raw agent_args_override.codex model/effort flags and no mixed review_agents profiles; raw flags otherwise outrank this profile. This overrides ~/.codex/config.toml xhigh via explicit native invocation args, without changing Codex global defaults. Owner must approve/manage scope to other lanes and verify actual fresh phase argv/turn_context. Installed run startup loads config for a new run; no daemon restart/update needed (existing run behavior is not a worker-authorized experiment).
2. Owner can instead pin Codex native raw flags via global agent_args_override.codex: [-m, gpt-6.1-sol, -c, 'model_reasoning_effort="medium"']; this is also global, with precedence over agent_config. Prefer the typed profile above.
3. NM_HOME relocates the entire no-mistakes config/database/socket/daemon root, not just a run override. A task-private NM_HOME would require independently managed registration/runtime/daemon and is NOT authorized for this worker. It is not a harmless task-local config file.

No supported safe scoped alternative found. Firstmate must resolve the owner-managed profile before triggering the worker's full native run. No direct push, pipeline start, daemon operation or config write by this worker.

Exact source references:
https://github.com/kunchenguid/no-mistakes/blob/v1.84.0/internal/config/config.go#L3168
https://github.com/kunchenguid/no-mistakes/blob/v1.84.0/internal/config/config_agent_config_test.go#L202
https://github.com/kunchenguid/no-mistakes/blob/v1.84.0/internal/agentcfg/agentcfg.go#L257
https://github.com/kunchenguid/no-mistakes/blob/v1.84.0/internal/agent/agent.go#L1313
