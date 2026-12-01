---
status: PROPOSED
raised: 2026-12-01
---

# 332. Whether the virtio drivers leave kernel mediation

*The merge queue mints this section's number; 332 holds the place until then.*

## The question

Every DMA driver in nife but one programs its own rings. The NVMe data path, the xHCI driver, and
the `e1000e` and DesignWare Ethernet data planes write their own ring addresses and doorbells. An
IOMMU confines each where the machine has one. The exception is virtio. A mediated virtio driver
holds a `VirtualIo` capability, and the kernel places its rings, strips two ring features, walks
every new descriptor on `NOTIFY`, copies it into a kernel-private shadow page and only then rings
the device.

Should the virtio drivers take the shape the other drivers have, so that the kernel stops mediating
each request?

## What the tree already does

nife main at 34c2e4bb2 and nifeos/moho_abi at 44998efb, the revision nife pins.

- Two grants exist. §23 (multi-queue DMA confinement) and milestone 1062 (the device control
  planes leave the kernel), step 7, give a virtio driver either the mediated grant or the direct
  grant. A direct driver holds its function's four virtio-pci structure pages and a DMA region
  that `iommu::confine` fences. `kernel/src/user/virtual_io_grant.rs` carves it, and `choose`
  gives it to a function the IOMMU confines. Every other function, and every virtio-mmio device,
  stays mediated.
- Only the PCI disk roles use `choose`. `start_role_pci` in
  `kernel/src/user/virtual_io_service.rs` calls it, so those roles already run direct. The
  keyboard, display and entropy starters, the boot disk and the virtio-net server call
  `virtual_io::register` and grant mediated, even for a function the IOMMU confines.
- No precedent is single. xHCI refuses to start without IOMMU confinement (`Absent::Unconfined`
  in `kernel/src/extensible_host_controller_interface.rs`), and keystrokes fall back to the UART.
  NVMe starts anyway and nife trusts it (`find_and_confine` in
  `kernel/src/non_volatile_memory_express.rs`, under §86 (whether an NVMe driver can leave the
  kernel)).
- The validator guards QEMU alone. radon has no virtio device.
- The runners. On aarch64 and riscv64 the boot disk (`hd0`), four test disks (`hd2` to `hd5`),
  the boot NIC (`net0`), an entropy source and a keyboard attach as virtio-mmio, which no IOMMU
  fronts. Behind the IOMMU on PCI the same two runners attach `virtio-blk-pci` (`hd1`),
  `virtio-net-pci` (`net1`), `virtio-rng-pci`, `virtio-keyboard-pci` and `virtio-gpu-pci`.
  `x86_64`'s `q35` has no virtio-mmio bus and attaches every virtio function on PCI behind
  `intel-iommu`.
- aarch64's register page. Its virtio-mmio slots sit 0x200 apart (`VIRTUAL_IO_SLOT_STRIDE`), so
  one 4 KiB page holds eight devices' registers. On riscv64 the stride is 0x1000, one page each.
- Interrupts. On aarch64 and riscv64 `alloc_msi_vector` answers `None`, so every PCI function
  takes one of four INTx lines, and `sched::bind_interrupt` keeps one listener per line. A second
  driver on a line silently takes it from the first. Milestone 1065 (MSI replaces the interrupt
  lines on aarch64 and riscv64) records that every line already has a driver.

## Rulings this question touches

- 2026-11-10 (UTC), recorded in milestone 1065: the QEMU runners keep virtio-mmio, and §18 (the
  PCIe transport: one driver, two buses, the seam in the kernel)'s item 3 stands. A move of the
  aarch64 and riscv64 runners to virtio-pci needs 1065 and milestone 1066 (the IOMMU device tables
  grow past 64 devices) first. 1066 is BUILT. 1065 is NOT-STARTED.
- 2026-11-10 (UTC), §23: the direct grant "applies to virtio-pci devices only while the runners
  keep virtio-mmio", and the validator stays as the proved form of §86's option 4.
- 2026-11-11 (UTC), §23: a starter gives the direct grant to every function the IOMMU confines.
- §18 item 2: the transport seam lives in the kernel.
- 1062's "Done when" item 5: CI runs the direct and the mediated path on all three architectures.

## Prior art

