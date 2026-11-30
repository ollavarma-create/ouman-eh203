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


## Physical acceptance, 2026-11-30

Operator reports 192 tests passed and factory-reset isolated 2.15 spare
restored from private 2.16 source in eight planned write operations.
GUI reported 87/87 known settings matching and measurement routing
requiring manual review. Operator confirmed LCD settings after power cycle.

The two supplied full captures were independently checked for record
SHA-256, canonical read requests, response frame lengths, checksums,
ID echoes and payload correspondence. Each contains 72 accepted and
184 rejected IDs; accepted payload lengths match. After power cycle,
15 of 16 restore blocks match byte-for-byte; the only difference is
ID17 offset 11 (source 05, target 0C), consistent with the previously
documented measurement 6 routing. All 87 mapped fields match. Identity
and live/raw differences are not evidence of failed setting writes.
This is isolated 2.15 target acceptance of this configuration, not
general production write or all-firmware acceptance. Private captures
and journals remain local.

The offline GUI and installed backup CLI now compare supported
2.15/2.16 read profiles across controller identities, comparing raw
field values rather than confidence metadata. The CLI --same-device
option and strict compare API preserve the prior bench evidence guard.
The new comparison regression tests are pending local execution.
