---
status: PARTIAL
raised: 2026-11-10
milestone_dependencies: 317
decision_dependencies: 319
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1068. The kernel turns interrupt remapping on where an IOMMU offers it

*(The number, title and slug are provisional.)*

Reuse: milestone 317 (the interrupt-remapping flags) already reads whether each machine offers
interrupt remapping, and the three IOMMU drivers in `kernel/src/arch/` already own the tables this
extends. The kernel drives the IOMMU, so no third-party crate applies.

§319 (a device and its DMA domain as kernel objects) trusts a userspace bus server with
configuration space, and configuration space holds each device's MSI and MSI-X targets. An MSI is a
memory write to a special address, so DMA remapping does not confine it. A server, or a driver it
hands a device to, could aim an interrupt at a vector it was never given. Interrupt remapping is
what refuses that, and §319 makes it a milestone of its own that milestone 1064 (PCI enumeration
leaves the kernel) waits on.

Confinement means an IOMMU. This milestone applies only where one exists. On a machine without one,
nothing confines a device's interrupts or its DMA, and the kernel trusts its drivers.

## Today

Milestone 317 made the question askable. Each IOMMU driver reports what the machine offers, and the
x86_64 and riscv64 drivers also turn remapping on:

- x86_64: VT-d offers it (`ECAP.IR`) under QEMU's `intel-iommu` and on xenon. Where the unit and
  the DMAR's `INTR_REMAP` both offer it, the kernel sets `GCMD.IRE` with compatibility format
  blocked, and every MSI it grants and every IO APIC line it routes is a remapping entry bound to one
  requester id (notes/iommu.md). A test asserts `GSTS.IRES` set wherever it is offered, and
  `a_message_forged_from_another_devices_grant_is_refused` shows a forged message refused under
  QEMU. AMD-Vi turns it on wherever the IVRS names the MADT's IO APIC: every device starts with
  every message aborted, and a grant gives the device an interrupt table of its own
  (notes/amd-vi.md). The same test, on the AMD-Vi leg, shows a forged message refused. AMD-Vi has
  run only on QEMU.
- riscv64: the RISC-V IOMMU remaps messages where it offers Sv39x4, the flat MSI page table and
  MRIF mode, and the machine has the AIA's interrupt files. There every device context names one
  shared identity second stage, a GSCID of its own and an MSI page table of its own. Each message the kernel grants is an MRIF-mode
  entry whose notice names the granted identity, so the data a device writes never becomes the
  identity (notes/riscv-port/iommu.md). Under QEMU's `riscv-iommu-pci` with `intremap=on,g-stage=on`,
  `a_confined_function_raises_only_its_own_identity` shows a forged message refused. No silicon
  ships the ratified RISC-V IOMMU (milestone 143 (silicon IOMMU)).
- aarch64: MSI translation lives in the GICv3 ITS, which QEMU's `virt` offers with
  `gic-version=3`. `kernel/src/drivers/interrupt_translation_service.rs` drives it, and on a machine with an ITS each SMMU
  domain maps its doorbell page. The ITS looks each event up in the writing device's own table, so
  a copied message names nothing of its victim's. A PCI function's interrupt goes through it
  (`alloc_msi_vector`, nifeos/nife@286353d1f25f). The default runner is a GICv2, which has no ITS.

Of the owned machines, only xenon has an IOMMU nife can drive, so on silicon only the x86_64 VT-d
driver could use remapping today. radon's JH7110 has no IOMMU. argon's Tegra210 SMMU is NVIDIA's own
design, which the SMMUv3-only aarch64 driver cannot drive. The QEMU runners attach SMMUv3,
`riscv-iommu-pci` and `intel-iommu`, so the main suites run behind an IOMMU on every architecture.

## Prior art, recalled, not re-read

- Linux VFIO refuses to hand a device to userspace on a machine without interrupt remapping, unless
  an administrator sets `allow_unsafe_interrupts`.
- Fuchsia and seL4 program interrupt remapping inside the kernel's IOMMU code, beside DMA
  remapping, and userspace never writes the remapping table.

Where nife differs: nothing. The kernel owns the remapping table, the same as it owns each DMA
domain, and the bus server writes only what the table lets through.

## The work, in order

