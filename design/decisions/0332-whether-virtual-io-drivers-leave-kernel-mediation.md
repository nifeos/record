---
status: DECIDED
raised: 2026-12-01
decided: 2026-12-01
ratified_by: calef
---

# 332. Whether the virtio drivers leave kernel mediation

*The merge queue mints this section's number; 332 holds the place until then.*

## The rule

Every virtio driver leaves kernel mediation. Each one reaches its device only through the direct
grant, behind an IOMMU, on aarch64, riscv64 and x86_64. The kernel loses the mediated grant: the
`VirtualIo` object kind, its descriptor checks on `NOTIFY`, and its binary-interface surface in
`moho_abi`.

- A virtio function that an IOMMU confines gets the direct grant. Confined means it passes the three
  tests of milestone 1062 (the device control planes leave the kernel), step 7, "Which grant, by
  default". The active IOMMU owns its requester id, the function offers `VIRTIO_F_ACCESS_PLATFORM`,
  and no structure page shares a page with its MSI-X table or pending-bit array.
- A virtio device that no IOMMU confines gets no driver. The kernel reports it, as it reports an
  xHCI controller it will not start unconfined (`Absent::Unconfined` in
  `kernel/src/extensible_host_controller_interface.rs`).
- The kernel holds no `VirtualIo` object, no shadow ring and no per-request check. The IOMMU
  domain is the whole of a virtio driver's DMA confinement, as it is for the NVMe, xHCI, `e1000e`
  and DesignWare Ethernet drivers.

[Journey 7](../journeys/07-every-virtual-io-driver-confined-by-an-iommu.md) holds the work that reaches
this state, in order, with the milestone that carries each step.

## What holds until the journey ends

The mediated grant stays in the kernel until the journey's last step removes it, and these rules
stay in force until then:

- Virtio-mmio stays mediated, because no IOMMU fronts virtio-mmio on any machine nife runs on. On
  aarch64 the slots sit 0x200 apart (`VIRTUAL_IO_SLOT_STRIDE`), so one 4 KiB page holds eight
  devices' registers, and a direct grant of one would hand over the other seven.
- nife claims no confinement from the descriptor check. §23 (multi-queue DMA confinement) holds:
  the validator runs in every mediated grant, and without an IOMMU it confines nothing that nife
  counts.
- A starter gives the direct grant to every virtio-pci function the IOMMU confines, and the
  mediated grant to every other function and every virtio-mmio device (§23, milestone 1062
  step 7).
- §18 (the PCIe transport: one driver, two buses, the seam in the kernel)'s items 2 and 3 hold for
  the mediated grant. Its transport seam leaves the kernel with the grant, in the journey's last
  step, and the runners stop booting from virtio-mmio in an earlier one.

## Why the end state is right

Every DMA driver in nife but virtio already programs its own rings and doorbells. An IOMMU confines
each, and the kernel checks nothing per request. Virtio is the exception, and the exception costs
about 1,190 lines in the trusted base, a fixed ring layout forced on every driver, and a system
call per `NOTIFY`.

The check buys nothing the IOMMU does not. Where an IOMMU fronts the device, the domain refuses a
stray descriptor at the hardware. Where none does, §23 already says nife claims no confinement from
the check, so the check guards QEMU's virtio-mmio alone. No board nife runs on has a virtio device.

The direct grant needs no new system call surface. A grant of device frames, an `Interrupt`
capability and a startup page already say everything a direct driver needs. Removing an object kind
and four methods shrinks the binary interface.

No system read keeps a trusted per-request check on a driver's descriptors. nife would stop being
the only one.

## Prior art

Read from source at each project's head on 2026-12-01 (UTC), except where marked recalled. 1062's
[prior-art appendix](../roadmap/1062-the-device-control-planes-leave-the-kernel/virtio-grant-prior-art.md)
covers VFIO and DPDK for the direct grant itself.

