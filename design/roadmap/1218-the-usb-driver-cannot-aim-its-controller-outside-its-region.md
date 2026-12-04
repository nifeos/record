---
status: NOT-STARTED
raised: 2026-12-03
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1218. The USB driver cannot aim its controller outside its region

*(The number, title and slug are provisional. The branch that wrote this block is
`milestone/1218-the-usb-driver-cannot-aim-its-controller-outside-its-region`.)*

Raised 2026-12-03 (UTC). nife's USB keyboard driver holds the registers of its xHCI controller, so
it names every physical address the controller reads or writes. notes/usb.md says the controller
"can reach nothing but its own DMA region", and the IOMMU is the only thing that makes it true. No
test tries to break it. At nifeos/nife@9161dc1aae:

- `system_tests` has no USB test, and no driver role aims a ring outside the region.
- The replayable falsifications that name xHCI are of the crate's proofs: the handoff round trip and
  the register window. Neither reaches the IOMMU.
- NVMe has what USB lacks. `a_confined_el0_server_cannot_dma_outside_its_region`
  (`system_tests/src/user/non_volatile_memory_express_tests.rs`) runs an attacker and looks for the
  IOMMU fault and an untouched canary, and its patch widens the domain so that the escape lands.

## What it builds

- An attacker role in `usb_keyboard_driver`, compiled only under `components/confinement_attackers`.
  It starts from the honest driver's grants and points the controller at a victim frame the kernel
  chose, once for a read and once for a write. The command ring and the event ring are candidates.
- The kernel wiring for the test: the victim and its canary, the attacker's spawn, and a release
  that stops the controller before the frames go back.
- A system test that requires the IOMMU fault and the intact canary, and fails if the IOMMU does not
  own the controller or the attacker never attacks. It skips on a boot with no controller.
- A replayable falsification that adds the victim to the controller's domain, as milestone 202
  (every confinement test is a ritual until somebody breaks the confinement and watches it fail)
  asks.
- A controller on the system test legs, since only `script/swish-check` attaches one today.

## Scope

DMA only. Interrupt messages are out, because the IOMMU does not translate them (notes/usb.md), and
so is real hardware.

Reuse: the NVMe escape test's shape, in
[its note](../../notes/non-volatile-memory-express/the-direct-memory-access-escape-test.md), and the
`confinement_attackers` feature. No new dependency.

## Done when

- The test passes under QEMU on aarch64, riscv64 and x86_64, and reports the fault on the victim or
  on the controller's requester id.
- The falsification patch makes it fail on each architecture.
- Milestone 242 (USB host and HID, because on commodity hardware the keyboard is not a UART) and
  notes/usb.md cite the test.

## Index row

nife gives the USB keyboard driver a whole xHCI controller and relies on the IOMMU to keep its DMA
in one region. This milestone adds an attacker that aims the controller outside the region, a test
that the IOMMU refuses it, and a falsification that shows the test can fail.