Read from source at each project's head on 2026-12-01 (UTC). 1062's
[prior-art appendix](../roadmap/1062-the-device-control-planes-leave-the-kernel/virtio-grant-prior-art.md)
covers Genode, VFIO and DPDK for the direct grant itself.

| system | who writes the ring addresses and the doorbell | per-request check | with no IOMMU |
|---|---|---|---|
| Redox (`redox-os/base`, `drivers/virtio-core`; the drivers moved there from `redox-os/drivers`) | the driver process, into its mapped BAR (`drivers/virtio-core/src/transport.rs`) | none | trusts the driver |
| seL4 sDDF (`drivers/network/virtio`) | the driver protection domain (`virtio_transport_queue_setup`, `virtio_transport_queue_notify`) | none; trusted virtualisers translate clients' offsets | trusts the driver; `design.tex` defers an IOMMU model |
| Fuchsia (`src/devices/bus/lib/virtio`) | the driver; the PCI bus driver hands it the BAR over FIDL (`backends/pci_modern.cc`) | none; the kernel only pins pages through a BTI | a stub BTI (`zircon/kernel/dev/iommu/stub.rs`) passes physical addresses through |
| Linux VFIO | the userspace driver | none | `enable_unsafe_noiommu_mode`, which taints the kernel |
| `virtio-drivers` (rcore-os) | the driver, through its `Hal` trait (`dma_alloc`, `share`) | none | whatever the `Hal` implements |

No system read validates a driver's descriptors in a trusted component. nife is the only one. With
no IOMMU, all of them trust the driver, and only Linux marks that mode unsafe. Where nife would
still differ after a retirement: it refuses a direct grant whose register page holds anything else,
as it withholds the MSI-X table page today. Redox and Fuchsia map the BAR itself.

## What retirement costs, measured

Counted with `wc -l`, `grep -c` and `grep -n` on the revisions above.

Kernel lines that leave:

| what | lines |
|---|---|
| `kernel/src/virtual_io.rs` from its "DMA confinement" banner on: the transports, the device table, `validate_and_shadow`, `setup_queue`, `notify`, the test hooks | 1,011 |
| `kernel/src/user/virtual_io_direct_memory_access.rs` (`write_dma_phys`) | 33 |
| `virtual_io_invoke` in `kernel/src/system_call/object_methods.rs` | 27 |
| the `VirtualIo` object variant and its two constructors in `kernel/src/capability_object.rs` | about 25 |
| `start_attacker` and `start_attacker_indirect`, deleted: a direct driver has no kernel check to attack | about 95 |

So about 1,190 lines leave the trusted base. Eleven `virtual_io::register` calls in nine files
become carve-outs. What stays: the virtio-mmio enumeration (the first 214 lines of
`virtual_io.rs`) and 323 lines of PCI virtio finders in `kernel/src/pci.rs`, until milestone 1064
(PCI enumeration leaves the kernel). `virtual_io_grant.rs` (377 lines) stays and grows.

The system call surface. The `VirtualIo` object kind and its four methods leave:
`READ_REGISTER` (0x0B00), `WRITE_REGISTER` (0x0B01), `SETUP_QUEUE` (0x0B02) and `NOTIFY` (0x0B03), with
`moho_abi::virtual_io`'s fixed ring layout. Their callers are `user_mode_runtime::virtual_io` (165
lines) and 21 call sites in five drivers: `block_driver_roles` 4 (its unqualified `read_register`
and `write_register` among them), `entropy` 4, `gpu_driver` 4, `keyboard_driver` 5 and
`virtual_io_net_transport` 4. The block driver already runs either grant through its 242-line
`direct` module. The other four drivers each need one, so about 1,000 new lines on the user side.

Tests that go or change:

- `kernel/src/virtual_io/tests.rs`, 855 lines and 22 tests. Two enumeration tests move.
  `the_iommu_faults_a_dma_that_escapes_the_domain` stays, rewritten to drive a direct function.
- `system_tests/src/user/riscv64_virtual_io_tests.rs` (874 lines) and
  `system_tests/src/user/block_driver_tests.rs` (233 lines), which assert `DmaEscape` and
  `DeviceRefused`.
- The attacker roles 8 and 13 in `components/src/block_driver.rs` and their `run_attack` and
  `run_attack_indirect` (about 80 lines in `block_driver_roles`).
- The four `kernel/falsifications/virtual_io.tests.*` patches, and `helpers/qemu-bounded-selftest.sh`,
  which boots a `virtio-blk-device`.

