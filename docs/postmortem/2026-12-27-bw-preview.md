# Brightwick shortcut preview exceeded 30 seconds

The preview was still rendering with chezmoi after 34 seconds. It completed with one conflict. The delay preceded deployment.
Lookup for "fish-alias chezmoi execute-template latency" found local-fish-shortcut-deploy-path. Its deployment instructions apply, but no full refresh caused this delay.
Check the rendered difference and installed expansion. The cause of the slow renderer remains unconfirmed.
The render also differed on two unrelated paths. Apply only the reviewed bw hunk to preserve live values.
Applied only that hunk. Fish syntax and interactive bw expansion passed. No permanent latency fix established.