| system | who writes the ring addresses and the doorbell | per-request check | with no IOMMU |
|---|---|---|---|
| Linux, in-kernel drivers (`torvalds/linux@19cc08c1a6a6`) | the driver, through the DMA API when the device offers `VIRTIO_F_ACCESS_PLATFORM` (`vring_use_map_api` in `drivers/virtio/virtio_ring.c`, `virtio_has_dma_quirk` in `include/linux/virtio_config.h`) | none | physical addresses, untranslated |
| Linux VFIO | the userspace driver | none | `enable_unsafe_noiommu_mode`, which taints the kernel |
| seL4 sDDF (`drivers/network/virtio`) | the driver protection domain (`virtio_transport_queue_setup`, `virtio_transport_queue_notify`) | none; trusted virtualisers translate clients' offsets | trusts the driver; `design.tex` defers an IOMMU model |
| seL4 CAmkES (`seL4/camkes-tool@30f11e27a9`) | a driver component, from its `dma_pool` (`libsel4camkes/docs/dma.md`) | none | the pool is untranslated memory; with an IOMMU the component's `iospaces` attribute allocates an IOSpace capability per function (`camkes/templates/component.simple.c`), and the seL4 kernel programs VT-d or the SMMU (`src/arch/x86/object/iospace.c`, `src/arch/arm/object/smmu.c`). camkes-tool carries no virtio driver; camkes-vm's virtio is the device side, for guests (recalled) |
| Fuchsia (`src/devices/bus/lib/virtio`) | the driver; the PCI bus driver hands it the BAR over FIDL (`backends/pci_modern.cc`) | none; the kernel only pins pages through a BTI | a stub BTI (`zircon/kernel/dev/iommu/stub.rs`) passes physical addresses through |
| Genode (`genodelabs/genode@0f275e7afa`) | the driver component, through its device's mapped registers (`Platform::Device::Mmio<0x200>` in `repos/os/include/virtio/mmio_device.h`) and buffers from a DMA session (`repos/os/include/virtio/queue.h`) | none | the platform driver programs an IOMMU where it finds one (`repos/pc/src/driver/platform/pc/intel/io_mmu.cc`, or the kernel's through `kernel_io_mmu.cc`); its virtio drivers are virtio-mmio on Arm and RISC-V, where none fronts them, and run trusted |
| Redox (`redox-os/base`, `drivers/virtio-core`) | the driver process, into its mapped BAR (`drivers/virtio-core/src/transport.rs`) | none | trusts the driver |
| `virtio-drivers` (rcore-os) | the driver, through its `Hal` trait (`dma_alloc`, `share`) | none | whatever the `Hal` implements |

Every system read lets the driver write its rings and doorbell, and confines DMA with an IOMMU where
the machine has one. With no IOMMU, all of them trust the driver, and only Linux VFIO marks that
mode unsafe.

Where nife differs:

- It starts no virtio driver that no IOMMU confines. Genode and Redox trust such a driver, and
  Linux VFIO does on an administrator's flag. nife's stricter form is xHCI's.
- It refuses a direct grant whose register page holds anything else, and withholds the MSI-X table
  page. Redox and Fuchsia map the whole BAR.
- The starter chooses the grant per device when the driver starts, where VFIO binds once per
  device.

## A concrete example

The aarch64 runner boots from a virtio disk. A driver bug publishes a read whose buffer address
points at a kernel page table.

- With the mediated grant, the disk is `virtio-blk-device`. The driver calls `NOTIFY`,
  `validate_and_shadow` finds the address outside the region, the device stays silent, and the
  driver gets `DeviceRefused`.
- In the end state the disk is `virtio-blk-pci,iommu_platform=on` behind the SMMUv3. The driver
  stores the queue index to its notify page, with no system call. The SMMUv3 faults the transfer at
  the page table's frame, and memory stays intact. The disk's interrupt arrives on an MSI vector of
  its own, so no other driver shares its line.

## Each device in the end state

| device | aarch64 and riscv64 | x86_64 |
|---|---|---|
| virtio-blk | PCI behind the SMMUv3 or `riscv-iommu-pci`, direct | PCI behind `intel-iommu`, direct |
| virtio-net | PCI, direct | none attached; `e1000e` is the NIC |
| virtio-rng | PCI, direct | PCI, direct |
| virtio-keyboard | PCI, direct | PCI, direct |
| virtio-gpu | PCI, direct | PCI, direct |
| a virtio-mmio slot | no driver, reported | none exists on `q35` |

The GPU's `RESOURCE_ATTACH_BACKING` payload addresses never reach the validator today, so the IOMMU
already confines them alone (notes/dma.md). Its move changes only who rings the doorbell.

## A follow-on this does not decide

A virtio driver that lays out its own queues can take its queue memory through a trait. The ruling
under milestone 1129 (the combine review) made that trait an `unsafe trait` for the `e1000e` and
GMAC data planes, and milestone 1196 (a virtio-net driver crate that lays out its own queues) takes
the shape for virtio-net. The other direct drivers could follow it into partsfoundry, or use
`virtio-drivers`, whose `Hal` trait is the same idea. Milestone 784 (reuse what the tree wrote)
refused `virtio-drivers` over the mediated system calls, so a direct transport would need a new
measurement. Each waits for its own ruling.

*Name: provisional (the title and slug).*
