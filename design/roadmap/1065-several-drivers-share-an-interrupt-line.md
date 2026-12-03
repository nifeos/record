---
status: PARTIAL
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

§332 (whether the virtio drivers leave kernel mediation) moves every virtio device on the aarch64
and riscv64 runners to a PCI function behind their IOMMU, in milestone 1203 (the aarch64 and
riscv64 runners move virtio to PCI behind their IOMMU). That move needs this milestone and milestone
1066 (the IOMMU device tables grow past 64 devices) first, so this milestone is steps 5 to 7 of
[journey 7](../journeys/07-every-virtual-io-driver-confined-by-an-iommu.md). Until the move, the runners
keep virtio-mmio, and §18 (the PCIe transport: one driver, two buses, the seam in the kernel)'s
item 3 stands.

## Why it stands on its own

On aarch64, and on riscv64 with a PLIC, every PCI function takes INTx. `alloc_msi_vector` answers
`None` there (`arch/aarch64/interrupt_controller.rs`, `arch/riscv64/interrupt_controller.rs`), and
`pci::intx_interrupt_number` swizzles each function onto one of four lines by device number.
`sched::bind_interrupt` (`kernel/src/sched/interrupt_route.rs`) stores one rendezvous per intid
and refuses a second driver's bind on a line that already has one (step 1, §334 (one driver holds
an interrupt line)). So a line serves one driver, and a second driver on it fails with a named
refusal and runs without the line.

The test legs attach five PCI functions, so no line is left unshared (`notes/entropy.md`). The
PCIe entropy service binds no line there and polls its used ring. Any further PCI driver on these two architectures meets the same limit, whether or not the runners move: an NVMe,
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
- aarch64: on a machine with a GICv3 ITS, MSI goes through the ITS driver that milestone 1068 (the
  kernel turns interrupt remapping on where an IOMMU offers it) builds in its step 4. One driver
  serves both milestones, and this milestone builds neither a second ITS driver nor GICv2m. argon
  has no ITS; its root complex's own MSI controller joins this milestone as step 5 (door A).
- riscv64: MSI goes through the AIA (APLIC and IMSIC, `-machine virt,aia=aplic-imsic`), which
  replaces the PLIC path. It is the same driver milestone 143 (silicon IOMMU) lists, because an
  RVA23 part does not speak PLIC.
