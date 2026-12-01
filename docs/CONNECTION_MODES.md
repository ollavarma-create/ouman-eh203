# Desktop connection modes (alpha 3)

Production controller is the default desktop connection mode. The test
controller selection is not persisted across application restarts.

- **Serial port – Production controller:** monitoring, backup and inspection
  are available. The same 69 mapped non-curve settings as in test mode
  are available on the supported modern layout and firmware 2.15. Both
  scalar editors use the same read-modify-write planner and transaction
  engine, with a full discovery capture. Known manual ranges, known
  enum choices, and numeric mapped mode dependencies are checked for
  changed fields. The existing 50–65 °C domestic hot water setpoint
  envelope is retained. Where manual limits are unknown, the user must
  check the LCD and installation requirements; technical encoding limits
  are not manufacturer limits. Production approval is APPLY, not BENCH.
  This is not a claim that every mapped setting or installation has been
  functionally tested. The existing five-point curve planner is unchanged.
  Physical restore is preview-only until production restore is established.
- **Serial port – Test controller:** the registry-driven experimental scalar editor exposes
  the 69 mapped non-curve fields whose individual ID and payload length
  match. It accepts representable values at the mapped resolution; known
  manual ranges and dependencies are shown as warnings. Supply minimum
  must not exceed maximum. It uses full discovery and requires
  BENCH EXPERIMENTAL for all such scalar writes. Unknown field semantics
  still require LCD comparison. Existing curve/restore paths remain separate.
  The user must verify isolation and disconnected loads and explicitly
  confirm each physical write. Routine bench writes require BENCH instead
  of APPLY; unverified firmware drafts require BENCH EXPERIMENTAL.
- **Default simulator / Backup simulator:** no physical controller writes.

The mode is passed from the desktop to each physical write dialog and
checked before serial write execution. Identity is checked again by the
transaction engine. The mode cannot establish whether a controller is
actually isolated. Existing read-modify-write, safety backup, validation,
journal and readback controls remain in effect.

## Evidence-based expansion

Firmware characteristics (e.g. 1.43 has no five-point curve), observed
block layout, write policy and physical validation evidence are separate.
Reports should identify the tested firmware, operation, field and
observed outcomes (ACK, readback, LCD, restart and functional verification).
A successful isolated experiment is evidence for review, not automatic
production approval. Future production profiles should encode the
approved capabilities and relevant restrictions per firmware/layout.

The scalar editor is shared across both physical modes. Three-point writes and
legacy restore remain separate follow-ups. No new physical acceptance
is implied by the expanded editor.
