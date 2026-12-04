---
status: NOT-STARTED
raised: 2026-12-02
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1217. A USB keyboard that fails says why

*(The number, title and slug are provisional. The branch that wrote this block is
`milestone/1217-a-usb-keyboard-that-fails-says-why`.)*

Raised 2026-12-02 (UTC). A boot on xenon found no keyboard, and the console said less about it than
the driver knew. The keyboard failed because the driver sent a control transfer's status stage the
wrong way, which nifeos/nife#4416 fixed. The fix left the silence. Three places in nife's
`components/src/usb_keyboard_driver/`, read at nifeos/nife@9161dc1aae, lose the reason:

- `Host::scan` (`root_ports.rs`) keeps one refusal, in `Host::refused`. Each failed port overwrites
  the one before it, so the `usb` line names the last failed port, which need not be the keyboard's.
  xenon had three ports in use and the line named one.
- `Host::service_ports` (`root_ports.rs`) drops the error of a device plugged in after the scan. Its
  `let _ = self.attach(n)` leaves nothing on the console, so a keyboard the driver refuses again on
  replug looks the same as one whose port change it never saw.
- Hub ports (`hubs.rs`) do both. `Host::walk` writes the same field through `Host::refuse`, which
  keeps the root port and not the hub port below it. `Host::service_hub_port` drops the error of a
  device plugged into a hub, and nothing sends what a walk refuses after the scan.

## What it builds

- The scan reports each refused port: its number, the step and the detail, as
  `driver_process_contract`'s `failure_report` packs them for one. For a port on a hub, it gives
  the path from the root port, as the `usb` line already does for a keyboard.
- A device refused after the scan reports the same three facts, once per connect event, so a port
  that keeps bouncing does not fill the console.

The driver reports to the kernel through the bring-up report, which carries one refusal and goes
out once. How it carries several, and how a later one travels, is the building lane's to settle; both
ends are in nife, so it stays a two-way door. The report is code in
`driver_process_contract::extensible_host_controller_interface`, which both ends use.

## Scope

Root ports and the hub ports that nifeos/nife#4304 serves. A hub's own failure, such as a status
endpoint the driver cannot recover, is out.

Reuse: the report words and the console line that exist. No new dependency.

## Done when

- A test shows the report carries two refused ports, one of them on a hub, and fails on a scan that
  keeps only the last.
- A QEMU boot that hot-plugs a device the driver refuses (a `usb-mouse`, say) prints why, and one
  that then plugs in a keyboard still serves it. The same holds on a hub port.

## Index row

When nife's USB driver refuses a device, the console names only the last refused port of the first
scan, and the driver refuses a later one in silence. This milestone reports every refused
port, on a hub or not, and every later refusal, with the step and the detail the driver already has.