1. x86_64 VT-d: an interrupt remapping table, `GCMD.IRE` set, and each MSI the kernel grants
   written as a remapped entry that names the one vector the kernel granted its holder. The test
   milestone 317 holds (`GSTS.IRES` stays clear) turns into its opposite. Effort: M (a guess).
2. riscv64: an MSI page table per device context, `msiptp` in flat mode, with one entry per granted
   interrupt file. Effort: S to M (a guess).
   BUILT: one identity Sv39x4 second stage shared by every device, a GSCID per device, and an MSI
   page table per device whose entries are in MRIF mode (ruled B, 2026-12-09 (UTC)). Step 5's test
   runs on the `NIFE_AIA=1` leg.
3. x86_64 AMD-Vi: its interrupt remapping table, under QEMU's `amd-iommu`. Effort: S to M (a guess).
   BUILT: one table per device, the IO APIC's lines in its special entry's table, and step 5's
   test on the AMD-Vi leg.
4. aarch64: the GICv3 ITS (command queue, device table, `MAPD` and `MAPTI`), so a device's MSIs
   translate through its own table. It is the bill milestone 317 names as owed.
   BUILT: the driver and its Kani harnesses, at nifeos/nife@73ee6bd051 (nifeos/nife#4300).
   `a_pci_functions_message_arrives_as_its_lpi` runs on the kernel image's second aarch64 boot, on a
   GICv3 behind the SMMUv3. The driver's BUGS names its limits: one core takes every LPI, `msi-map`
   is not read, the device table is flat, and an LPI is never freed.
5. A test on each architecture in the shape of milestone 202 (every confinement test is a ritual
   until somebody breaks the confinement and watches it fail). A component holding a device's
   MSI-X table page aims an interrupt at a vector it was never granted, and the hardware refuses it.
   On x86_64 a second variant carries the message in the device's own DMA
   (nifeos/nife@980c0b93c60c). A direct driver aims its disk's reads at the message window, one
   remappable-format message for every entry and four past the table. No vector the disk does not
   own may rise. Under QEMU the variant skips after the controls that apply
   ([the note](../../notes/iommu/interrupt-remapping.md#a-message-borne-by-dma) says why).

Total: L (a guess).

## A concrete example

Under QEMU's `q35`, the bus server writes e1000e's MSI-X table entry 0 to deliver vector 0x41, a
vector the kernel granted to the storage driver and not to the network driver. With remapping on,
the address the server can write names only an index into the kernel's remapping table, and the
entry at that index names the network driver's own vector. The write goes to the network driver or
nowhere. Without remapping, it reaches the storage driver.

## Done when

1. On x86_64 (VT-d and AMD-Vi), riscv64 and aarch64 under QEMU, the kernel turns remapping on and
   the test in step 5 shows a forged MSI refused.
2. On xenon, the same test passes on VT-d.
3. A machine with no IOMMU, or one whose IOMMU offers no remapping, boots as it does today, and its
   machine description says remapping is absent.
4. The existing IOMMU and PCI gates pass on every architecture, with no test weakened.

## Index row

An MSI is a memory write, so DMA remapping does not confine it. Interrupt remapping stops a
userspace bus server that writes MSI targets from aiming an interrupt at a vector it was not given.
The kernel turns it on in the VT-d, AMD-Vi and RISC-V IOMMU drivers and drives the aarch64 GICv3
ITS. The aarch64 forged-message test remains. Milestone 1064 waits on it, and it applies only where an IOMMU exists.

## Follow-on

- **Outstanding.** riscv64: what the second stage and the MSI page table cost a DMA and a message.
  `script/bench --riscv64 --virtual-io` boots behind the IOMMU, but under icount it counts guest
  instructions, and QEMU walks the tables in host code, so the walk is not in its rows. It needs
  silicon with a ratified RISC-V IOMMU (milestone 143 (silicon IOMMU)).
- **Outstanding.** riscv64: MRIF mode is provisional. A per-device interrupt file in basic mode, or
  guest interrupt files, would deliver without the notice; neither is chosen until silicon can
  measure the difference.
- **Outstanding.** aarch64: step 5's test. It needs a second disk, attached as a PCI function on the aarch64
  runner's GICv3 boot.
- **Outstanding.** Done-when 2: the VT-d test on xenon, which needs a person at the bench.
- **Outstanding.** The DMA-borne variant's assertion on bare metal, and its falsification. It waits
  on a role that drives a real DMA device (an NVMe disk, say) the way it drives the virtio disk.
