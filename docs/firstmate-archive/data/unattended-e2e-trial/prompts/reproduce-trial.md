# Reproduce the unattended Firstmate trial

Use this prompt in Cursor to run one fresh trial and assess its evidence without steering the agents.

Open `/home/kevin/coding/chartclutch/.worktrees/drawing-night-pool/.treehouse/firstmate-7bab20/1/firstmate` on branch `fm/unattended-e2e-trial`.
Read `docs/unattended-firstmate-trial.md` and `plans/unattended-firstmate-trial.md`.
Run one fresh `bin/fm-live-lab.sh trial` with `--live`, `gpt-6.1-sol` and medium effort for both roles, and a 1200-second deadline.
This authorizes the one trial's normal Codex account usage and invocation-only trust for the runner-generated paths.
Let the runner create a new root; never reuse, repair, or steer an existing measured run.
Do not change source, models, user configuration, authentication, trust stores, or approval/sandbox policy.
Report its exact exit status, result path, pinned commit, independent oracle cases, received handoff, stopped-process evidence, and selected-config fingerprint equality.
A failure or blocker must remain a non-passing result with retained evidence.
Do not push, merge, tear down unlanded work, or resume drawing-night.