The proofs. All seven Kani harnesses in `crates/direct_memory_access_validator` stop guarding a
running system: `in_region_is_sound`, `an_accepted_descriptor_is_confined`,
`validate_and_shadow_confines_every_chain`, `an_oversized_batch_is_refused`,
`a_descriptor_mutated_after_validation_cannot_reach_the_device`,
`the_outer_walk_stays_inside_the_rings_and_terminates` and
`distinct_queues_occupy_disjoint_blocks`. They prove the crate, not a boot, so they still pass, and
the seven falsification patches still fail them. `kani-reach.yml`'s
`direct_memory_access_validator:4` entry would reach nothing in the kernel. The IOMMU domain
harnesses (`page_tables::domain`, §30 (the DMA boundary is proved for descriptors), item 3) carry
DMA confinement.

Run time: not measured. 1062 step 7's measurement of a mediated against a direct `NOTIFY` is
still outstanding. No option rests on it.

## The options

**A. Keep both grants, and finish the 2026-11-11 default.** (Recommended.) Every PCI starter calls
`choose`, so the keyboard, display, entropy and PCI net functions go direct where the IOMMU
confines them. Virtio-mmio stays mediated, as ruled on 2026-11-10. Nothing leaves the kernel. The
question returns once 1065 is BUILT.

**B. Retire mediation now, keeping virtio-mmio.** A virtio-mmio driver gets its register page and a
DMA region, unconfined, and nife trusts it as §86 trusts NVMe. On aarch64 that page holds eight
devices, so a disk driver could also reset the boot disk and reprogram the NIC beside it. CI would
run the boot devices of two architectures with no confinement.

**C. Move the runners to PCI behind the IOMMU, then retire mediation.** The aarch64 and riscv64
runners attach their boot disk, test disks, NIC and entropy source as
`virtio-*-pci,iommu_platform=on`, as `x86_64` does. The kernel then loses the mediated grant, and
three rules replace it:

