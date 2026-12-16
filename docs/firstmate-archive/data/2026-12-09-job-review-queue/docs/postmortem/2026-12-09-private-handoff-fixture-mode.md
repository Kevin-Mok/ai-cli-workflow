# Handoff fixture depended on test order

The clock test created its synthetic queue directory using the process umask. An earlier source test set 0077, so the normal combined run passed. In a fresh process the browser exporter correctly refused a directory accessible to other users.

The isolated reproduction was `python3 -m unittest -q test_handoff_clock.HandoffClock.test_window`. It reached the real Node exporter and failed before publishing any HTML. The production queue directory and active artifact were separately verified as 0700 and 0600. Only this disposable test fixture was affected.

The postmortem search for “umask test order owner-only temporary directory permissions” returned broader permission diagnostics. The isolated test and the real exporter's explicit owner-mode check establish the applicable difference here. Create the fixture with the same explicit directory mode as the production publisher and verify both test orders. Never relax the exporter guard.

Resolved. The clock test passed alone in a fresh process; both orders of the nine-test suite also passed. The actual saved screen retained its private mode.
