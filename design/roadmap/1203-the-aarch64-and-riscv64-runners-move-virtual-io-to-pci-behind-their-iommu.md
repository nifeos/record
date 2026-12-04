---
status: NOT-STARTED
raised: 2026-12-01
milestone_dependencies: 1065, 1066, 1202
decision_dependencies: 332
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1203. The aarch64 and riscv64 runners move virtio to PCI behind their IOMMU

*(The number, title and slug are provisional.)*

Raised 2026-12-01 (UTC) by lane `lane/virtio-off-kernel-mediation`. It is step 9 of [journey 7](../journeys/07-every-virtual-io-driver-confined-by-an-iommu.md),
the step that moves the runners, which orders the work of §332 (whether the virtio drivers leave kernel mediation).

Reuse: the PCI functions the two runners already attach behind their IOMMU (`virtio-blk-pci` as
`hd1`, `virtio-net-pci` as `net1`, the entropy source, the keyboard and the GPU), and x86_64's
`q35` runner, which attaches every virtio function on PCI behind `intel-iommu` today. No outside
code applies: this is the runners' own command lines.

## Why it stands on its own

On aarch64 and riscv64 the boot disk (`hd0`), four test disks (`hd2` to `hd5`), the boot NIC
(`net0`) and an entropy source attach as virtio-mmio, which no IOMMU fronts
(`helpers/qemu-runner-aarch64.sh`, `helpers/qemu-runner-riscv64.sh`). While they do, those devices
can reach no driver but a mediated one. §332 ends the mediated grant, so they move first.

The move waits on milestone 1065 (MSI replaces the interrupt lines on aarch64 and riscv64). Four
more PCI functions on four shared INTx lines would put two drivers on one line, and one of them
would never wake. It waits on milestone 1066 (the IOMMU device tables grow past 64 devices), now built, for the
room. It waits on milestone 1202 (direct transports for the other four virtio
drivers), so each moved device has a direct driver to take it.

## The work, in order

1. Each `virtio-*-device` in the two runners becomes `virtio-*-pci,disable-legacy=on,iommu_platform=on`,
   and the boot disk the kernel mounts is the PCI one.
2. The aarch64 runner boots on GICv3 with an ITS on every leg that attaches virtio, since MSI on
   aarch64 goes through the ITS. The kernel image has one such leg and 1065 step 2 adds the system
   image's. The riscv64 runner boots with the AIA (`NIFE_AIA=1`) on each such leg, since the PLIC
   machine has no MSI.
3. One virtio-mmio device stays on each runner. The boot reports it unconfined and starts no driver
   for it, and a test asserts both.
4. `helpers/qemu-bounded-selftest.sh` boots a PCI disk in place of its `virtio-blk-device`.
5. The interrupt each moved function raises arrives on its own MSI vector. Linux maps the ITS
   doorbell into each device's IOMMU domain so its MSIs pass the SMMU (recalled, not re-read). nife's
   `for_each_reserved_region` does the same for the ITS doorbell on the SMMUv3 and for the
   supervisor interrupt files on `riscv-iommu-pci`. The lane checks each moved function's MSI.

Effort: S to M for the command lines and the boot disk, a guess; milestone 1065 puts the whole move
at XL counting its own MSI work, which this block does not repeat.

## Done when

1. No aarch64 or riscv64 runner leg boots from, or drives, a virtio-mmio device.
2. The boot reports the one virtio-mmio device each runner keeps and starts no driver for it, and
   a test asserts both on each architecture.
3. Every moved function runs on the direct grant, with its interrupts on its own MSI vector.
4. The existing virtio, filesystem and network gates pass on every architecture, with no test
   weakened.

## Index row

The aarch64 and riscv64 runners boot from virtio-mmio devices that no IOMMU fronts, so only the
mediated grant can drive them. This moves every one of them to a PCI function behind the SMMUv3 or
the RISC-V IOMMU, once MSI gives each its own interrupt, and keeps one virtio-mmio device to show it
gets no driver.
