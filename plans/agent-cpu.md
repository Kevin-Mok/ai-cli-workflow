# Keep the desktop responsive during agent work

Recover the interrupted guard and limit combined agent CPU time to at most
80% of logical CPUs after detection. Leave unrelated configuration untouched.

- [x] Recover pressure evidence and reproduce the invalid single-CPU mask.
- [x] Replace the eight-CPU proposal with floor(0.8 × online CPUs), minimum one.
      Use shared affinity since model admission misses local compilers.
- [x] Install the user service and verify the guard and inherited masks.
- [x] Prepare private resume commands without launching work.

## Verification and review

Run `python3 tests/test_agent_cpu.py` and `python3 tests/test_session_concurrency_limit.py`.
All 11 passed. `agent-cpu --status` reported 9/12 CPUs and zero outside.
Three bars retained full affinity. The optional load check is advisory.
Polling leaves a startup gap. The session launcher sets affinity before exec.
Disable with `systemctl --user disable --now agent-cpu.service` and restart
affected clients from an unrestricted terminal. Preserve unrelated sync edits.
