---
status: PARTIAL
raised: 2026-09-03
milestone_dependencies: none
decision_dependencies: unwritten
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 241. What a fourth board would have to be for, and what it must have

This block states the criteria a fourth board meets: what it is for, what it must have, what it
should have, and what it does not need. It chooses no board and recommends no purchase. Whether to
buy one, which one and when are the architect's decision, separate from these criteria and not yet
written up (`decision_dependencies: unwritten`). Criteria can be rewritten at no cost; the money
cannot be recalled, which is why the two are kept apart.

## What it is for

The fourth board is aarch64, and it is for five things no machine nife runs on today can show.

1. **The first aarch64 silicon.** argon, the Jetson TX1 (milestone 127 (the seL4 machine)), is
   awaited and has never booted nife (notes/target-hardware.md). Every aarch64 claim in the tree
   rests on QEMU and on HVF: a real GIC, a real generic timer, PSCI from real firmware, weak memory
   ordering between real cores, and caches that real DMA masters do not snoop for free.
2. **GICv3 with an ITS, and message-signaled interrupts through it.** Milestone 227 (a GICv3 driver)
   is built and has met only QEMU's and HVF's GICv3 (its BUGS: not proven on GICv3 silicon). The
   ITS driver that milestone 1068 (the kernel turns interrupt remapping on where an IOMMU offers it)
   built, `kernel/src/drivers/interrupt_translation_service.rs`, has never met an ITS outside QEMU.
   argon's Tegra210 has no ITS to drive (milestone 1065 (MSI replaces the interrupt lines on aarch64
   and riscv64)).
3. **An SMMUv3 on silicon confining PCIe DMA.** Milestone 16 (real hardware and IOMMU-backed driver
   isolation) built the SMMUv3 driver in emulation, under QEMU's `virt,iommu=smmuv3`. Milestone 143
   (the silicon IOMMU) carries the RISC-V half of that work to silicon and only the RISC-V half.
   xenon's VT-d is the one IOMMU nife has confined a device behind on silicon (§86 (an EL0 NVMe
   driver), verdict `CONFINED-AT-RATE`). argon's SMMU is NVIDIA's own design, which the SMMUv3
   driver cannot drive (milestone 1068). This board is the aarch64 counterpart of 143.
4. **USB with the controller behind the IOMMU.** Milestone 859 (USB mass storage) runs its USB host
   server with the controller confined to one IOMMU domain; its door 4 covers the machine without
   an IOMMU, and this board is the machine with one. That means a PCIe xHCI controller behind the
   SMMUv3, with its interrupt messages reaching the ITS. radon has no IOMMU, and xenon's xHCI sits
   behind VT-d, so neither shows it on aarch64.
5. **NVMe confined.** An NVMe drive behind the SMMUv3, which is the bench boot an NVMe
   proven-on-silicon constant would cite on aarch64. The DesignWare storage and Ethernet services
   and the e1000e's I219 path each carry such a constant (`PROVEN_ON_SILICON`,
   `PCH_PROVEN_ON_SILICON`); the NVMe service carries none.

Two more things the same board can show, if the criteria below allow it, and neither is a reason
to buy one on its own. A second board within an architecture is cheap, or not, which is the
stronger form of fatal risk 9 (the HAL is a fiction): argon, radon and xenon are one board per
architecture, so the tree has never tested it. And cores that are not interchangeable, which fatal
risk 5 (it cannot be made reliable on multicore) has never met.

## What it must have

A board that lacks any of these does not serve the purposes above.

1. **aarch64, at Armv8.0 or later.** radon proves riscv64 and xenon proves x86_64; a second
   machine of either architecture duplicates what they already show for every purpose above.
2. **A GICv3 with an ITS, and the PCIe root complex's `msi-map` pointing at it.** Purposes 2, 4 and
   5 depend on it. A GICv2, or a GICv3 whose ITS is absent or disabled, keeps PCIe on wired or
   vendor-bridged interrupts. A published GIC erratum is acceptable when its workaround is
   published too.
3. **An SMMUv3 in front of the PCIe root complex that carries the drives and cards, described and
   enabled by mainline Linux's device tree.** An SMMU that exists in silicon and is left disabled or
   absent in every published description does not count. Turning it on first would make nife the
   first to run it, so a fault could be nife's driver, the silicon or the description, and the bench
   could not tell which. An SMMUv2 (MMU-500) or a vendor IOMMU is a new driver, not a proving run,
   and does not count either.
4. **A device tree with mainline support, so nife discovers the board as it discovers radon.**
   nife's aarch64 discovery path is a device tree. A board described only by ACPI needs nife's
   aarch64 ACPI path (MADT, GTDT, SPCR and IORT) built first, so ACPI alone does not meet this
   criterion.
5. **PCIe that can take an NVMe drive and a PCIe xHCI controller, each behind the SMMUv3.** One slot
   shared in turn is enough: an M.2 M-key slot with an M.2-to-PCIe adapter for the card meets it.
