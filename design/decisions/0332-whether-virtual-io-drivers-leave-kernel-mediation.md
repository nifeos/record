---
status: PROPOSED
raised: 2026-12-01
---

# 332. Whether the virtio drivers leave kernel mediation

*The merge queue mints this section's number; 332 holds the place until then.*

## The question

Every DMA driver in nife but one programs its own rings. The NVMe data path, the xHCI driver, and
the `e1000e` and DesignWare Ethernet data planes write their own ring addresses and doorbells. An
IOMMU confines each where the machine has one, and on a machine without one nife trusts the driver
(§86 (whether an NVMe driver can leave the kernel)). The exception is virtio. A mediated virtio
driver holds a `VirtualIo` capability, and the kernel places its rings, strips two ring features,
walks every new descriptor on `NOTIFY`, copies it into a kernel-private shadow page and only then
rings the device.

Should the virtio drivers take the shape the network drivers have, so that the kernel stops
mediating each request?

## What the tree already does

nife main at 34c2e4bb2 and nifeos/moho_abi at 44998efb, the revision nife pins.

- Two grants exist. §23 (multi-queue DMA confinement) and milestone 1062 (the device control
  planes leave the kernel), step 7, give a virtio driver either the mediated grant or the direct
  grant. A direct driver holds its function's four virtio-pci structure pages and a DMA region
  that `iommu::confine` fences. `kernel/src/user/virtual_io_grant.rs` carves it, and `choose`
  gives it to a function the IOMMU confines. Every other function, and every virtio-mmio device,
  stays mediated.
- Only the PCI disk roles use `choose`. `start_role_pci` in
  `kernel/src/user/virtual_io_service.rs` calls it. The keyboard, display and entropy starters,
  the boot disk and the virtio-net server call `virtual_io::register` and grant mediated, even
  for a function the IOMMU confines.
- The validator guards QEMU alone. radon has no virtio device. Its DMA drivers (the GMAC, the
  SD host) run direct and trusted under §86. Only the QEMU runners reach the validator.
- The runners. On aarch64 and riscv64 the boot disk (`hd0`), four test disks, the boot NIC
  and an entropy source attach as virtio-mmio, which no IOMMU fronts. `x86_64`'s `q35` has no
  virtio-mmio bus and attaches every virtio function on PCI behind `intel-iommu`. The keyboard
  and the GPU take PCI on all three.
- aarch64's register page. Its virtio-mmio slots sit 0x200 apart (`VIRTUAL_IO_SLOT_STRIDE`), so
  one 4 KiB page holds eight devices' registers. On riscv64 the stride is 0x1000, one page each.

## Prior art

Read from source at each project's head on 2026-12-01 (UTC). 1062's
[prior-art appendix](../roadmap/1062-the-device-control-planes-leave-the-kernel/virtio-grant-prior-art.md)
covers Genode, VFIO and DPDK for the direct grant itself.

| system | who writes the ring addresses and the doorbell | per-request check | with no IOMMU |
|---|---|---|---|
| Redox (`drivers`, `virtio-core`) | the driver process, into its mapped BAR (`virtio-core/src/transport.rs`) | none in the driver tree | trusts the driver |
| seL4 sDDF (`drivers/network/virtio`) | the driver protection domain (`virtio_transport_queue_setup`, `virtio_transport_queue_notify`) | none; trusted virtualisers translate clients' offsets | trusts the driver; `design.tex` defers an IOMMU model |
| Fuchsia (`src/devices/bus/lib/virtio`) | the driver; the PCI bus driver hands it the BAR over FIDL | none; the kernel only pins pages through a BTI | a stub BTI passes physical addresses through and keeps pinned pages from reuse, nothing more |
| Linux VFIO | the userspace driver | none | `enable_unsafe_noiommu_mode`, which taints the kernel |
| `virtio-drivers` (rcore-os) | the driver, through its `Hal` trait (`dma_alloc`, `share`) | none | whatever the `Hal` implements |

No system read validates a driver's descriptors in a trusted component. nife is the only one. With
no IOMMU, all of them trust the driver. Linux alone marks that mode unsafe, and nife's §86 states
the same trust as a rule. Where nife would still differ after this change: it refuses a direct grant
whose register page holds anything else, as it withholds the MSI-X table page today. Redox and
Fuchsia map the BAR itself.

## What each option costs, measured

Counted with `wc -l`, `grep -c` and `grep -n` on the revisions above.

Kernel lines that leave when mediation retires:

| what | lines |
|---|---|
| `kernel/src/virtual_io.rs` from its "DMA confinement" banner on: the transports, the device table, `validate_and_shadow`, `setup_queue`, `notify`, the test hooks | 1,012 |
| `kernel/src/virtual_io/tests.rs` (22 tests, two of them enumeration tests that move) | 855 |
| `kernel/src/user/virtual_io_direct_memory_access.rs` (`write_dma_phys`) | 33 |
| `virtual_io_invoke` in `kernel/src/system_call/object_methods.rs` | 27 |
| the `VirtualIo` object variant and its two constructors in `kernel/src/capability_object.rs` | about 25 |

