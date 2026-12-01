# Legacy EH-203 firmware (alpha)

Two complete acquisitions from the same firmware 1.43 controller had 65
accepted and 191 rejected IDs, with matching accepted-ID lengths.
Compared with the modern 2.15/2.16 layout, IDs 58 and 59 return two bytes
instead of four; IDs 60–66 are rejected. A field check of the controller's
LCD menus also confirmed that firmware 1.43 does not offer a five-point
heating curve.

## Compatibility policy

Firmware is informational. A version other than the bench-tested baseline
2.15 produces a warning: this version has not been fully tested; operation
may be unstable. There is no firmware allowlist for normal application
operations.

- Every complete, structurally valid raw capture can be saved and inspected.
- Any version with the observed legacy structure exposes provisional settings
  from IDs 12, 13, 14, 16, 44 and 47. Check every value against the LCD.
- Any version with the modern structure exposes the existing mapped fields,
  with provisional interpretation outside the tested baseline.
- Unknown structures remain available for raw inspection and comparison.
  The two independent experimental scalar candidates below can also be
  shown provisionally when their individual block lengths and value ranges
  match, irrespective of the rest of the layout.
- Candidate three-point curves: IDs 12 and 14, first three bytes, at outdoor
  temperatures -20, 0 and +20 °C. These are provisional until LCD comparison
  confirms the layout. Live monitoring falls back after a valid rejection
  of ID 65/66 on an identified EH-203, irrespective of firmware version.
- Firmware 1.46 is not yet physically captured; matching legacy or modern
  layouts are recognized without adding its version number.
- Partial layouts can experimentally write L1 room temperature setpoint
  (ID 13) or domestic hot water setpoint (ID 16), one setting at a time,
  when the individual block has the known length and the current and
  proposed values meet the validated limits. Check the current value
  against the LCD before confirming. A complete capture, isolated
  controller with loads disconnected, explicit BENCH EXPERIMENTAL
  confirmation, fresh safety capture, observed persistent guard blocks,
  journal and readback are required. The final discovery capture must
  match the original ID/length layout. Other legacy fields and curves
  are not yet authorized for writes.
- Restore and backup-based simulation still require the modern layout.
  Modern layouts retain their existing experimental write safeguards.
  No partial-layout write has yet been physically verified; a structural
  match does not establish field semantics or physical compatibility.
- Bad checksums, malformed responses, incomplete or modified captures remain
  rejected. A structurally verified capture is not a guarantee of
  restorability.

Regression tests synthesize the observed legacy structure from an existing
test fixture; no private field capture or device identity is published.
