# Native validation driver startup

Symptom: detached nohup Python driver disappeared without exit receipt or run receipt, leaving only no-mistakes update notice. Impact: no current-branch run created, no review/model invocation, no branch/remote mutations observed. Evidence: drive-001 output/wrapper logs; fresh axi status reports runs_on_current_branch0; daemon status confirms runningpid2570. Earlier branch runs are untouched. Likely harness cleanup of detached shell children; not a daemon failure. No daemon restart/update or old-run re-drive.

Remedy: keep background drive attached to a retained exec session using shell wait; save output/exit receipt through the same Python wrapper. This is a harness transport change only. If startup again cannot create a run, stop under repeat-obstacle rule. Repository implementation untouched; Firstmate owns any requested canonical learning registration.

Resolution: retained drive-002 created run01M75ZQ5614HTKE77MX09Q733S with exact same nonce/generation/submitted773d364 head and intent digest2a6bf0ebdc09c335037584f05ac7fa4a6cbc47ffe61c83830275be0902ffbdf0. Review native argv independently verifies gpt-6.1-sol/medium. No duplicate run or shared daemon change.
