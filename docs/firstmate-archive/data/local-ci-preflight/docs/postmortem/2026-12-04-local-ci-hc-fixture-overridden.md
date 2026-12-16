# Local CI overrides the Herdr terminal test fixture

The affected Linux check for `ff25ec48` recorded a backend test failure when an inherited Herdr executable override bypassed the test's fixture. The suite continues, but this run cannot produce a passing receipt.

- Evidence. `runs/ff25ec48844e63189bb18f15e9581d4fa9705c8e.2PCYZpbs/workflow.log` records `tests/fm-backend.test.sh` exit 1 after 300711 ms. Its failing assertion was `fm_backend_detect should detect an app-projected terminal with signal app-terminal`.
- Mechanism. The local affected wrapper exports `FM_HC_BIN` for cases that need a real herdr-core. The backend resolver gives that environment pin priority over `PATH`. The failing test provides its fake `herdr-core` on `PATH` and clears socket and terminal settings, while inheriting the binary pin.
- Lookup. Searched `fm-backend app-projected terminal app-terminal detects docker backend pid ancestry`. The matched Compose, tmux, Buildx, and fleet-lock findings describe other mechanisms and did not provide a remedy for this case.
- Controlled reproduction. Sourced the exact candidate backend with a disposable listening Unix socket and a PATH stub returning a labeled terminal. With an explicit `FM_HC_BIN` stub returning a failed `get`, the app-terminal assertion failed. Removing only the pin selected the PATH fixture and returned `hc` with signal `app-terminal`.
- Next step. Scope the real binary pin to its integration tests, or have the fake backend test own its binary choice. Keep the real and fixture coverage separately verifiable. No implementation change or full-suite rerun was made in this investigation.

## Resolution

The installed optional affected runner now exposes its pinned herdr-core on PATH and does not export a global FM_HC_BIN. Integration fixtures can pin the real binary themselves. The provisioning regression failed before the change and passed afterward. A source-only archive could not run the backend regression because it needs a main ref. An offline v8 rerun with a Git bundle preserving the exact candidate and base passed the complete backend test, including app-terminal detection. The original full run was already underway with the former helper and is measured separately. No comprehensive rerun with the repaired helper was started.
