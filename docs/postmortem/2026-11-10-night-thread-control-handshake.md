# Night thread control handshake timeout

Record the failed control handshake before choosing another supported path to
start the user-requested night run in its existing conversation.

## Symptom and impact

`python3 /tmp/night-start-thread.py` connected through `codex app-server proxy`
but received no initialize response within45seconds and exited1. Proxy stderr
was empty. The script failed before any thread/resume or turn/start request;
no model/mode change or night prompt was sent by this attempt.

## Scope

Target conversation01a1c67d-8532-7bc0-9acf-5d9d6c96c957; requested model
gpt-6.1-sol, medium effort. Preserve pipeline ownership, existing permissions
and scope; never start a second worker or assume a queued prompt was delivered.

## Status

Unresolved transport handshake. Generated protocol types confirmed model,
effort and default collaboration mode fields; transport framing remains unproven.

## Supported fallback verified

Attached the supported CLI to the same thread with explicit model and reasoning
config. Continued without trusting changed hooks. `/status` confirms exact target,
GPT-6.1-Sol, reasoning medium, Collaboration mode Default and existing Workspace
(Approve for me) permissions. No security mode expansion. A native prompt-length
probe then failed before sending because this tool's JS runtime lacks TextEncoder;
use ASCII string length for this ASCII prompt. No prompt was sent by that probe.

Native send after CLI attachment was rejected with -32600: the target already
has an active writer (the attached CLI). No native prompt was accepted. The
exact task prompt was submitted through the existing CLI composer using
bracketed paste and Enter. CLI session54361 accepted it; thread turn
01a1c7d6-3cde-71c2-a56b-46d325fd8f82 contains the user prompt and `night` skill.

The new turn persisted successful wake-drain/read reports, `night/git status`,
`no-mistakes axi status`, and `fm-crew-state` tool results. The running CLI
acknowledged the requested GPT-6.1-Sol/medium/Default settings and night skill,
and reported that offline work has no current human blocker; merge approval is
still reserved for the user. The owner will save the handoff at
`/home/kevin/coding/firstmate/NIGHT_NOTE.md`. Native status still reports
`notLoaded`/`interrupted` while the CLI is live and tools continue to persist;
delivery and execution are established by the CLI turn contents and its
acknowledgment, not by the native top-level status.

## Lookup and learning

Searched `app-server active writer native send rejected attached CLI composer`,
`initialize timeout app-server proxy no response Codex thread`, and
`notLoaded interrupted thread runtime prompt visible CLI turn`. No exact prior
finding covers this transport combination. The foreground listener finding is
about a separate Lavish polling workflow and does not establish prompt delivery
or cross-runtime visibility. No new reusable finding: the observed supported
fallback is to submit once through the verified existing CLI writer, then
confirm delivery from the persisted turn and CLI acknowledgment. Native
top-level `notLoaded` remains an unresolved cross-runtime status discrepancy.

## User takeover and lock release

The user subsequently saw "This conversation is open in another app" and asked
to kill it. The attached CLI session54361 still owned the writer lock. Sent
Ctrl-C to interrupt its active night turn, then Ctrl-C again to close the client.
The second operation returned exit0 and "Shutting down" for the exact target
conversation. No broad process kill, daemon restart, or other worker termination.
The user can now press R to retry; successful app takeover is not yet observed.

The CLI workaround establishes execution but holds ownership while attached.
Handing control back to another app requires closing that writer explicitly;
closing it can interrupt the active turn. Do not claim both an attached CLI run
and immediate write access from a second app.
