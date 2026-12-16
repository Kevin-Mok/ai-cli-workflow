# Router candidate generation quoting error

The initial one-off source generator failed to parse and created no candidate. The follow-on fixture therefore reported a missing file. Both commands ran in the disposable workspace.

The generator used a typographic closing apostrophe for a Python triple-quoted string. The postmortem-memory search for “Python SyntaxError unterminated triple-quoted string heredoc smart quote” returned local-nested-language-literal-emission, which applies to the one-off nested source edit. Use a direct patch and check the resulting source before running the offline fixture.

The direct patch produced the candidate. The three defining offline scenarios passed and the original baseline still fails the intentional release-pin reproduction.

The disposable fish runbook rehearsal subsequently caught an unsupported `string match -o` flag in the installed fish. A targeted helper search returned related but inapplicable optional-scalar and transport findings. Direct help/probe evidence showed regex matching already extracts the substring, and `-a` enumerates matches. The corrected end-to-end rehearsal passed with a stubbed user unit, exact release bytes, router replacement and restoration, a private empty outbox, and pointer-only replacement.

Existing editing guidance covers direct patching and installed-shell checks. The canonical reviewed hash update sits outside this task's permitted workspace, so it remains pending. No live activation was exercised.
