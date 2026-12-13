# ChatGPT Linux Desktop Updater

Add a script that refreshes package metadata and upgrades the installed ChatGPT
desktop app using the distribution's package manager.

## Current Context and Scope

Ubuntu 24.04 has the official `chatgpt` package installed. The cached APT
policy lists installed version `26.831.21537` and the OpenAI repository candidate
`26.1120.41243`. The existing installer establishes the Ubuntu, Debian, and
Fedora scope. This change adds a separate repo-root script and shell test, plus
entries in the README and terminal smoke checklist. Preserve all existing
working-tree changes, including those in the two documentation files.

## Decisions

- Use the [official upgrade workflow](https://learn.chatgpt.com/docs/linux/linux-app#update-the-app).
  Use `apt-get` for Ubuntu and Debian scripts and `dnf` for Fedora.
- Keep package-manager progress, prompts, and failures visible. Upgrade only the
  named app and let the package manager resolve its dependencies.
- Keep the scope to distributions with an app-specific upgrade command. Arch
  updates require a full system upgrade.
- Deliver the updater without changing system package state during development.

## Checklist

- [x] Confirm package identity, current candidate, and upstream upgrade commands.
- [x] Run the contract test against the missing updater and observe RED.
- [x] Implement the updater and document usage.
- [x] Verify command routing, failure handling, and help before handoff.
- [x] Apply the exact updater target with chezmoi on this desktop.

## Risks and Rollback

Package metadata can change before execution. Review the proposed transaction
at the package manager's confirmation prompt. Removing the repo script
reverts the addition. A previously applied system upgrade is a separate
package-manager operation.

## Exact Verification

- Run `bash tests/test_update_chatgpt_linux.sh` before and after implementation.
- Run `bash tests/test_install_chatgpt_linux.sh` for installer regression coverage.
- Run `bash -n scripts/executable_update-chatgpt-linux` and check the scoped diff.
- Run the updater with `--help` and inspect APT's real package policy and
  upgrade simulation. For manual verification, run the updater, approve the
  package transaction, and relaunch ChatGPT.

## Progress and Review Notes

- Initial package policy showed an upgrade candidate from the OpenAI repository.
- RED exited 1 because the updater was missing. The updater contract and
  existing installer regression both passed after implementation. ShellCheck,
  Bash syntax, and the scoped diff check passed.
- APT simulation proposed upgrading only `chatgpt`, from `26.831.21537` to
  `26.1120.41243`. The live transaction and relaunch remain manual checks.
- Exact-target chezmoi apply exited 0. The installed script matches the source
  byte for byte and its plain help ran from startup-free Fish. Broad refresh was
  bypassed to preserve unrelated pending configuration.
- Configured Fish startup emitted sandbox write errors. Startup-free Fish
  verified the entry point independently. See the
  [incident report](../docs/postmortem/2026-11-24-chatgpt-updater-fish-startup.md).
