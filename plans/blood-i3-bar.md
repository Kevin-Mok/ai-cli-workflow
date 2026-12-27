# Blood i3 panel activation

Use a single qualified Blood panel on ubuntu-h7. Keep the existing three-bar configuration for other hosts and as a local recovery option. The application, benchmark harness and full plan live in the separate Blood bar checkout.

## Scope and progress

- [x] Confirm the current live render matches dot_config/i3/config.tmpl before changing it. Preserve unrelated working files and ledger entries.
- [x] Verify all three release trials, nested i3 geometry, mock controls and the one-hour soak before changing the active config.
- [x] Save the original three definitions with scripts/switch prepare in the bar checkout. Select ~/.config/i3/active-bars.conf on ubuntu-h7 only.
- [x] Apply the managed template with refresh-config, validate and verify activation, then test rollback and reactivation.

## Verification and review

The benchmark gate passed with a maximum trial CPU of 0.197% of one core, under 7 MiB peak trial PSS and no skipped one-second ticks in the soak. The 23 legacy 4K status tests passed. Both i3 -C checks exited 0. The original definitions retain deprecated wheel commands. The nested test reproduced missing legacy processes after a reload. The switch starts missing bars only on the matching socket and restores one directly parented Blood process when reactivated.

On the active desktop, scripts/switch status reported all three bottom docks. The measured reservations were 88 px on HDMI-0, 77 on DVI-D-0 and 112 on DP-2. Recheck with scripts/switch status from the bar checkout. Restore the previous configuration with scripts/switch legacy. Keep the two machine-local include files when migrating this host. Follow docs/smoke-tests.md. No other display setup is targeted.
