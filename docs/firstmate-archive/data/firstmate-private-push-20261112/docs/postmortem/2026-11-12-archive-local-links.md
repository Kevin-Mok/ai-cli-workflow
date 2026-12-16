# Archive local-link validation

The first group-2 audience check rejected absolute filesystem Markdown links in the copied workflow guide.
No commit or push occurred for that candidate; its privacy check separately passed with zero findings.
Lookup before remedy: postmortem_memory.py search "fm-doc-audience-check absolute local link" returned generic unrelated environment/index findings; no applicable remedy established.
Cause: the document consumer disallows absolute local links; ordinary paths themselves remain permitted reference text.
Remedy: retain every external attachment path as code text and reserve clickable links for maintained repository files.
Status: resolved for the documentation boundary; fresh audience check passed (137 surfaces, 782 local links).
Canonical learning writes are outside this worker's authorized paths; ledger/guidance update remains with firstmate, without installed-copy edits.

## Additional final-check invocation failure

A redundant final check used `privacy-gate check --repo <worktree> --tree HEAD --plain` instead of an immutable hexadecimal tree OID.
It returned `Privacy gate ERROR: inspection incomplete; operation refused`.
This invocation error does not invalidate the earlier exact `git write-tree` candidate PASS results, but is not a passing final recheck.
No retry, scanner/rule/approval change or publication followed; the separate exact pinned-upstream check returned the established 40-group/114-record block.
The likely cause is the symbolic revision argument; this remains an invocation diagnosis, not a verified scanner fix.
No source remediation is needed or attempted; the next owner must use an actual tree OID if another check is authorized.
Canonical ledger/guidance writes remain outside the worker's authorized paths and are outstanding with firstmate.

## Authorized checkpoint continuation

Firstmate authorized an actual-OID final check on the admitted old-baseline checkpoint.
Resolved tree 7a454c6b9bcd07bbd214eb22538385939588426a passed the unchanged installed CLI with zero findings before and after commit 3bf45db800c892359639ddcb30080026517c1ae6.
This corrects the earlier symbolic-revision invocation; no scanner code, approval or hook changed.
The incoming upstream admission remains unresolved and was not retried or bypassed.

## Pipeline inspection notes

A help-only probe of an unavailable `no-mistakes config` subcommand returned unknown-command; no runtime/configuration mutation occurred.
The advertised root help and existing read-only config supplied the native Codex selection instead; doctor and actual run-owned argv independently confirmed the relevant settings.
Expected absent scratch/drive-record paths observed during inspection were not treated as pipeline failures.