1. A function the IOMMU confines gets the direct grant (today's default).
2. A device whose register pages hold anything it must not reach gets no driver, and the kernel
   reports it: an aarch64 virtio-mmio slot, or a function whose structures share a page with its
   MSI-X table.
3. Any other device gets the direct grant and is trusted: a riscv64 virtio-mmio slot, or a PCI
   function on a machine with no IOMMU. This follows NVMe and not xHCI, because a virtio disk can
   be a machine's only disk, as an NVMe can, while a keyboard has the UART behind it. xHCI's
   refusal is the stricter form, and with it rules 2 and 3 merge.

One virtio-mmio test disk stays on each of the two runners, so a boot tests rules 2 and 3. An
mmio device has its own line, so it adds no INTx sharing. C overturns the 2026-11-10 runner
ruling, §18 items 2 and 3, §23's "only while the runners keep virtio-mmio", and 1062's "Done when"
item 5.

**D. Keep mediation for virtio-mmio only, with the transport's PCI half removed.** A's outcome
with the PCI arm of `Transport` gone. It removes an estimated 150 lines and keeps the validator,
the object kind and all four methods.

## Recommendation, and the seven questions

A. C is where this should end, but not yet. Its runner move waits on 1065, which needs the AIA on
riscv64 and 1068 (the kernel turns interrupt remapping on where an IOMMU offers it)'s step 4 ITS
driver on aarch64. Today, moving four more devices onto four shared INTx lines would hang drivers
silently. A costs only what the 2026-11-11 ruling already owes. It is also the restrictive choice:
it keeps a check, and C stays open, while C removes a kernel path for good.

1. *What lost.* B loosens CI on two architectures and leaks aarch64's shared register page. C is
   right in shape but blocked by an XL prerequisite. D pays most of A's cost for about 150 lines.
2. *The tree.* NVMe, xHCI, `e1000e` and the GMAC already have C's shape. A's default is already
   ruled, and only five starters lag it.
3. *Prior art.* Above. Every system read lets the driver write its rings and doorbell.
4. *The premise.* True with three corrections. The PCI disk roles already run direct, and the
   other PCI starters still mediate a confined function. The validator protects no device on real
   hardware. A move off virtio-mmio is not a runner edit: it waits on MSI.
5. *Cost.* A: 1062 step 7's remaining work, owed anyway. C: 1065 first, which estimates the
   runner move at XL in total (the AIA L to XL, the ITS L, all guesses). Then C's own work:
   about 1,190 kernel lines out, about 1,000 user lines in, about 2,000 test lines rewritten or
   retired, two runner scripts, and the moho_abi retirement. The case for A over C is mostly
   effort and order, and it is plain effort.
6. *Reversibility.* A is two-way. C is one-way once its kernel step lands: an aarch64 virtio-mmio
   slot then has no driver, and a return means restoring the mediated transport and forcing the
   fixed ring layout back on every driver.
7. *Same cost.* If C cost what A costs, C would win: the same confinement on every runner from a
   smaller kernel. It does not. Counted with 1065, C costs an XL milestone more, and A loses
   nothing meanwhile. B loses at any cost, because its price is the aarch64 page and unconfined
   CI.

## A concrete example

The aarch64 runner boots from `hd0`. A driver bug publishes a read whose buffer address points at a
kernel page table.

- Today, and under A, `hd0` is `virtio-blk-device`. The driver calls `NOTIFY`,
  `validate_and_shadow` finds the address outside the region, the device stays silent and the
  driver gets `DeviceRefused`.
- Under B the driver writes `QueueNotify` itself. The device writes the sector over the page
  table, and nothing in the kernel sees it.
- Under C `hd0` is `virtio-blk-pci,iommu_platform=on` behind the SMMUv3. The driver stores the
  queue index to its notify page. The SMMUv3 faults the transfer and memory stays intact. Before
  1065, that disk's INTx line also serves another PCI driver, and one of the two never wakes.

## The effect on each device

| device | aarch64 and riscv64 today | `x86_64` today | under A | under C |
|---|---|---|---|---|
| virtio-blk | `hd0`, `hd2` to `hd5` mmio, mediated; `hd1` PCI, direct | PCI, mediated or direct by role | PCI direct where confined; mmio mediated | PCI direct; one mmio test disk under rule 2 or 3 |
| virtio-net | `net0` mmio, mediated; `net1` PCI, mediated, IOMMU | none; `e1000e` is the NIC | `net1` direct; `net0` mediated | PCI direct |
| virtio-rng | mmio, mediated; PCI, mediated, IOMMU | PCI, mediated | PCI direct; mmio mediated | PCI direct |
| virtio-keyboard | mmio, mediated; PCI, mediated, IOMMU | PCI, mediated | PCI direct; mmio mediated | PCI direct |
| virtio-gpu | PCI, mediated, IOMMU | PCI, mediated | PCI direct | PCI direct |

The GPU loses nothing either way. Its `RESOURCE_ATTACH_BACKING` payload addresses never reach the
validator, so the IOMMU already confines them alone (notes/dma.md).

## Order of work

Under A:

1. 1062 step 7's outstanding work: every PCI starter calls `choose`, the direct escape test, and
   the measurement. It proceeds under the 2026-11-11 ruling and does not wait for this one.

If C is chosen later, what blocks it now and what comes after:

2. Blocking now: 1065, with 1068 step 4's ITS driver on aarch64. 1066 is already BUILT.
3. The runners move to virtio-pci on aarch64 and riscv64, keeping one virtio-mmio test disk each.
4. moho_abi retires the four methods in its own pull request, and nife's pin follows. The kernel
   loses the mediated grant and takes rules 1 to 3. This step is one-way.
   `crates/direct_memory_access_validator` stays in nife with no caller, as §23 keeps it.
5. Milestone 1064 later takes the PCI virtio finders out with the rest of PCI.

## A follow-on this does not decide

A driver that lays out its own queues can take its queue memory through a trait. The 2026-11-29
ruling under milestone 1129 (the combine review) made that trait an `unsafe trait` for the `e1000e`
and GMAC data planes. After C, the virtio drivers could follow and leave for partsfoundry as
portable crates. Or they could use `virtio-drivers`, whose `Hal` trait is the same idea, since
milestone 784 (reuse what the tree wrote)'s reason for refusing it would lapse. Its measured costs
(+11% per key press, +21% to +56% on bring-up) came from running it over the mediated system
calls, so a direct transport would need a new measurement. Both wait for their own rulings.

## What waits for the ruling

Under A, nothing: step 1 proceeds under the 2026-11-11 ruling. Under C, steps 3 and 4, after 1065.

*Name: provisional (the title and slug).*