- Shared lines stay open: an intid routing to a small set of rendezvous, each woken by an
  interrupt. nife builds them only if a supported board proves to have no usable MSI controller.
  Both owned boards have one ([what the two boards have](#what-the-two-boards-have)), and door B
  ruled out shared lines on argon. The question stays open.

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
| root complex | one controller (`nvidia,tegra210-pcie`), two root ports, both enabled on the developer kit: port 0 on lanes 0 to 3, port 1 on lane 4 (read) | two PLDA XpressRICH ports in StarFive glue (`starfive,jh7110-pcie`) |
| behind the ports | port 0: the x4 slot (recalled from the developer kit's specification; the tree names no slot). Port 1: the tree names no device; recalled as the carrier's Realtek gigabit Ethernet controller, not confirmed | port 0: the VL805 USB controller; port 1: the M.2 slot, per [notes/jh7110-pci-express.md](../../notes/jh7110-pci-express.md), not the device tree |
| Linux driver | `drivers/pci/controller/pci-tegra.c` | `drivers/pci/controller/plda/pcie-starfive.c` over `pcie-plda-host.c` |
| BSD driver | FreeBSD `sys/arm/nvidia/tegra_pcie.c` | OpenBSD `sys/arch/riscv64/dev/stfpcie.c` |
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
- Both boards have a usable MSI controller, so neither meets the condition the shared-line rule
  names.
- argon meets the problem this milestone exists for at once. The four-line swizzle does not
  describe it, since every INTx of both ports arrives on one SPI. Two PCI drivers on argon share
  that line however their device numbers fall, and the refusal leaves argon one INTx driver.
- argon has no PCIe yet. Milestone 127 (the seL4 machine: a Jetson TX1) owns its first byte over
  serial, and milestone 803 (argon boots the aarch64 kernel) ends at a boot rehearsed under QEMU.
  No milestone brings up the Tegra210 controller: the pads and PHY, clocks, resets, regulators, the
  AFI and link training. radon has that milestone, milestone 163 (the JH7110's PCIe root complex);
  argon has none.
- radon does not meet it with the devices it has. Each port has its own PLIC source and one
  device, so the VL805 and an M.2 drive never share a line. The NVMe path there polls today
  ([notes/jh7110-pci-express.md](../../notes/jh7110-pci-express.md)).

## Hardware the ITS and AIA steps serve

Steps 2 and 3 serve the hardware in [the hardware appendix](1065-several-drivers-share-an-interrupt-line/hardware.md).
An ITS comes with QEMU `virt` on GICv3, RK3588 boards, the CIX P1, NXP's i.MX 95 and Jetson Thor.
Cloud guests add one more, under milestone 88 (nife on rented silicon). The AIA comes with QEMU
`virt` and the SpacemiT K3, milestone 143's board.

nife's aarch64 runners default to a GICv2 under TCG, which QEMU pairs with a GICv2m and no ITS. So
step 2 under QEMU also needs an aarch64 runner leg on GICv3 (`NIFE_GIC=3`).

The appendix also lists the boards with neither, and three shapes of MSI controller. One
translates (ITS, IMSIC). One is a doorbell with one root source per vector. One sits in the root
complex and funnels many vectors onto one line, as on argon and radon.

## Prior art

Linux makes each vector behind such a controller an interrupt of its own in a nested domain, and
chains a handler on the wired line (`tegra_pcie_msi_irq`). On radon it chains two levels: an event
domain for the bridge's local status (`plda_handle_event`), then the MSI domain below it
(`plda_handle_msi`). FreeBSD's design is the same: `tegra_pcib_msi_attach` registers each of the 256
vectors as its own interrupt source (`intr_isrc_register`), so the AFI is a full interrupt
controller to the rest of the kernel. OpenBSD's `stfpcie.c` keeps a table of 32 handlers inside the
driver and calls each from its one handler. All three keep the demultiplexer in the kernel. Door B
ruled otherwise.

Microkernels hand this to user space (recalled, not re-read). seL4 delivers the wired line to one
user-level driver through a notification, and that driver reads the status words and signals each
device's driver. Zircon does the same with interrupt objects, and its virtual interrupt objects,
which a user-space driver triggers, give each device driver an object of its own to wait on at less
cost than a message per vector. Door B takes this shape.

Where nife differs: its route table keys a rendezvous
by intid, so a vector behind such a controller would need an intid of its own. Door B keeps the
table as it is: a userspace program owns the wired line, so no such vector enters it.

## The work, in order

1. The refusal. Built 2026-12-01 (UTC) in nifeos/nife#4273, merged as
   nifeos/nife@1bf6fa8e5386266394fc455841bdbbc7cac31607. `sched::bind_interrupt` answers
   `InterruptLineHeld` when a live rendezvous other than the caller's holds the line, and the
   first driver keeps it. A held line comes free when the thread that owns it leaves the thread
   table. §334 (one driver holds an interrupt line) records the semantics, and both names are
   provisional. The PCIe entropy service on a shared INTx line binds none and polls
   (`notes/entropy.md`). A kernel test on all three architectures binds two rendezvous to one
   line, sees the second refused and the first still woken, and binds again after the owner exits.
2. On aarch64, `alloc_msi_vector` allocates through 1068's ITS driver and then answers `Some`.
   Under QEMU this needs an aarch64 runner leg on GICv3 (`NIFE_GIC=3`), since the default GICv2
   machine has no ITS. RK3588, CIX P1 or a cloud guest later.
3. The AIA on riscv64 behind `alloc_msi_vector`. Built 2026-12-03 (UTC) in nifeos/nife#4341, merged
   as nifeos/nife@13d340abcf287ab1a070198e4ca76ca11c3aa5ab, under QEMU `virt,aia=aplic-imsic`
   (`NIFE_AIA=1`); the PLIC stays the runner's default. Each PCI function gets a vector of its own,
   an IMSIC identity above the wired sources. A function left without a vector is refused, not bound
   to an INTx line. CI runs the riscv64 suite on it (`rv64+aia` in `script/cpu-matrix`), where the
   e1000e test shows a function's own MSI arriving. Every name is provisional. The K3 under
   milestone 143.
4. A system test on aarch64 and riscv64 in which two PCI functions that swizzle onto one INTx line
   each receive their interrupts on their own vectors.
5. On argon, the AFI's MSI controller (door A, a maintainer ruling, provisional). A userspace
   program owns SPI 99 (door B), binds it as any driver binds a line, reads the eight status words
   and wakes each set vector's driver over ordinary IPC. The kernel's interrupt path, route table
   and binding call stay as they are, and no Tegra-specific code enters the kernel. It waits on
   milestone 127, milestone 803 and a Tegra210 PCIe bring-up milestone that does not exist yet.
6. A held line comes free when its `Interrupt` object dies, the seL4 and Zircon shape (§334 (one
   driver holds an interrupt line), option E). The `Interrupt` capability names a kernel object
   retyped from a region, with a generational name, in place of a bare intid. The line frees when
   the last capability to that object goes, which in nife is when its owner reclaims the region,
   since a capability has no copy count (§16 (object revocation)). A stale `Interrupt` capability
   then stops working. It replaces step 1's owner-thread rule.

Effort, all guesses: step 2 S, and S again for the GICv3 runner leg, on top of the ITS driver that
1068's step 4 carries. The AIA L to XL. With MSI first, the runner move to virtio-pci totals XL.
Step 5 is M: the userspace program S to M and the AFI part S, with no kernel code. The Tegra210
bring-up it waits on is L on its own, counted in door A. Step 6 is unsized: it adds a kernel object
kind and changes what a capability names (§10 (process model: capability-based, microkernel)), and
its lane sizes it before it starts.

## Doors

**A. Where argon's MSI controller lives.** Ruled by the maintainer, 2026-12-01 (UTC), provisional
(a two-way door): step 5 of this milestone.

In plain terms: a PCI device signals either by raising a wire or by writing a short message to a
memory address, an MSI. argon's PCI controller catches those messages itself and tells the
processor over one wire, so something has to ask the controller which device spoke. That work pays
only once argon runs nife and its PCI ports work, and neither holds yet.

Step 5 waits on milestones 127 and 803 and on a Tegra210 PCIe bring-up milestone that does not
exist yet; a lane writes that block first, as milestone 163 is for radon. argon is the one owned
board that meets the problem this block's file name states, several drivers sharing an interrupt
line. Its cost is step 5's M plus the bring-up's L. A milestone of its own, or no build at all,
was not taken.

**B. How the kernel names a vector behind a controller that funnels many onto one line.** Ruled by
the architect, 2026-12-01 (UTC): a userspace program does.

In plain terms: nife's kernel wakes a driver by looking up a number, one per interrupt source. On
argon, 256 possible messages arrive on one wire, so something has to read which message came and
wake the right driver. A program outside the kernel does that.

A userspace program owns the wired line (SPI 99 on argon) and binds it as any driver binds a line
today. It reads the controller's status words and wakes each device's driver over ordinary IPC. The
kernel's interrupt path, route table and binding call stay as they are, and no Tegra-specific code
enters the kernel.

- It adds no kernel code. That is the stricter choice: moving to a kernel demultiplexer later only
  adds code, while the reverse would remove it.
- It fits milestone 1064 (PCI enumeration leaves the kernel). The PCI bus server can own the whole
  AFI register block, so the shared-register-block problem of a kernel demultiplexer does not
  arise.
- The cost is one extra hop per interrupt. radon's EL0 IPC round trip measures about 6,222 cycles
  ([milestone 101 (the L4 calibration, read from the IPC number that pays for the
  trap)](0101-el0-ipc-calibration.md)); argon's is unmeasured. A driver can batch events per
  wakeup, as Linux NAPI does.

The kernel demultiplexer (a range of intids above the root controller's sources) and the shared
lines the rule describes, where every rendezvous on a line wakes and checks its own device, were
not taken. The second fails done-when 1, since no vector is a driver's own.

**C. radon's bridge MSI.** Ruled by the maintainer, 2026-12-01 (UTC), provisional: not in this
milestone.

In plain terms: radon's two PCI ports each have their own wire to the processor and one device
each, so no two drivers contend for a wire today. Its controllers can send messages too, but
nothing needs them while the NVMe driver checks the drive by polling instead of waiting for an
interrupt. A milestone that moves the NVMe path from polling to interrupts takes it.

## Done when

1. On aarch64 and riscv64, two PCI drivers whose functions swizzle onto one INTx line each receive
   every interrupt their device raises on their own MSI vector, and a system test shows it on both
   architectures.
2. The kernel refuses a second driver's bind on a line that already has one, the first keeps
   receiving its interrupts, and a test asserts both. Step 1 meets it.
3. The existing PCI and virtio gates pass on every architecture, with no test weakened.
4. `script/fastpath-footprint` reports no change.
5. On argon (door A), two PCI drivers each receive every interrupt on their own AFI
   vector, shown on the board. Which two devices is unknown: the x4 slot takes one card, and nife
   has no driver for the device recalled on the x1 lane. The step's lane names both before it
   starts.

## Follow-on

- **Outstanding.** Steps 2, 4, 5 and 6. Read against nife main at nifeos/nife@13d340ab:
  `alloc_msi_vector` still answers `None` on aarch64, and on riscv64 with a PLIC, and no `Interrupt`
  kernel object exists. Step 4 waits on step 2.

## Index row

On aarch64, and on riscv64 with a PLIC, every PCI function takes one of four INTx lines, and a line routes to one
driver; the kernel refuses a second driver's bind on a held line. This milestone then replaces the lines with MSI: the GICv3 ITS on aarch64 and the AIA on riscv64. Neither owned
board has either; argon's root complex has its own MSI controller, proposed as a later step. Any PCI
driver on those architectures needs it, and the runners' move to virtio-pci waits on it.
