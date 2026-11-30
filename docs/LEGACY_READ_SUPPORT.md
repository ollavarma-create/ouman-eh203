# Legacy EH-203 firmware (alpha)

Two complete independent acquisitions from the same firmware 1.43 controller
had 65 accepted and 191 rejected IDs, with matching accepted-ID lengths.
Compared with the modern 2.15/2.16 profile, IDs 58 and 59 return two bytes
instead of four; IDs 60–66 are rejected. The complete raw backup is valid
independently of its interpretation profile.

- Firmware 1.43: structurally matched legacy profile; candidate settings from
  IDs 12, 13, 14, 16, 44 and 47. Check every interpreted value against the LCD.
- Firmware 1.46: candidate legacy support only if full discovery matches the
  same ID/length profile. No physical 1.46 capture has been reviewed yet.
- Unknown or different structures: verified raw backup and raw comparison;
  no speculative settings interpretation in offline inspection.
- Candidate three-point curves: IDs 12 and 14, first three bytes, at
  outdoor temperatures -20, 0 and +20 °C. These are provisional until LCD
  comparison confirms the layout. Live monitoring falls back only after
  a valid rejection of ID 65/66 on 1.43/1.46.
- Legacy layouts do not authorize any physical writes, restoration or
  backup simulation. Existing modern write guards are unchanged.
- Bad checksums, malformed responses, incomplete or modified captures remain
  rejected. A structurally verified capture is not a guarantee of
  restorability.

Regression tests synthesize the observed legacy structure from an existing
test fixture; no private field capture or device identity is published.
