# Affected runner environment mismatch

The first complete affected-check attempt on the Debian-based Node 24 image exposed fixture differences before PR #3 could be pushed. This record tracks the shim changes and the checks needed on the final candidate.

- Candidate: `4f4d7a6726b34176722608cf358cf75493c1c89a` against `177b9a7eebf15084e7746e66895442f133eb783c`.
- Evidence: `../runs/4f4d7a6726b34176722608cf358cf75493c1c89a.GqtWFobe/workflow.log`.
- Devin fixture: Debian jq 1.6 rejects the existing `$end` argument. The host jq 1.7 accepts it. Pin jq 1.7.1 from the official release and check its checksum.
- Herdr AFK fixture: real input carries the correct U+2063 bytes, but Bash's capture fixture classifies them as user text without a UTF-8 locale. Under `C`, the shell emits literal backslash-u bytes. Under `C.UTF-8`, it emits `e2 81 a3`. Set `LANG=C.UTF-8` in the image.
- Pi fixture: the browser DOM and synthetic color checks passed. tmux 3.3a omits repeated yellow across adjacent captured rows, so the real hull assertion cannot see its ANSI transition. tmux 3.4 emits yellow at the start of the hull row. The same minimal real two-row reproduction confirmed both behaviors. Pin tmux 3.4 and retain the real fixture assertion.
- Reviewed memory: terminal color environment guidance is relevant to keeping the test faithful. This container has no inherited `NO_COLOR`. No prior findings established a remedy for these specific failures.
- Status: exact affected candidate still pending. No hosted rerun or waiver.

Focused rerun on candidate `4aa13da9` with image `node24-v6`: all three tests passed, zero gate skips. Evidence: `/tmp/fm-v6-targeted.xTLlrSv4/targeted.log`. The live Herdr fixture used isolated state. The complete exact affected gate remains required.

The PR #2 merge rehearsal also exposed an unmapped Discord gateway source. It
would have stopped the push selection before any test executed. The narrow
scratch repair registers both Discord sources and the bridge test, classifies
the vendored skill prose and license, and retains refusal for other unmapped
sources. Its RED/GREEN regression, all 15 bridge cases, coverage guard, docs
inventory, and both base selections passed. Evidence and patch are at
`/tmp/fm-discord-map.Z7MebR/`. The actual PR #2 conflict is still pending.

The final documentation commit `9150970d` changed the previously admitted `CONTRIBUTING.md` blob, which exposed existing SSH clone examples to the exact privacy scan. The earlier `4aa13da9` scan passed. Stopped the exact disposable test container before it could return a release receipt or allow the push. The repair should preserve the contributing steps while using safe URL examples and retain all preceding pipeline commits.