So about 1,100 lines leave the trusted base, and 855 test lines go or move. Eleven
`virtual_io::register` calls in nine files become carve-outs. One of them is an `x86_64` IOMMU
test, which drives a direct function instead.

What stays. The virtio-mmio enumeration (the first 214 lines of `virtual_io.rs`), and in
`kernel/src/pci.rs` the virtio finders, `PciVirtualIoDevice` and `bring_up`, 323 lines in all. They
stay until milestone 1064 (PCI enumeration leaves the kernel) takes PCI out. `BlockDevice` holds a
`Transport` today, so it needs a plain handle. `virtual_io_grant.rs` (377 lines) stays and grows.

The system call surface. The `VirtualIo` object kind and its four methods leave:
`READ_REGISTER` (0x0B00), `WRITE_REGISTER` (0x0B01), `SETUP_QUEUE` (0x0B02) and `NOTIFY` (0x0B03), with
`moho_abi::virtual_io`'s fixed ring layout. Their callers are `user_mode_runtime::virtual_io` (165
lines) and 19 call sites in five drivers: `block_driver_roles` 2, `entropy` 4, `gpu_driver` 4,
`keyboard_driver` 5 and `virtual_io_net_transport` 4. The block driver already runs either grant
through its 242-line `direct` module. The other four need one each.

The proofs. All seven Kani harnesses in `crates/direct_memory_access_validator` stop guarding a
running system: `in_region_is_sound`, `an_accepted_descriptor_is_confined`,
`validate_and_shadow_confines_every_chain`, `an_oversized_batch_is_refused`,
`a_descriptor_mutated_after_validation_cannot_reach_the_device`,
`the_outer_walk_stays_inside_the_rings_and_terminates` and
`distinct_queues_occupy_disjoint_blocks`. They prove the crate, not a boot, so they still pass, and
the seven falsification patches still fail them. The kernel drops the dependency, and
`kani-reach.yml`'s `direct_memory_access_validator:4` entry reaches nothing in the kernel. The
IOMMU domain harnesses (`paging::domain`, §30 (the DMA boundary is proved for descriptors), item 3)
become the proof that carries DMA confinement.

Run time: not measured. 1062 step 7's measurement of a mediated against a direct `NOTIFY` is
still outstanding. A mediated `NOTIFY` costs a system call, a chain walk and a copy. A direct one
costs one uncached store from EL0. The recommendation does not rest on the difference.

## The options

**A. Keep both grants, as ruled on 2026-11-11.** Finish the default: every starter calls `choose`, so
the keyboard, display, entropy and PCI net functions go direct. Virtio-mmio stays mediated.
Nothing leaves the kernel. The validator keeps confining the aarch64 and riscv64 boot disk, NIC and
entropy source on QEMU, a confinement nife does not claim (§23, "Where the validator applies").

**B. Retire mediation now, keeping virtio-mmio.** A virtio-mmio driver gets its register page and a
DMA region, unconfined, and nife trusts it as §86 trusts NVMe. On riscv64 the page is the device's
own. On aarch64 it holds eight devices, so a disk driver could also reset the boot disk and
reprogram the NIC beside it. CI would then run the boot devices of two architectures with no
confinement at all.

**C. Move the runners' virtio devices to PCI behind the IOMMU, then retire mediation.**
(Recommended.) On aarch64 and riscv64 the runners attach the boot disk, the test disks, the NIC and
the entropy source as `virtio-*-pci,iommu_platform=on`, as `x86_64` already does. Then the kernel
loses the mediated grant, and three rules replace it:

1. A function the IOMMU confines gets the direct grant (today's default).
2. A device whose register pages hold anything it must not reach gets no driver, and the kernel
   reports it: an aarch64 virtio-mmio slot, or a function whose structures share a page with its
   MSI-X table.
3. Any other device gets the direct grant and is trusted, as §86 rules: a riscv64 virtio-mmio slot,
   or a PCI function on a machine with no IOMMU.

§18 (the PCIe transport) item 3, which keeps the boards' working virtio-mmio path, changes to say
the runners use PCI.

**D. Keep mediation for virtio-mmio only, with the transport's PCI half removed.** A's outcome
with the PCI arm of `Transport` gone. It removes an estimated 150 lines and leaves the validator, the
object kind and all four methods, so the 0784 constraint stays.

## Recommendation, and the seven questions

C. It keeps every virtio device on every runner confined, by the IOMMU instead of the validator. It
also takes about 1,100 lines and an object kind out of the kernel, and it lifts the constraint that
made the virtio drivers nife's own.

1. *What lost.* A keeps a kernel path that confines only QEMU's virtio-mmio devices, which §23
   already declines to call confinement. B loosens CI on two architectures and leaks aarch64's
   shared register page. D pays most of A's cost for little.
2. *The tree.* The analogous drivers already have this shape: NVMe (§86), xHCI, `e1000e` and the
   GMAC. The MSI-X rule in `choose` is rule 2 in another form.
3. *Prior art.* Above. Every system read lets the driver write its rings and doorbell, and trusts it
   without an IOMMU.
4. *The premise.* True, with two corrections. First, the 2026-11-11 default holds only for the PCI
   disk roles, so the production PCI starters still mediate a confined function. Second, the
   validator protects no device on real hardware. §30's reason for proving it, a board without an
   IOMMU, now concerns radon, where no virtio device exists.
5. *Cost.* Measured above in lines and call sites. The run-time cost is unmeasured. The work is
   large: five drivers, about nine starters, three runner scripts and the moho_abi retirement. Part
   of the case is effort saved later, in a smaller kernel to review and prove, and that is plain
   effort.
6. *Reversibility.* Two-way in code. Nothing outside nife uses `VirtualIo`, and moho_abi has a
   pre-release tag and no published release. It stiffens over time: once drivers lay out their own rings, a return to mediation forces
   the fixed layout back on each of them. The runner move reverses with a script change.
7. *Same cost.* At equal cost C still wins over A: the same confinement on every runner from a
   smaller kernel. If B cost what C costs, B would still lose, because its price is the aarch64
   register page and unconfined CI, not effort.

## A concrete example

The aarch64 runner boots from `hd0`. A driver bug publishes a read whose buffer address points at a
kernel page table.

- Today `hd0` is `virtio-blk-device`. The driver calls `NOTIFY`, `validate_and_shadow` finds the
  address outside the region, the device stays silent and the driver gets `DeviceRefused`.
- Under B the driver writes the queue index to `QueueNotify` itself. The device writes the sector
  over the page table, and nothing in the kernel sees it happen.
- Under C `hd0` is `virtio-blk-pci,iommu_platform=on` behind the SMMUv3. The driver stores the
  queue index to its notify page, one store and no system call. The SMMUv3 faults the transfer and
  memory stays intact, as `the_iommu_faults_a_dma_that_escapes_the_domain` shows today through the
  mediated path.

## The effect on each device

| device | today on aarch64 and riscv64 | today on `x86_64` | under C |
|---|---|---|---|
| virtio-blk, boot and test disks | mmio, mediated, no IOMMU; `hd1` on PCI direct | PCI, mediated or direct by role | PCI, direct, IOMMU |
| virtio-net | mmio, mediated, no IOMMU | none attached; `e1000e` is the NIC | PCI, direct, IOMMU |
| virtio-rng | mmio, mediated, no IOMMU | PCI, mediated | PCI, direct, IOMMU |
| virtio-keyboard | PCI, mediated | PCI, mediated | PCI, direct, IOMMU |
| virtio-gpu | PCI, mediated | PCI, mediated | PCI, direct, IOMMU |

The GPU loses nothing it has today. Its `RESOURCE_ATTACH_BACKING` payload addresses never reach the
validator, so the IOMMU already confines them alone (notes/dma.md).

## Order of work

1. 1062 step 7's outstanding work, which the 2026-11-11 ruling already requires: every starter
   calls `choose`, the direct escape test, and the measurement. It does not wait for this ruling.
2. The runners move to virtio-pci on aarch64 and riscv64, the bench boots included.
3. The kernel loses the mediated grant and takes rules 1 to 3. moho_abi retires the four methods
   in its own pull request first, and nife's pin follows. `crates/direct_memory_access_validator`
   stays in nife with no caller, as §23 keeps it: the proved form of §86's option 4.
4. Milestone 1064 later takes the PCI virtio finders out with the rest of PCI. Milestone 1065 (MSI
   replaces the interrupt lines on aarch64 and riscv64) is independent: a direct driver takes the
   same line or vector as a mediated one.

## A follow-on this does not decide

A driver that lays out its own queues can take its queue memory through a trait. The 2026-11-29
ruling under milestone 1129 (the combine review) made that trait an `unsafe trait` for the `e1000e`
and GMAC data planes, which reports its own bus address. The virtio drivers could follow and leave
for partsfoundry as portable crates. Or they could use `virtio-drivers`, whose `Hal` trait is the
same idea, now that milestone 784 (reuse what the tree wrote)'s reason for refusing it lapses. Its
measured costs (+11% per key press, +21% to +56% on bring-up) still stand. Both wait for their own
rulings.

## What waits for the ruling

Steps 2 and 3. Step 1 proceeds under the 2026-11-11 ruling.

*Name: provisional (the title and slug).*
