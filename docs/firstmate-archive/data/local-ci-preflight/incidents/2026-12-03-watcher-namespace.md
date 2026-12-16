# Stop hook lost the foreground watcher

The stop hook reports 13 in-flight records and a fresh heartbeat, but it cannot
confirm a live watcher holding the lock. Running the checkpoint in the normal
tool sandbox wrote its namespace-local PID to the lock. Independent command
sandboxes cannot see that process under the recorded PID. One checkpoint then
exited after the singleton lock disappeared while the state directory remained.

Prior zombie-lock guidance applies to dead-process detection. This checkpoint
has a separate PID visibility issue. Retain the strict PID check and retry the
same bounded foreground action in the host process namespace. Verify the
recorded PID and its identity from a second host command.

The regular 180-second checkpoint was started in the host process namespace.
A separate host command ran the stop hook’s actual watcher health predicate
and it returned success for PID 2533164. The current checkpoint is bounded.
