# Herdr Pi quit fixture intermittently misses submission

The exact local PR #3 run on `50eb1268` failed one real Herdr test. The affected push remains blocked.

- Log: `../runs/50eb12683b7d27528bba4ae9aaed77aa87c64c22.Hq5Ep9bw/workflow.log`.
- Symptom: `fm-backend-herdr-agent-exit-shell-e2e.test.sh` reports `/quit pane never dropped off agent get` after 49 seconds. The same test blob passed the earlier v6 run on `9150970d`.
- The test sends `/quit` after a native agent-status sample. Related Pi E2E coverage documents that an initial idle sample can precede the ready composer. This is a hypothesis for this failure until a timed repro or terminal capture confirms it.
- Reviewed prior descendant-exit and focused Herdr fixture guidance. The actual native Pi input and lifecycle assertion still need to run.
- Scope: disposable fixtures only, with both real exit paths and the still-live sibling retained. No publication permission while the required local run is red.

The original failed four consecutive runs in the same v6 container. A captured failing viewport showed startup in progress and the exact unsent draft. Waiting for the readiness marker alone still failed on a repeat. The combined type-once and exact-draft submission passed three Docker runs and a real Herdr run with an eight-second initialization delay. The fixture repair is committed as `414d5c8e`, and its affected check is pending.
