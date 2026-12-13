# SSH exposure diagnostic permission limits — 2026-11-01

Read-only inspection of the local host and the live sso shortcut encountered sandbox and sudo limits. Scoped host execution recovered socket visibility and remote inspection; privileged firewall inspection remains unavailable.

## Symptom and impact

- Sandboxed `ss -Mln` reported `Cannot open netlink socket: Operation not permitted`; its header alone was not evidence of no listeners.
- Starting configured Fish to inspect sso triggered blocked fnm multishell, universal-variable and generated-alias writes. The live alias file resolved sso directly without another configured Fish startup.
- Local `sudo -n ufw status verbose` required a password. Remote privilege availability was deliberately probed conditionally and was unavailable too.
- Remote shell startup also printed missing function-directory and wal-sequence warnings; the explicit read-only diagnostic body completed with exit status 0. Startup configuration was not repaired.

## Lookup and applicability

Query: `netlink Operation not permitted fish read-only fnm multishell`.
Read `references/execution-environments.md#ext-sandbox-loopback`. Its scoped execution workaround applies to socket visibility, while it does not grant sudo or fix startup configuration. Missing optional repository paths were discovery outcomes, not application failures.

## Resolution and verification

Approved scoped host execution returned two loopback MPTCP listeners locally and no MPTCP listeners on sso in the inspected default namespaces. Remote read-only SSH inspection completed successfully. Local kernel: Ubuntu 24.04, 6.8.0-147-generic. Remote kernel: Ubuntu 25.04, 6.14.0-37-generic. TCP connects to the remote public address succeeded on 22, 80 and 443; 631 timed out. These checks do not prove universal Internet reachability or absence of namespace-specific listeners, proxies or forwarding.

Status: verified workaround for socket inspection; firewall inspection unresolved. No kernel, firewall, service or shell configuration was changed. Package candidates were read from existing apt caches; indexes were not refreshed. This was exposure triage, not compromise detection or exploit testing.

## Learning and next steps

No new reusable learning: existing scoped sandbox guidance covers the permission workaround; direct alias-file reading avoids unnecessary shell startup side effects. Record this report hash with an explicit no-new-learning decision. Obtain interactive privileged firewall evidence separately. Patch/reboot the local host when a vendor fix is released, and migrate the unsupported remote release to a supported, patched system. Do not infer safety from absence of MPTCP listeners.
