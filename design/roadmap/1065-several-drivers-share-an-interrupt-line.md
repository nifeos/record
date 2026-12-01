---
status: NOT-STARTED
raised: 2026-11-10
milestone_dependencies: 1068
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1065. MSI replaces the interrupt lines on aarch64 and riscv64

*(The number, title and slug are provisional.)*

Reuse: the kernel's own route table, and the GICv3 ITS and AIA register layouts from their
specifications. No third-party crate fits a kernel
interrupt route.

Ruled 2026-11-10 (UTC): the QEMU runners keep virtio-mmio, and §18 (the PCIe transport: one driver,
two buses, the seam in the kernel)'s item 3 stands. A later move of the aarch64 and riscv64 runners
to virtio-pci needs this milestone and milestone 1066 (the IOMMU device tables grow past 64
devices) first.

## Why it stands on its own

On aarch64 and riscv64 every PCI function takes INTx. `alloc_msi_vector` answers `None` in both
`arch/aarch64/interrupt_controller.rs` and `arch/riscv64/interrupt_controller.rs`, and
`pci::intx_interrupt_number` swizzles each function onto one of four lines by device number.
`sched::bind_interrupt` (`kernel/src/sched/interrupt_route.rs`) stores one rendezvous per intid,
so a second driver that binds a line silently takes it from the first. The first then waits on an
interrupt that never comes, which is a hang and not an error.

The test legs already attach five PCI functions, so every line already has a driver on it
(`notes/entropy.md`). The entropy driver works around it by reading the used ring before it
blocks. Any further PCI driver on these two architectures meets the same limit, whether or not the runners move: an NVMe,
an e1000e and an xHCI on one board take three of four lines before any virtio device arrives.

Milestone 1064 (PCI enumeration leaves the kernel) relies on related work. A userspace bus server
that programs MSI targets needs the interrupt side settled and, on top of it, interrupt remapping.
1064 supplies neither this milestone nor 1066.

## Interrupt remapping is not this milestone

Milestone 317 (the interrupt-remapping flags, and where MSI confinement actually lives), a
built milestone, reports what each machine offers and turns no remapping on: `GCMD.IRE` stays clear on `x86_64`,
aarch64 has no ITS driver, and riscv64 writes `msiptp` mode Off. No milestone owns turning
interrupt remapping on. The runner move does not need it, since the kernel, not a driver, programs
every MSI target today. 1064 does need it, and its block records that.

## The rule

Ruled 2026-11-11 (UTC): MSI replaces the interrupt lines, and this milestone builds nothing that
duplicates milestone 1068 (the kernel turns interrupt remapping on where an IOMMU offers it).

- Until MSI lands, the kernel refuses with an error a bind on an interrupt line that already has a
  driver, instead of silently taking the line from the first driver.
- aarch64: MSI goes through the GICv3 ITS driver that milestone 1068 (the kernel turns interrupt
  remapping on where an IOMMU offers it) builds in its step 4. One driver serves both milestones,
  and this milestone builds neither a second ITS driver nor GICv2m.
- riscv64: MSI goes through the AIA (APLIC and IMSIC, `-machine virt,aia=aplic-imsic`), which
  replaces the PLIC path. It is the same driver milestone 143 (silicon IOMMU) lists, because an
  RVA23 part does not speak PLIC.
