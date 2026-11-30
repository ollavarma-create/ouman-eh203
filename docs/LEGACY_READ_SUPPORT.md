# Legacy EH-203 firmware (alpha)

Two complete acquisitions from the same firmware 1.43 controller had 65
accepted and 191 rejected IDs, with matching accepted-ID lengths.
Compared with the modern 2.15/2.16 layout, IDs 58 and 59 return two bytes
instead of four; IDs 60–66 are rejected.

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
- Candidate three-point curves: IDs 12 and 14, first three bytes, at outdoor
  temperatures -20, 0 and +20 °C. These are provisional until LCD comparison
  confirms the layout. Live monitoring falls back after a valid rejection
  of ID 65/66 on an identified EH-203, irrespective of firmware version.
- Firmware 1.46 is not yet physically captured; matching legacy or modern
  layouts are recognized without adding its version number.
- Legacy layouts lack blocks required by the existing write, restore and
  simulator engines. Those operations remain blocked by structure, not
  the firmware version. Modern layouts can use experimental writes with the
  existing full-discovery, one-parameter and isolated BENCH EXPERIMENTAL
  safeguards. Restore requires two complete matching modern layouts and
  explicit experimental confirmation outside 2.15, plus isolated BENCH
  confirmation and existing journaling/readback controls. Do not treat
  this as physical write acceptance for untested versions.
- Bad checksums, malformed responses, incomplete or modified captures remain
  rejected. A structurally verified capture is not a guarantee of
  restorability.

Regression tests synthesize the observed legacy structure from an existing
test fixture; no private field capture or device identity is published.
