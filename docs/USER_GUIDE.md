# Ouman EH-203 Manager — user guide

[Suomeksi](KAYTTOOHJE.md) · [Project README](../README.md) · [Alpha testing](ALPHA_TESTING.md)

Version 0.1.0a1 is an independent desktop alpha for the Ouman EH-203. It does not replace the controller, its alarms, or installation safety systems. Firmware 2.15 is the bench-tested baseline; connected-load functional acceptance and other firmware write behavior have not been established.

## 1. Installation and connection

Use the appropriate package from [Releases](https://github.com/ollavarma-create/ouman-eh203/releases) when available. Do not assume a CI artifact is a tested release.

- Linux x86-64: save the AppImage locally, make it executable (`chmod +x <filename>.AppImage`) and start it. If FUSE is unavailable, try `./<filename>.AppImage --appimage-extract-and-run` where supported. Serial access requires permission to the selected device; check `ls -l /dev/ttyUSB0` and your group membership. Use the distribution's appropriate serial-access group and sign out/in after membership changes; do not run the application as root.
- Windows x64: extract the entire portable ZIP to a writable local folder and run the executable inside. Do not run directly from the ZIP. Install the driver from the adapter manufacturer if needed; the application does not install drivers. In Device Manager, check Ports (COM & LPT) and the adapter's status. An unrecognized adapter is a driver/hardware issue until proven otherwise.
- Source installation: see the [README](../README.md).

Use a true USB–RS232 adapter and the controller's documented native RS-232 connection (4800 baud, 8N1, no flow control). Never connect a TTL-level adapter or GPIO directly. Do not guess terminal connections or modify energized wiring. See [hardware notes](HARDWARE.md) and the manufacturer's installation instructions.

## 2. First launch and operating modes

Choose Finnish (fi) or English (en). No connection is automatically opened on launch.

| Mode | Purpose |
| --- | --- |
| Serial port | Default; connects to a physical controller only when you initiate an operation |
| Default simulator | Built-in demonstration, monitoring only; no settings write target |
| Backup simulator | Load a matching modern-layout backup or scenario; changes affect only a local simulated controller |

For a first trial without hardware, choose Default simulator and Start monitoring. Check the Monitoring and Heating curves tabs, then Stop monitoring. The disabled settings/curve write actions in this mode are intentional.

For hardware, select the actual device (e.g. /dev/ttyUSB0 on Linux or COM3 on Windows; examples only), refresh the port list if needed, then Probe connection. Close other serial tools and applications first. A successful probe is not proof of full firmware compatibility.

## 3. Monitoring

Start monitoring to view available temperatures, calculated targets, status and heating curves. L1 and L2 refer to the controller's two heating circuits; DHW is domestic hot water. Not all installations use both circuits. A missing, stale or invalid sensor value is not a real measurement. The application is not a safety alarm system.

The Heating curves tab shows live curve data and available measured/target markers. Stop monitoring to release the serial port before using the configuration or curve editor. Settings operations open the port themselves; monitoring does not need to be running.

## 4. Backup and comparison

In Configuration, choose Take backup and select a new JSON file. The full capture reads all 256 IDs (0–255). On the observed 2.15/2.16 layout, 72 are accepted and 184 rejected; rejection of unused IDs is expected. The capture checks frames and integrity. An incomplete or invalid capture is not a verified backup.

Use Open backup to inspect the named settings and raw data. Compare with backup compares structurally verified captures even across firmware versions and serial numbers; unknown layouts are raw-only. Settings differences show mapped values; raw data differences can include clocks, live readings, identity and unknown data. Zero known-setting differences does not mean complete configuration equality. Print / export settings can be used to retain a human-readable record.

Keep a separate copy of the original JSON and record installation-specific wiring, modes, schedules and GSM/SMS settings manually. Do not factory-reset a working installation just to test restoration.

## 5. Settings editing

Stop monitoring, select the physical serial port, and open Controller settings. Read controller settings. Firmware 2.15 uses the established 72-ID settings profile; unverified write firmware requires a full discovery capture. The dialog displays 87 known fields when the editable filter is off, and 34 candidates when it is on. A candidate is not a promise that every value or transition is writable.

Use search and the pencil icon to edit a local draft. The information icon for manual-only fields shows available LCD/menu instructions. Review current and proposed values and the validation message. Exact transitions show a specific permitted direction, not a general range. Invalid or unsupported changes are blocked; use the controller's own menus if necessary.

Choose Preview and write to review all changes. Cancel is the safe default in routine confirmation. The program takes a safety capture, checks the target identity and original state, writes changed blocks, reads back and saves a local journal. Do not disconnect the cable or power during an operation.

## 6. Heating curves

Stop monitoring, select Serial port or a loaded Backup simulator, open Heating curves → Read and edit heating curves → Read heating curves.

Select Edit curve under L1 or L2. Change points by dragging them or entering whole-degree coordinates. Green is the original, orange the proposed curve. Accept draft does not write. Preview and write confirms the change; Discard draft cancels local edits.

Writing supports existing five-point mode on both circuits, one circuit per transaction, fixed outdoor endpoints −20/+20 °C, strictly increasing outdoor coordinates and non-increasing supply temperatures in the tested 15–70 °C envelope. This envelope is a protocol test boundary, not a suitable temperature range for every installation. Three-point curves may be inspected; mode switching and three-point writes are not supported here. The curve mirrors are checked during readback.

## Writing and safety

| Operation | Alpha policy |
| --- | --- |
| 2.15 five-point curves; L1 room setpoint; DHW setpoint; L1/L2 parallel shift | Normal button confirmation with site-limit and operation warning |
| Other permitted scalar edits including PID, alarms, relays/pumps; mixed drafts containing them | Isolated target with loads disconnected; type BENCH |
| Unverified firmware edit | Full matching layout; one changed parameter/coordinate per trial; isolated target; type BENCH EXPERIMENTAL |
| Adaptive restore | Isolated target with matching modern layout and loads disconnected; type BENCH; confirm untested firmware |

The normal confirmation path is a limited alpha policy based on isolated bench write evidence, **not certification for use under load**. Check the actual installation and manufacturer limits, including floor-heating temperature limits and DHW scald prevention. For alpha experiments use an isolated spare; never bypass safety controls. If unsure, use read-only monitoring and the controller's own interface.

Firmware is informational, not an allowlist. Untested versions display a warning that operation may be unstable. Experimental editing requires the same accepted IDs and exact payload lengths in a full discovery capture. This does not prove equal semantics. A layout mismatch blocks writes. The legacy layout observed on 1.43 supports provisional read-only settings and three-point curves.

## 7. Restoring settings

Use an isolated spare with loads disconnected. Prepare the sensor/installation configuration using the controller's own menus and manufacturer instructions. Open Configuration → Restore plan, select the source JSON, read the target's current settings and review the plan. A separate safety backup is saved. Accept device/firmware differences only after verifying the intended target.

Source and target must have matching complete modern layouts; explicit experimental confirmation is required outside the 2.15 baseline. The adaptive planner restores independently supported settings even if some cannot be written. Review the final report and technical details. “Partial” may mean all 87 known settings match but an installation-dependent item, such as measurement routing, still requires manual attention. Never blindly copy routing, identity or unknown bytes. GSM/SMS recovery is incomplete. Check the LCD, sensors, circuit modes, schedules and all manual items before commissioning.

A successful readback verifies the observed state at that time, not persistence or physical operation. On an isolated spare, verify persistence with a controlled restart and fresh backup, then compare. Never interrupt an active write.

## 8. If an operation fails

- No port: verify the driver, device name, permissions and cable. Refresh the port list.
- Probe fails: check the manufacturer's wiring instructions, adapter and port availability; do not guess pins.
- Write/restore interrupted, unexpected readback or unchanged acknowledgement: do not automatically retry. Read current state again, inspect the LCD and journal, and use manual recovery if needed.
- If the installation behaves unexpectedly, prioritize its safe operation and qualified service. Do not rely on the PC application to keep it safe.
- Missing manual: open the gear/documentation settings, import a local PDF or download from the configured manufacturer URL. Page references may vary by edition. PDFs are not included.

The interface displays local safety capture/journal paths. Preserve evidence privately; backups can contain serial numbers, installation data and potentially GSM information. Report sanitized observations using the [alpha checklist](ALPHA_TESTING.md).

[README](../README.md) · [Hardware](HARDWARE.md) · [Adaptive restoration](ADAPTIVE_RESTORE.md)
