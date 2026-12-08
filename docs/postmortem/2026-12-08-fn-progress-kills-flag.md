# Fortnite progress omitted the kills summary

`fn-progress 20 -k 7` returned the season and level projection without any kills information. The user supplied the exact invocation and output. There was no impact on the standalone `fn-budget` command.

Postmortem lookup for `fn-progress kills CLI silently ignores argument` found general CLI boundary and installed-contract guidance, with no previous Fortnite kills integration. Source inspection showed `fn-progress` reads the first positional level and skips remaining arguments while `fn-budget` owns `-k` and its calculation.

Resolved. A failing Fish regression first reproduced the missing line. The Fish wrapper now parses `-k` and `--kills` and delegates to `fn-budget --summary`, which keeps the kills calculation in one place. Focused tests passed and the scoped refresh succeeded. The installed `fn-progress 20 -k 7` showed 33 kills to go, the plain run at 40 showed zero remaining, and the standalone budget still printed daily rows. The user's follow-up extended that same summary with pace and projection.
