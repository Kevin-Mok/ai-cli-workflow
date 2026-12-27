# Agent CPU pressure

Desktop unusable with 13 Blood compilers, 115.33 one-minute load on 12 CPUs,
86.88% CPU pressure and 35 GiB available. A compiler descended from Codex.
Lookup "blood parallel session desktop freeze" matched local-blood-parallel-sessions-desktop-freeze.
The OpenCode primary request limit misses concurrent compiler work. Check affinity
and reserve two physical cores for desktop use while investigating spawn controls.

After reboot the user reported 100% CPU and an i3bar crash. The draft
guard survived but its test file was empty. No registered fix matched.
Recover session IDs without relaunching work. Verify a shared CPU ceiling
and check desktop health. The i3bar crash mechanism remains unknown.

## Recovery and evidence

No kernel OOM kill appeared in the preceding boot. CPU contention is supported
by the pre-reboot readings. They cannot establish why i3bar exited.
The draft mask selected six CPUs on this host and failed on one CPU.
It skipped threads pinned entirely outside the pool and had no startup unit.

After a scoped refresh, run `agent-cpu --install` once. The enabled user
service scans named agent trees each second. On this host all 287 detected
threads fit CPUs 3–11. Three i3bars retained CPUs 0–11. A guarded shell
and Python child inherited the same nine CPUs. Four guard tests and seven
request-limit tests passed. Session commands stayed private. No swarm replay.

This is a verified workaround. New unwrapped roots can run before discovery.
Detached processes, unknown clients and explicit affinity resets can escape.
Use `agent-cpu --run COMMAND` for immediate inheritance. On recurrence,
capture pressure, process ancestry and the i3 journal before reboot if possible.

The first ledger check rejected a placeholder home directory. Use the
canonical report path returned by the helper for the reviewed alias.

Delivery review blocked forced temporary-file removal before execution.
Use a scoped temporary directory for the isolated Git index instead.
