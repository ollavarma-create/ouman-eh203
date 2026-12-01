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
- **Serial port – Test controller:** existing bench and experimental write
  paths remain available, including the partial-layout scalar candidates.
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

This change separates policies; it does not yet generalize the experimental
parameter writer, add three-point writes or enable legacy restore.
