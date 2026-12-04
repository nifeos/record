---
status: WORKING
raised: 2026-12-01
---
# 7. Every virtio driver is confined by an IOMMU, and the kernel mediates none

*The number and the slug are this lane's and provisional; calef names things.*

§332 (whether the virtio drivers leave kernel mediation) chose the end state. Every virtio driver
reaches its device through the direct grant behind an IOMMU, on every architecture, and the kernel
loses the `VirtualIo` object kind. This journey is the work that gets there.

A person boots nife under QEMU on aarch64, riscv64 or x86_64. Every virtio device the machine
offers is a PCI function behind the machine's IOMMU: the SMMUv3, `riscv-iommu-pci` or
`intel-iommu`. A driver process outside the kernel drives each one. It sets up its own queues,
writes its own ring addresses and rings its own doorbell with one store. Each device's interrupts
arrive on MSI vectors of its own. The kernel validates no descriptor, and holds no `VirtualIo`
object, shadow ring or `NOTIFY` method. A driver that aims its device at memory outside its region
meets an IOMMU fault, and the rest of memory stays intact.

## Why the order is this one

The runners cannot move first. On aarch64, and on riscv64 with a PLIC, every PCI function takes one of four INTx
lines, and a line routes to one driver. Moving the boot disk, the test disks, the NIC and the
entropy source onto PCI before MSI lands would put two drivers on one line, and one of them would
never wake. So MSI comes before the move, and the move comes before anything leaves the kernel.

Interrupt remapping is on the path for a second reason. A direct driver chooses every address its
device writes, so it can aim a buffer at the interrupt controller's message address. The IOMMU's
DMA domain does not stop that write on every machine: on VT-d the interrupt address range bypasses
DMA remapping (recalled from the VT-d specification, not re-read). Interrupt remapping makes such a
write name only the vectors the function holds. The mediated grant refuses that buffer at `NOTIFY`
today, so the direct grant takes remapping as its replacement.

| step | milestone | decision | what this step needs |
|---|---|---|---|
| 1 | 1062 | | step 7's direct grant: the `driver_process_contract` handoff, the starter's carve-out and the direct disk on all three architectures, then the direct escape test and the measurement of a mediated against a direct `NOTIFY` |
| 2 | 1202 | | direct transports for the keyboard, display, entropy and network drivers, and every PCI starter granting through `choose` |
| 3 | 1066 | | IOMMU device tables on aarch64 and riscv64 that hold every function the moved runners attach |
| 4 | 1068 | | step 4: the GICv3 ITS driver on aarch64, which step 6 allocates MSI through |
| 5 | 1065 | | step 1: the kernel refuses a second driver's bind on an interrupt line, so a shared line fails loudly while steps 6 and 7 land |
| 6 | 1065 | | step 2: MSI through the ITS on aarch64, and a GICv3 system-image leg under QEMU |
| 7 | 1065 | | steps 3 and 4: the AIA on riscv64, and the system test in which two functions on one INTx line each receive their own MSI |
| 8 | 1068 | | interrupt remapping on each architecture: VT-d and AMD-Vi on x86_64, the MSI page table in flat mode on riscv64, the ITS on aarch64, and step 5's forged-MSI test on all three |
| 9 | 1203 | | the aarch64 and riscv64 runners attach every virtio device as a PCI function behind their IOMMU, and boot from it |
| 10 | 1204 | | every test that asserts a mediated refusal is rewritten against the IOMMU or retired, with no confinement test lost |
| 11 | 1205 | | the `VirtualIo` object kind, its four methods and its transport leave the kernel and `moho_abi`, and nife's pin follows |

The slices of steps 1, 3, 4 and 5 are built, and so are step 7's AIA and step 8's x86_64 half.
Step 2 has the four hand-over starters left. Steps 6 and 9 to 11 are not started, nor is step 7's
two-function test, nor step 8 on riscv64 and the aarch64 forged-MSI test. The critical path is
step 6, then step 7's test, step 9, step 10 and step 11; step 2 must join it before step 9.

Step 2 runs beside steps 6 to 8, since x86_64 needs no MSI work and the PCI functions on the
other two runners already sit behind an IOMMU. Step 6 comes before the aarch64 half of step 7's
test. Step 8 does not wait on step
9, and step 9 waits on steps 2, 3, 6 and 7. Step 10 waits on step 9, and step 11 comes last. Steps
4 and 8 both cite milestone 1068 (the kernel turns interrupt remapping on where an IOMMU offers
it), and steps 5 to 7 cite 1065, so `script/journeys` prints one status for several slices. The need
text says which slice each step reads.

Step 11 crosses repositories. The four methods leave `nifeos/moho_abi` first, through its own
pull request, and nife's pin moves to the landed commit in a separate one that removes the kernel
side.

## Effort

The record holds these estimates, each a guess where it says so. Step 6 is S, and S again for the
GICv3 system-image leg. Milestone 1065 (MSI replaces the
interrupt lines on aarch64 and riscv64) puts the whole runner move at XL with MSI
first. Step 8 was L in total, a guess, with step 4 in it. Steps 2, 9, 10 and 11 carry line counts measured
at nife main 7a5013d41, in their own blocks, and effort guesses beside them.

## What "done" looks like

Every step above at `BUILT`. `grep -rn VirtualIo kernel/` in nife finds nothing, and
`moho_abi` has no `virtual_io` module. Every virtio device the three runners attach is a PCI function
that an IOMMU confines, driven direct. The aarch64 and riscv64 runners each keep one virtio-mmio
device, and the boot reports it unconfined and starts no driver for it. A test aims a direct driver
at memory outside its region and watches the IOMMU fault it, and the forged-MSI test passes on all three
architectures.