6. **Firmware that enters a payload at EL2, with PSCI to bring up the other cores.** The kernel's
   boot path starts at EL2 (milestone 227's EL2 step in `boot.s` is the part QEMU cannot prove).
7. **A UART on the board, reachable on the bench, and power the bench can switch.** A machine with
   no serial port cannot say anything (milestone 243 (a machine with no serial port cannot say
   anything)), and `script/board-console` reads the UART. Power the bench can switch is what resets
   a hung board without a person.
8. **Published errata for its cores, GIC and SMMU**, from the vendor or in Linux's
   `Documentation/arch/arm64/silicon-errata.rst`. An unpublished erratum on the bench looks
   exactly like a nife bug.
9. **In stock at a stated price, no more than $1,000 with the adapter, the power supply and the
   UART cable.** A board a stranger can buy is the one that tests whether a second board is cheap.
   The ceiling is the maintainer's provisional figure, and the purchase decision may move it.

## What it should have

Each of these makes the board more useful, and none is a reason to refuse one that meets every
must-have.

- **Two PCIe slots behind the SMMUv3, so the NVMe drive and the xHCI controller are in place at
  once.** Two masters in separate domains on one boot is the isolation test itself; one slot
  shared in turn shows each confined but never shows them apart.
- **Open upstream firmware: upstream TF-A and mainline U-Boot or EDK2, rebuildable from source.** It
  decides whether a fault below nife can be read and fixed. A DRAM training blob ahead of them is
  acceptable.
- **Asymmetric cores**, for fatal risk 5's harder case (above).
- **A PMUv3 cycle counter that firmware leaves to EL1**, for milestone 74 (cycle counters).
  Upstream TF-A leaves it untrapped; a vendor firmware is a bench check.
- **Identity `iommu-map` and `msi-map`.** nife's SMMUv3 bring-up and its ITS read the requester id
  as the stream id and the device id (`kernel/src/iommu.rs`,
  `kernel/src/drivers/interrupt_translation_service.rs`). A board with other maps costs a small
  change, not a refusal.
- **An ACPI description (MADT, IORT) as well**, as a second discovery path once nife reads ACPI on
  aarch64. It is the lesser path here.

## What it does not need to give

- **A RISC-V IOMMU.** Milestone 143 owns that board.
- **PAC, BTI, MTE or SVE2.** No milestone uses them. A board that has them gains nothing under
  these criteria, and one that lacks them loses nothing.
- **A second x86_64 machine.** UEFI boot from a USB stick (milestone 87 (the x86_64 bare-metal
  machine)) already reaches x86_64 machines in hand; milestone 243 is what they wait on.
- **Accelerated testing on a macOS host.** HVF needs a GICv3, and milestone 227 restored it.
- **The seL4 comparison.** That is argon's, under milestone 127.

## How the surveyed candidates measure

From notes/aarch64-modern-board-survey.md and its appendices, read 2026-12-08. "yes" means the
survey found it; "check" means the survey found nothing against it and a bench run decides; a
blank in the survey is "not found". Columns 2 to 9 are the must-haves above; the last three are
wants.

| board | 2 GIC ITS | 3 SMMUv3, mainline | 4 DT | 5 NVMe, xHCI | 6 EL2, PSCI | 7 UART | 8 errata | 9 stock, price | two slots | open firmware | asymmetric |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Orange Pi 5 Plus (RK3588) | yes, RK3588001 workaround in Linux | yes, `mmu600_pcie` | yes | yes, sharing the M.2 M-key slot | yes (check EL2) | yes, 3-pin header | yes | yes, $390 | no | yes, DRAM blob | yes |
| Radxa Rock 5B+ (RK3588) | yes, as above | yes | yes | yes | yes (check EL2) | yes, 40-pin header | yes | no, sold out | yes, two M.2 | yes, DRAM blob | yes |
| Radxa Orion O6 (CIX P1) | yes | no: off in every description, absent from mainline | firmware's own DT; mainline has no SMMU node | yes | yes | yes | not found | no, sold out | yes, x16 and M.2 | partly: CIX forks, closed binaries | yes |
| Ampere Altra (Thelio Astra) | yes | not in a DT: ACPI only | no | yes | yes (check EL2) | not found | not found | no, from $4,099 | yes | partly: signed TF-A and SCP | no |
| NXP i.MX 95 | yes | no: MMU-700 node disabled in mainline | yes | check | yes (check EL2) | check | check | no, 15-week lead | check | yes, ELE blob | no |
| Jetson AGX Thor | yes | PCIe described, per requester id | check | check | check | check | check | no, $5,499 | check | partly: edk2-nvidia, no upstream TF-A | no |

These fail at criterion 2 or 3 and are not measured further: Raspberry Pi 5 (GICv2, no IOMMU),
Jetson Orin Nano (SMMUv2, no ITS node), MediaTek Genio (a vendor IOMMU, no ITS), Qualcomm QCS6490
(SMMUv2, ITS disabled) and DGX Spark (neither its GIC nor its SMMU found, closed firmware). Rented
Graviton metal is not a board: no UART on a bench, no USB controller and ACPI only, so it fails 4, 5
and 7. It can still serve as a gate for SMMUv3 code before a board arrives, which the survey
describes.

On the survey's evidence the RK3588 boards are the only family that meets criteria 2 to 8, and of
them only the Orange Pi 5 Plus is in stock. The O6 meets everything but criterion 3, and would meet
it the day a published description enables its PCIe SMMU and someone has run it. That is a
measurement, not a recommendation; the purchase is the architect's.

## Follow-on

- **Outstanding.** The purchase: whether to buy a fourth board, which and when. It is the
  architect's decision and is not written up; checked 2026-12-08 against design/decisions/,
  which holds no section on it.

## BUGS

- Criterion 9's ceiling is a figure, not a derivation. It is set so that a board a stranger would
  own passes and a server tower does not.
- Milestone 143's block says this block holds the call on buying its RISC-V board. Under these
  criteria it does not: the RISC-V IOMMU board is 143's own.
- Nothing checks these criteria against a board automatically. A person rereads this block when
  the survey changes.

## Index row

The criteria a fourth board meets: aarch64 silicon with a GICv3 ITS, an SMMUv3 that mainline
enables in front of PCIe, a mainline device tree, room for an NVMe drive and a PCIe xHCI card,
EL2 entry, a bench UART and published errata, in stock under $1,000; the purchase stays the
architect's.
