# Desktop connection modes (alpha 3)

Production controller is the default desktop connection mode. The test
controller selection is not persisted across application restarts.

- **Serial port – Production controller:** monitoring, backup and inspection
  are available. Writes are initially limited to the existing routine policy
  on the verified modern layout and firmware 2.15. This means the four
  existing routine scalar candidates and the existing five-point curve
  planner. This is not certification of an installation or connected loads.
  Physical restore is preview-only until a production restore policy is
  independently established.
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

The experimental scalar editor is generalized. Three-point writes and
legacy restore remain separate follow-ups. No new physical acceptance
is implied by the expanded editor.
