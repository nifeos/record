---
status: PROPOSED
raised: 2026-12-23
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# A virtio function with no IOMMU passes the DMA gate

Raised 2026-12-23 (UTC) by lane `lane/744-audit-cadence`, from finding 2 of
[the 2026-12-23 security audit](../../audit-reports/2026-12-23-radons-pcie-root-port.md). Name:
provisional.

Reuse: `unconfined_device::admit` and its `Driver` words, and the `Transport::Mmio` admission in
`virtual_io::register`.

## Why

`virtual_io::register` asks `unconfined_device::admit(Driver::VirtualIoMmio, None)` only when the
transport is `Transport::Mmio`. A PCI virtio function passes `rid: Some(_)` and skips that
branch. When `crate::iommu::is_active()` is false it skips the `iommu::confine` block too. No
other call site asks the gate for a virtio function. On a machine with no active IOMMU, the kernel
registers and drives such a function with neither the owner's word nor a bench proof.

On a VisionFive 2, a virtio display in the M.2 slot reaches that path when the board's tree enables
the slot's port and the boot archive holds the display programs. Finding 2 of the audit names each call. The display is the case that matters most:
nothing but an IOMMU bounds the backing addresses its driver names
([the framebuffer note](../../../notes/framebuffer-contract.md)).

Severity medium: the display's confined driver would reach all of memory, but only the x86_64 QEMU
runner under `NIFE_IOMMU=none` has a virtio function and no IOMMU today.

## What changes

1. In `kernel/src/virtual_io.rs`'s `register`, when `rid` is `Some` and no IOMMU is active, ask
   `unconfined_device::admit` for the virtio driver before registering the device, as the
   `Transport::Mmio` branch does.
2. In `crates/machine_discovery/src/unconfined_direct_memory_access.rs`, or in
   `kernel/src/unconfined_device.rs`, give a PCI virtio function a `Driver` word of its own or
   widen `VirtualIoMmio` so the owner's word covers it. The word is provisional either way. The
   x86_64 runner under `NIFE_IOMMU=none` then has to pass that word to use its virtio devices.

## Done when

- A kernel test registers a PCI `Transport` with `rid: Some` on a machine with no active IOMMU and
  sees `register` return `None` without the owner's word, and register it with the word and
  whatever bench proof the driver's rule asks for.
- `virtual_io::register` asks the gate on both buses.