- Shared lines stay open: an intid routing to a small set of rendezvous, each woken by an
  interrupt. nife builds them only if a supported board proves to have no usable MSI controller.
  Both boards have one, as [what the two boards have](#what-the-two-boards-have) shows, so nife
  builds no shared lines.

Ruled 2026-12-01 (UTC): the plan meets real hardware before anyone schedules steps 2 to 4. The
next three sections hold that check.

## What the two boards have

argon is the Jetson TX1 (Tegra X1, Cortex-A57) and radon is the StarFive VisionFive 2 (JH7110,
SiFive U74), as [notes/target-hardware.md](../../notes/target-hardware.md) names them. argon has
not arrived and has never booted nife (milestone 803 (argon boots the aarch64 kernel)). radon
boots it.

The sources are Linux mainline at `19cc08c1a6a6` (2026-11-30), FreeBSD's `tegra_pcie.c` and
OpenBSD's `stfpcie.c`, all read. Nobody read either vendor's technical reference manual, so a
register fact here is what the drivers do, not what the manual says.

| | argon (Tegra210) | radon (JH7110) |
|---|---|---|
| interrupt controller | GIC-400, a GICv2 (`arm,gic-400`), with NVIDIA's legacy controller beside it for wake | a PLIC (`sifive,plic-1.0.0`) and a CLINT |
| ITS or AIA | none: a GICv2 has no ITS, and the tree describes no GICv2m frame | none: no APLIC or IMSIC node, and the U74 predates the AIA (recalled) |
| root complex | one controller (`nvidia,tegra210-pcie`), two root ports, both enabled on the developer kit | two PLDA XpressRICH ports in StarFive glue (`starfive,jh7110-pcie`), one each for the VL805 USB controller and the M.2 slot |
| Linux driver | `drivers/pci/controller/pci-tegra.c` | `drivers/pci/controller/plda/pcie-starfive.c` over `pcie-plda-host.c` |
| BSD driver | FreeBSD `sys/arm/nvidia/tegra_pcie.c` | OpenBSD `sys/dev/fdt/stfpcie.c` |
| MSI | the AFI block's own MSI controller: 256 vectors in eight 32-bit status words, all on one GIC SPI (99, named `msi`) | the bridge's own MSI controller: 32 vectors in one status word, per port |
| INTx | every INTx of both ports on one GIC SPI (98), shared with the controller's error interrupt | INTA to INTD demultiplexed by the bridge, then one PLIC source per port (56 and 57), shared with MSI and the bridge's error events |

On both boards an MSI is a memory write that the root complex catches. On argon the target is a
page the driver allocates and programs into the AFI, and the message data is the vector number. On
radon the target is a fixed register in the port's bridge, and the data is again the vector number.
The controller sets a bit in its status words and raises one wired line. Linux chains a handler on
that line that reads the status words and calls each set bit's own handler, and both BSD drivers do
the same.

What follows for this milestone:

- Steps 2 and 3 serve neither board. 1068's ITS driver has no ITS to drive on argon, and radon has
  no IMSIC.
- Both boards have a usable MSI controller, so the shared-line rule above does not apply to them.
- argon meets the problem this milestone exists for at once. The four-line swizzle does not
  describe it, since every INTx of both ports arrives on one SPI. Two PCI drivers on argon share
  that line however their device numbers fall, and the refusal leaves argon one INTx driver.
- radon does not meet it with the devices it has. Each port has its own PLIC source and one
  device, so the VL805 and an M.2 drive never share a line. The NVMe path there polls today
  ([notes/jh7110-pci-express.md](../../notes/jh7110-pci-express.md)).

## Hardware the ITS and AIA steps serve

Read means a Linux mainline device tree or driver at the commit above. Prices are from vendor and
press pages fetched 2026-12-01 unless marked recalled. QEMU's `virt` models both the ITS
(`gic-version=3`) and the AIA (`aia=aplic-imsic`). No board below has a QEMU machine of its own
(recalled, not re-read).

| part, board | MSI path | buyable, rough price | bench fit |
|---|---|---|---|
| QEMU `virt`, aarch64 and riscv64 | ITS; AIA | the runners today | the reason steps 2 to 4 exist: the move to virtio-pci |
| Rockchip RK3588 (Orange Pi 5, Rock 5B) | GIC-600 with two ITSes, every PCIe controller `msi-map`ped to one (read). Linux applies erratum RK3588001, which makes the ITS tables non-shareable (read), so caches need maintaining by hand. Two SMMUv3 nodes (read) | yes, about $100 to $200 (recalled) | a candidate for milestone 241 (what a fourth board would have to be for); serves steps 2 and 4 and 1068's step 4 |
| CIX P1 (Radxa Orion O6) | GICv3 ITS, five PCIe controllers `msi-map`ped (read) | yes, from about $200 (2025 press) | as RK3588, and a mini-ITX x16 slot |
| NXP i.MX 95 (FRDM-IMX95) | GICv3 ITS, PCIe `msi-map`ped (read) | yes, about 134 euros before tax; a Pro board $300 | possible; no milestone names it |
| NVIDIA Tegra264 (Jetson Thor) | GICv3 ITS, PCIe `msi-map`ped (read) | yes, about $3,500 (recalled) | argon's lineage, at a price no milestone has weighed |
| Qualcomm X Elite laptops (`hamoa`) | GICv3 ITS, PCIe `msi-map`ped (read) | yes, laptops | unlikely: no serial console |
| Ampere Altra | GICv3 ITS (recalled; ACPI, no device tree to read) | developer platform $3,999 at its 2022 launch | unlikely to be owned; see the cloud row |
| Oracle A1 and AWS Graviton guests | GICv3 ITS in the guest (recalled) | A1 free, Graviton metal by the hour | milestone 88 (nife on rented silicon); the likeliest real ITS nife meets |
| SpacemiT K3 (Pico-ITX, Jupiter 2) | APLIC and IMSIC (read). Its PCIe driver is under review, not in mainline; the series says its MSIs go to the IMSIC | yes since 2026-05, $299 to $639, stock uneven | milestone 143's (silicon IOMMU) board; serves step 3 and 1068's step 2 |

Hardware that has an MSI controller but neither ITS nor AIA, read in the same trees:

- Raspberry Pi 5 (BCM2712): GIC-400, and two MIP blocks that give each vector its own GIC SPI (64
  and 8). About $60 to $80.
- NVIDIA Orin (Tegra234) and NXP i.MX 8M Plus: GICv3 without an ITS, and the DesignWare
  controller's built-in MSI on one `msi` line, argon's shape.
- SpacemiT K1, ESWIN EIC7700X, Tenstorrent Blackhole: a PLIC. Sophgo SG2042 and SG2044: a PLIC and
  a doorbell that gives each of 512 vectors its own PLIC source. UltraRISC DP1000 (Milk-V Titan,
  $329): a PLIC, per its merged PLIC quirk; an AIA was not established either way.

So three shapes exist. A translating controller (ITS, IMSIC) is steps 2 and 3. A doorbell with one
root source per vector (Pi 5, SG2044, GICv2m) fits `alloc_msi_vector` as it stands. A root-complex
controller that funnels many vectors onto one line (argon, radon, the DesignWare boards) needs the
kernel to demultiplex.

## Prior art

Linux names each vector behind a chained controller in its own interrupt domain
(`tegra_pcie_msi_irq`, `plda_handle_msi`). FreeBSD's `tegra_pcie.c` and OpenBSD's `stfpcie.c` read
the same status words in their own handler. Where nife differs: its route table keys a rendezvous
by intid, so a vector behind such a controller needs an intid of its own (door B).

## The work, in order

1. The refusal: `sched::bind_interrupt` answers an error when the intid already has a rendezvous,
   and the first driver keeps its line. The error is new behavior of an existing method, so the
   change records its semantics in `design/decisions/`, and its name ships provisional.
   The test legs' entropy driver binds a line that already has a driver today (`notes/entropy.md`),
   so this step meets it first.
2. On aarch64, `alloc_msi_vector` allocates through 1068's ITS driver and then answers `Some`.
   Under QEMU now; RK3588, CIX P1 or a cloud guest later.
3. The AIA on riscv64 behind `alloc_msi_vector`. Under QEMU now; the K3 under milestone 143.
4. A system test on aarch64 and riscv64 in which two PCI functions that swizzle onto one INTx line
   each receive their interrupts on their own vectors.
5. Proposed, waiting on door A: on argon, the AFI's MSI controller behind `alloc_msi_vector`. The
   kernel binds SPI 99, reads the eight status words, and wakes each set vector's rendezvous. It
   waits on milestone 803.

Effort, all guesses: the AIA L to XL, and step 2 the allocation through 1068's ITS, whose driver
1068's step 4 carries. With MSI first, the runner move to virtio-pci totals XL. Step 5 is M: door
B's demultiplexing S to M and the AFI part S. radon's bridge would add S, if door C sends it here.

## Open doors

The architect has ruled none of them.

**A. Where argon's MSI controller lives.**

- a. Step 5 of this milestone, waiting on milestone 803. argon is the one owned board that meets
  the problem, and the milestone's title is the problem. Recommended.
- b. A milestone of its own, so this one closes on QEMU alone.
- c. Not built: after the refusal, argon keeps one PCI driver that takes interrupts.

**B. How the kernel names a vector behind a controller that funnels many onto one line.**

- a. The kernel gives each such controller a range of intids above the root controller's sources,
  binds the wired line itself, and demultiplexes in its own handler. The route table and
  `alloc_msi_vector` keep their shape, and each vector wakes one rendezvous. Recommended.
- b. A userspace driver owns the wired line and forwards each vector. It adds a hop, and that one
  driver holds every device's interrupts.
- c. The shared lines the rule describes: every rendezvous on the line wakes and checks its own
  device. It fails done-when 1, since no vector is a driver's own.

**C. radon's bridge MSI.**

- a. Not in this milestone. Each port already gives its one device a line of its own; a milestone
  that moves the NVMe path from polling to interrupts takes it. Recommended.
- b. A step after step 5, sharing door B's mechanism.

## Done when

1. On aarch64 and riscv64, two PCI drivers whose functions swizzle onto one INTx line each receive
   every interrupt their device raises on their own MSI vector, and a system test shows it on both
   architectures.
2. The kernel refuses a second driver's bind on a line that already has one, the first keeps
   receiving its interrupts, and a test asserts both.
3. The existing PCI and virtio gates pass on every architecture, with no test weakened.
4. `script/fastpath-footprint` reports no change.
5. If door A rules a: on argon, two PCI drivers each receive every interrupt on their own AFI
   vector, shown on the board.

## Index row

On aarch64 and riscv64 every PCI function takes one of four INTx lines, and a line routes to one
driver, so a second driver on a line silently takes it from the first. This refuses a second binding
first, then replaces the lines with MSI: the GICv3 ITS on aarch64 and the AIA on riscv64. Neither owned
board has either; argon's root complex has its own MSI controller, proposed as a later step. Any PCI
driver on those architectures needs it, and the runners' move to virtio-pci waits on it.
