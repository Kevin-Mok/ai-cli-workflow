# Pipeline lint dependency unavailable

The admitted private checkpoint pipeline cannot complete lint because its execution environment lacks ShellCheck 0.11.0.
The run is parked rather than skipped or approved, preserving its pipeline-owned document fix commit.

Symptom: bin/fm-lint.sh exits 1 with "ShellCheck not found; install ShellCheck 0.11.0 with bin/fm-install-shellcheck.sh <destination-directory> and put that directory on PATH."
Evidence: run 01M78R2K4XX6Q044J4AW2EZH38, lint finding lint-1, nm-lint-gate-status.txt and live axi logs --step lint --full.
Daemon health: daemon running pid 2570; current branch run is awaiting_approval, not a socket failure.
Observed caller command lookup found neither shellcheck nor actionlint on PATH.
Impact: no pipeline push, private PR or hosted CI yet; current unpublished pipeline head 875beae328ffeece843fa75a4d82f10b98c5eb88 stays under pipeline custody.
Lookup before any remedy: postmortem_memory.py search "ShellCheck not found fm-lint 0.11.0" returned generic unrelated findings, no applicable verified remedy.
No retry, install/upgrade, global configuration, shared daemon mutation, skip, waiver or manual project edit was attempted.
Next owner: firstmate must resolve the required pinned tool availability within authority, then direct the normal pipeline fix response for lint-1; the implementation worker cannot change the shared daemon environment or unauthorized global paths.
Canonical incident ledger/guidance writes under /home/kevin/linux-config/dot_agents/skills/postmortem-memory/ remain outside this worker's permitted write scope; exact report hash/admission remains with firstmate.
Status: unresolved dependency blocker; no runtime-fix claim.

## Resolution

Firstmate provisioned previously missing checksum-pinned ShellCheck0.11.0 and actionlint1.7.12 using the current pipeline tree installers.
This worker independently ran both version probes under the existing daemon PID2570 PATH; both exited0.
The same-run lint-1 fix response reran unchanged configured lint; it passed and the pipeline pushed875beae328ffeece843fa75a4d82f10b98c5eb88 to the private feature branch.
No lint rules/configuration, daemon, approvals or executable project source changed.
Verification: lint completed with0findings, duration27463ms; PR https://github.com/Kevin-Mok/firstmate/pull/1 opened non-draft and hostedCI is running.
Status: dependency issue resolved; hostedCI result remains pending.
