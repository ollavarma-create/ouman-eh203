# Adaptive restoration (experimental)

The desktop restore dialog uses the adaptive planner. The existing strict
CLI planner remains available for regression and research.

- Compare validated source and target captures. Source 2.15/2.16 and
  isolated target 2.15 remain the supported layout/write-evidence scope.
  Different serial numbers and known source firmware differences require
  acknowledgement, not matching identity. The actual target identity is
  checked during the transaction.
- Plan independent blocks even if another block cannot be restored.
  For selected scalar blocks, retry **planning**, not transmission, with
  individual permitted fields. Unknown bytes are preserved. Coupled
  curves, schedules, relays, digital inputs and pressure limits are not
  arbitrarily split.
- Reuse the exact isolated pump transitions from bench_parameter, with
  their original dependencies. Preflight the entire required pump group;
  do not infer reverse transitions or R2 modes.
- Read back all 16 monitored blocks after every write. Accept only the
  existing recognized curve-mode/schedule behavior. For acknowledged,
  completely unchanged independent blocks 13/16/47, skip the block and
  replan only when the remaining payloads are already authorized. No
  automatic retry. Ambiguous communication or unexpected side effects
  interrupt the operation; inspect the journal and recapture.
- Compare the final observed known fields, schedules, digital assignments
  and measurement routing. Report remaining fields with available LCD
  paths/labels. Raw block differences and excluded IDs are disclosed.
  This is not a full configuration equality or commissioning certificate.
- The full safety capture, isolated BENCH confirmation, journaling and
  target revalidation remain mandatory in the GUI. No direct ID17 writes
  or production writes. Firmware 2.16 as a write target is not authorized.

## Acceptance

Run the complete unit suite, including test_adaptive_restore and GUI
regressions. On the isolated 2.15 spare with all loads disconnected,
capture after factory reset, select the private 2.16 source and verify
the projected manual work. Restore, inspect every remaining setting
and the journal, compare the LCD and obtain a fresh full backup after
power-cycle. Complete installation-dependent wiring/measurement routing
manually as appropriate, then recapture and compare. Never publish
private captures. Individual GUI edit authorization is unchanged;
sharing the exact pump validator does not authorize arbitrary edits.
