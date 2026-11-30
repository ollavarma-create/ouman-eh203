# Heating curve editor (B5)

The Heating curves page retains live read-only visualization without a
separate disposable draft action. All editing takes place in the dedicated
settings dialog. Stop monitoring
before opening Read and edit heating curves. Select a serial port or a loaded
backup simulator. The dedicated dialog reads a fresh capture; the user can
edit L1 or L2 numerically or drag the points. Green shows the observed curve,
orange the local draft. Accepting a draft does not transmit anything.

The shared draft transaction uses the restore validator for ID65/66:
five-point mode on both circuits, fixed -20/+20 °C endpoints, increasing X,
non-increasing Y, integer degrees and the existing 15–70 °C bench envelope.
One circuit per transaction. Preserve unknown bytes and verify ID12/14
mirror updates. Three-point curves may be viewed or explored as drafts;
changing curve type or writing three-point curves is not authorized here.

A fresh safety backup, stale-state/identity checks, journal, readback of all
monitored blocks and final observed capture are required. No automatic retry.
An acknowledged but unchanged write is reported as not applied. Uncertain
or unexpected readback interrupts the operation.

Five-point curve edits on the bench-tested 2.15 profile use normal
button confirmation, with a site-limit and functional-verification notice.
Unverified firmware still requires an isolated target with loads disconnected.
For firmware other than 2.15, require a complete matching discovery layout,
one changed coordinate at a time, and explicit BENCH EXPERIMENTAL confirmation.
Matching layout does not establish semantic or physical compatibility.
The backup simulator uses the same guarded transaction without a physical
port. Simulated writes are not evidence of firmware acceptance.

UI terms use target controller rather than bench controller where applicable.
Connected-load functional acceptance has not been demonstrated. The
limited alpha authorization for routine edits is not a safety certification.
Restore firmware policy and isolation confirmation are unchanged.

## Physical acceptance

1. Run the full unit suite and Qt regressions.
2. On the isolated 2.15 target with both curves in five-point mode, stop
   monitoring and open the Heating curves settings.
3. Read settings, change one L1 point by a small amount inside the validated
   envelope, accept draft, preview and confirm the change.
4. Verify the fresh curve, LCD and journal; ensure L2 is unchanged.
5. Repeat for L2, then check persistence after restart with a fresh capture.
6. Verify that invalid order, ascending curves and three-point writes are
   blocked. Test the backup simulator separately.

Do not publish private captures. Non-2.15 physical writes and operation
under connected loads remain unverified.

## Operator acceptance, 2026-11-30

Operator reported 209 tests passed and the physical curve editor working.
Screenshots show an L1 multi-coordinate proposal and live updated curve.
The redundant monitoring-only draft action was removed following feedback.
Subsequent operator reports confirmed 211 and 214 passing tests, and
screenshots show the L2 curve confirmation and risk-specific dialogs.
The final merged baseline is PR #31. Curve-specific post-restart persistence
is not explicitly established by these reports.

## Settings capture optimization

Both physical settings editors select the capture profile from the first
ID1 response. Firmware 2.15 uses the established 72-ID profile without
repeating ID1. Other firmware retains full 256-ID discovery for the
experimental write policy. Profile validation remains mandatory; a mismatch
blocks editing. Explicit full backups and write-time safety/post-write
captures are unchanged. The physical curve editor presents risk-specific requirements at write
confirmation instead of in the read-only view.
