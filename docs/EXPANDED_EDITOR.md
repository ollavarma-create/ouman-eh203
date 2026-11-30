# Controller settings editor (alpha)

The Controller settings dialog now presents the 87 mapped fields, grouped
by circuit/function, with a search and an optional software-editable filter.
Named enum values and available LCD paths/manual pages are shown.
Unmapped write transitions remain manual-only. Curves are displayed for
inspection; dedicated curve editing is a separate milestone.

The previous 13 draft candidates are retained. The expanded planner adds
15 scalar candidates with documented display-unit limits and existing
restore-validator rules, plus six exact experimental transitions. These
are candidates, not 34 universally writable or physically verified fields.
Exact pump and alarm transitions use the existing probe dependency
validator, with the original direction and bounds. Unsupported reverse
transitions, coupled relay changes and unknown routing are not inferred.

The expanded editor uses the existing draft transaction path: stale
snapshot checks, independent safety backup, BENCH confirmation, journaling,
complete monitored-block readback and fresh observed capture. A single
acknowledged but unchanged write is reported as not applied and is not
retried. An unexpected or uncertain outcome interrupts the operation;
read the actual state before any new edit. The GUI indicates manual
changes and LCD guidance. Multi-step writes still stop on unexpected
readback; no automatic continuation or rollback is claimed.

The 2.16 supported read profile can be inspected but is not authorized
as a write target. The target 2.15 write restriction and isolated bench
confirmation remain in force. No production writes.

## Acceptance

- Run the full unittest suite and GUI regressions.
- With all loads disconnected on the isolated 2.15 controller, read
  settings, change one benign mapped value (e.g. L1 outdoor delay),
  preview, confirm BENCH, inspect journal and compare the LCD.
- Try a documented exact alarm transition only if its actual initial
  state and all dependencies match. A blocked transition must not send
  a write. No automatic retry.
- Verify grouping, search, manual-only guidance and enum presentation.
- After power cycle capture again and compare. Do not publish private
  captures. Physical acceptance of newly exposed scalar candidates
  remains pending; 2.16 write behavior is not established.
