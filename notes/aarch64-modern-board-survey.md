# A modern aarch64 board for nife's first ARM machine

*Name: provisional, minted 2026-10-21 (UTC) by survey/aarch64-modern-board.*

*Name provisional (`aarch64-modern-board-survey`), per the rule that a lane ships a provisional name
and says so. Surveyed 2026-10-21 (UTC) and checked again on 2026-12-08 (UTC); the appendices give
the read date of every claim, prices and stock included.*

This survey asks which aarch64 board nife should own when the board is chosen for modern features
rather than for the seL4 comparison. [The seL4-comparison survey](aarch64-board-survey.md) answers
the other question, and its deciding criterion (silicon under seL4's published numbers) is not used
here. seL4's support tier is still scored, so the cost of separating the two questions is visible.

The evidence is in appendices, each with a URL and a read date on every claim. This page
carries the scoring and the recommendation. It records no choice: an architect picks the board.

- [Arm cores and seL4 support](aarch64-modern-board-survey/cores-and-sel4.md): per-core features
  from Arm's TRMs, and seL4's tiers read from its own trees.
- [Raspberry Pi 5 and RK3588 boards](aarch64-modern-board-survey/pi5-and-rk3588.md).
- [Radxa Orion O6](aarch64-modern-board-survey/orion-o6.md).
- [Other CIX P1 boards, MediaTek Genio, NXP i.MX 95, TI and Qualcomm](aarch64-modern-board-survey/cix-genio-nxp-qualcomm.md).
- [Jetson, DGX Spark and Ampere](aarch64-modern-board-survey/jetson-and-ampere.md).
- [ARM servers and cloud bare metal](aarch64-modern-board-survey/server-and-cloud.md): Graviton,
  Oracle, Google, Azure, Grace rentals, and buyable Ampere servers.

## What the criteria are for, traced to the tree

- The IOMMU on the DMA path. nife confines drivers, and a confined driver whose device can DMA
  anywhere is not confined. The kernel already drives an SMMUv3 (notes/iommu.md: the SMMUv3 walks
  the same VMSAv8-64 format `Mapper` builds, found as a device-tree node by `memory::smmu_region`).
  So the question per board is which DMA masters sit behind an SMMUv3, read from the Linux device
  tree's `iommus` and `iommu-map` properties or the ACPI IORT. An MMU-500 (SMMUv2) or a vendor IOMMU
  is a new driver, not a proving run.
- The GIC. The kernel speaks GICv2 and GICv3 (milestone 227 (a GICv3 driver)). An ITS is what turns PCIe MSIs into
  LPIs, so a board with PCIe devices and no ITS keeps nife on wired or vendor-bridged interrupts.
- Architecture level. Armv8.1 brings VHE and LSE atomics, and v8.1 to v8.2 bring PAN. PAC and BTI
  (v8.3 and v8.5) harden control flow, MTE (v8.5) tags memory, and SVE2 is Armv9's vector set.
  The standing preference is to require newer features rather than carry paths for old boards.
- Boot. A board that follows Arm SystemReady (UEFI, with ACPI or a device tree, and BSA/SBSA) needs
  less board-specific code. Upstream TF-A and mainline U-Boot or EDK2 decide whether the firmware
  can be rebuilt and read.
- Debug and measurement. A serial console a person or `script/board-console` can read, and a PMUv3
  cycle counter that firmware leaves to EL1 (milestone 74 (cycle counters) reads `PMCCNTR_EL0`).
- Peripherals. PCIe, NVMe, xHCI and Ethernet are what make the board a computer rather than a
  console.

## The scorecard

PAC, BTI, MTE and SVE2 are read from each core's Arm TRM; "MTE" in the core does not mean the SoC
enables it. SMMU coverage is what the upstream or vendor device tree describes. The seL4 tier is
read from seL4's own trees.

| board | cores, level | PAC/BTI/MTE/SVE2 | GIC, ITS | SMMUv3 coverage | boot | seL4 tier | price, stock |
|---|---|---|---|---|---|---|---|
| Radxa Orion O6 (CIX P1) | 8x A720 + 4x A520, v9.2 | yes/yes/setup option, unconfirmed on 64 GB/yes | GIC-700 (v3, v4 frames), ITS | 3 instances in silicon; shipping DT and IORT enable only the media one, so PCIe, USB and GMACs are untranslated; mainline DT has no SMMU node | SystemReady SR v2.5; UEFI at EL2, ACPI or built-in DT by a setup switch; CIX EDK2 and TF-A forks, some binaries closed | none | $226.90 to $476.90 at Arace, every variant sold out, no lead time |
| Ampere Altra (Thelio Astra, ADLINK AADP) | Neoverse N1, v8.2 | no/no/no/no | v3, ITS | one per PCIe root complex, all RIDs; USB and NICs are PCIe devices | SystemReady SR (AADP, Mt. Jade); UEFI open in edk2-platforms; TF-A and SCP signed binaries | none | Thelio from $4,099, in stock; AADP $5,794, "available soon" |
| Radxa Rock 5B+ / Orange Pi 5 Plus (RK3588) | 4x A76 + 4x A55, v8.2 | no/no/no/no | GIC-600 (v3), 2 ITS, non-shareable erratum | all 5 PCIe root complexes (NVMe, RTL8125 NICs, a PCIe xHCI card); not on-die USB, eMMC, SATA, GMAC (a posted series would add GMAC, SATA and one USB3) | upstream TF-A BL31 (DRAM init blob), mainline U-Boot, community EDK2 | none (rk3399, rk3568 nearest) | 5B+ sold out everywhere checked; OPi 5 Plus 16 GB $390 in stock (orangepi.net), about $354 at Amazon |
| NXP i.MX 95 (FRDM, EVK) | 6x A55, v8.2 | no/no/no/no | v3, ITS | MMU-700: USB, PCIe, NETC; not uSDHC or eDMA; node disabled in mainline | upstream TF-A and U-Boot (ELE blob); no UEFI | none (i.MX 93 runs sel4test) | FRDM-PRO about $300 to $315, pending stock; 15-week lead |
| Jetson AGX Thor | 14x Neoverse V3AE, v9.2 | yes/yes/unknown/yes | v3, ITS | PCIe per RID; USB and Ethernet not yet in mainline DT | NVIDIA edk2-nvidia UEFI (open); no upstream TF-A or U-Boot | none | $5,499; no US retailer page found |
| Jetson Orin Nano Super | 6x A78AE, v8.2 + PAC | yes/no/no/no | v3, no ITS node | MMU-500 (SMMUv2); one stream ID per PCIe controller | edk2-nvidia UEFI; no upstream TF-A for T234 | none (Orin PR open since 2023) | $399, backorder |
| Raspberry Pi 5 | 4x A76, v8.2 | no/no/no/no | GIC-400 (v2), no ITS | none on PCIe, USB, Ethernet or SD | TF-A rpi5 (minimal); stock spin-table; not SystemReady | builds only (no Foundation hardware) | 4 GB $110, 8 GB $175, in stock |
| MediaTek Genio 1200/700/510 | A78 + A55, v8.2 | no/no/no/no | v3, no ITS | MediaTek M4U on PCIe only; vendor IOMMU, not SMMUv3 | U-Boot; TF-A only in a coreboot flow; closed DDR loader | none | NIO 12L $99 sold out; EVKs $1,100 to $1,400 |
| Qualcomm QCS6490 (RB3 Gen 2, RUBIK Pi 3) | Kryo 670, v8.2 | no/no/no/no | v3, ITS disabled | MMU-500 (SMMUv2) on PCIe, USB, UFS, SDHC | partial upstream TF-A (signed BL2), mainline U-Boot | none | RUBIK Pi 3 $179 list |
| DGX Spark (GB10) | 10x X925 + 10x A725, v9.2 | yes/yes/off/yes | not found | not found | closed AMI UEFI | none | $4,699 MSRP, reported out of stock |

Left out of the ranking:

- AmpereOne (v8.6+, SMMUv3.2): the one machine for an individual costs $18,480.
- Snapdragon X Elite: Qualcomm's hypervisor owns the PCIe SMMUv3 unless the machine boots at EL2.
- Snapdragon X2 Elite: from $1,699. NXP LX2160A: an MMU-500 (SMMUv2), from $1,192.80.
- TI AM62 and AM69: no Arm SMMU. RK3688 and RK3668: nothing upstream, no boards.

No board with an SMMUv3 and an ITS under about $1,000 appeared between 2026-10-21 and 2026-12-08.

## The case a fourth board would be bought for

Milestone 241 (what a fourth board would have to be for) is deferred, and one case now shapes it:
a USB host controller on PCIe, confined by an SMMUv3, whose interrupt messages reach a GICv3 ITS.
On aarch64 the ITS does the work of interrupt remapping: it checks each MSI against the sending
device's ID. No machine nife runs on today has both.

| board | PCIe SMMUv3 in front of an xHCI card | its MSIs reach an ITS | how it is described |
|---|---|---|---|
| Orange Pi 5 Plus, Rock 5B+ (RK3588) | yes: `mmu600_pcie` covers every root complex, enabled in mainline; the card goes in an M.2 slot through an adapter | yes, with the RK3588001 non-shareable quirk | mainline DT |
| Radxa Orion O6 (CIX P1) | in silicon only: off in the vendor DT, the firmware's DT and the shipping IORT; nife would turn it on, and a search found nobody who has run it | yes | firmware DT or ACPI; mainline DT has no SMMU |
| Ampere Altra | yes, one SMMUv3 per root complex in Ampere's reference firmware | yes | ACPI only |
| rented Graviton metal | AWS says metal has an SMMU; a search found no USB controller on any instance | ITS from third-party reports only | ACPI only |

Sources: [O6](aarch64-modern-board-survey/orion-o6.md),
[RK3588](aarch64-modern-board-survey/pi5-and-rk3588.md),
[Ampere](aarch64-modern-board-survey/jetson-and-ampere.md),
[rented machines](aarch64-modern-board-survey/server-and-cloud.md).

## No board has everything

Three things almost never come together: Armv9 features, an SMMUv3 in front of every DMA master,
and open upstream firmware.

- The Armv9 boards with PAC, BTI and SVE2 (Orion O6, Thor, GB10) either leave masters out of
  the SMMU's reach or ship firmware nobody outside the vendor can rebuild. The O6's shipping
  firmware leaves every I/O master out.
- The one machine with an SMMUv3 in front of all I/O (Ampere Altra) gets there by having almost no
  on-die I/O: everything is a PCIe device behind a per-root-complex SMMU. Its N1 cores have none of
  PAC, BTI, MTE or SVE.
- The boards with the most open firmware (RK3588 with upstream TF-A and U-Boot, i.MX 95 with
  upstream TF-A and U-Boot) are Armv8.2, and neither covers USB on RK3588 or SD on i.MX 95.
- No board found exposes MTE by default. The Orion O6's firmware source has a setup option for
  it, with one unconfirmed report of tag faults on 64 GB boards and no fix found.
- No vendor documents whether its firmware traps PMU access. Upstream TF-A leaves it untrapped,
  so on RK3588 nife controls it; on the O6, Altra and Jetson it is a bench check.
- None of the modern candidates has any seL4 platform. seL4's aarch64 tree has no SMMUv3 driver
  at all (its only SMMU driver is SMMUv2, on TX2). Choosing for features means the seL4 comparison
  stays on a separate machine, whichever one milestone 127 (the seL4 machine) settles on.

## Server hardware and cloud bare metal

Server Arm parts are the most standardized platforms (UEFI, ACPI, SBSA). A rented one also needs a
custom-OS boot, a serial console, a bench-hour cost and a reset for a hung instance. Evidence:
[the server appendix](aarch64-modern-board-survey/server-and-cloud.md).

- Every rentable machine describes itself by ACPI, never a device tree. AWS says Graviton2-and-newer
  metal has an SMMU and virtualized instances do not. On Altra, Ampere's reference firmware builds
  one SMMUv3 per root complex. No other provider says.
- A search found no rentable aarch64 bare metal that offers a USB controller or a way to attach a
  USB device.
- AWS Graviton metal fits nife's needs on paper: UEFI with ACPI, Secure Boot off by default, a
  scriptable EC2 serial console, per-second billing, an API reset, and cores from Armv8.4
  (Graviton3) to Armv9.2 (Graviton5). It is a gate and not a bench, for five reasons:
  - Boot time. AWS says a metal instance can take twenty minutes or more after it starts running
    before it is reachable, so each changed kernel waits that long.
  - Cost. $2.32 per hour (`c7g.metal`) to $8.35 (`c9g.metal-48xl`) (secondary), billed through
    that wait.
  - No desk. It has no UART to wire and no power switch; the serial console and the API reset are
    the only out-of-band paths.
  - Nitro devices only. It offers ENA networking and NVMe storage and no USB, so the USB case above
    cannot run there.
  - ACPI only. nife needs an aarch64 ACPI path (MADT, GTDT, SPCR, IORT) before it boots at all.
- Oracle's bare metal takes no custom image, Azure Cobalt has no bare metal, Google documents
  nothing about C4A metal's GIC, SMMU or custom boot, and Grace rentals show no boot path.
- A bought Altra board with a BMC (ASRock Rack ALTRAD8UD-1L2T, about $1.5k to $2.5k built, partly
  inferred) reaches the Altra isolation story more cheaply than a Thelio. It is still Armv8.2, and
  none of these boards documents Serial over LAN.
- seL4 has no platform for any of them.

What each machine would carry beside the others:

| machine | carries |
|---|---|
| a macOS host (HVF) | the inner loop and the test suite. It is virtual, so it shows no real SMMU, ITS or PMU behavior. |
| an owned board | the daily hardware bench: UART on the desk, a power switch, and the USB case above. |
| rented Graviton metal | a hardware gate: the IORT parser and SMMUv3 code on silicon before a board arrives. It does not replace one. |

The milestones that wait on argon (74, 101, 25, 225 and 201) and whether a rented machine could carry
each are in [their own appendix](aarch64-modern-board-survey/rented-machines-and-waiting-milestones.md).

## Recommendation

Ranked, with the criteria that decided each place:

1. Orange Pi 5 Plus (or a Radxa Rock 5B+ once back in stock). Decided by the case above and by
   open firmware. No other board under $1,000 has mainline Linux describe and enable a PCIe xHCI
   controller behind an SMMUv3 with its MSIs reaching a GICv3 ITS. Upstream TF-A and mainline
   U-Boot both build it, and it is in stock at about $354 to $390 for 16 GB. What it gives up:
   every feature after Armv8.2 (no PAC, BTI, MTE or SVE), the RK3588001 ITS quirk, an M.2-to-PCIe
   adapter for the card, and on-die USB, eMMC and MACs outside any IOMMU. A series posted on
   2026-11-13 would cover the MACs, SATA and one USB3 controller; its review wants firmware to
   program their stream IDs.
2. Radxa Orion O6. Decided by architecture level. It is the only board under $1,000 with Armv9.2's
   PAC, BTI and SVE2, plus MTE behind a setup option. That fits the preference for requiring
   newer features. It ranks below the RK3588 because its SMMU advantage does not ship. Every
   description CIX and Radxa publish leaves the PCIe SMMUv3 off, so nife would turn it on with no
   known prior run. Its firmware is CIX's forks of a 2022 EDK2 and of TF-A, with closed binaries; it
   runs at EL2 and offers ACPI or its own device tree, so nife can bring a tree. Every variant is
   sold out with no lead time. Once the case above runs on an RK3588, the O6 is the board that adds
   Armv9 features to a proven IOMMU path.
3. Ampere Altra, as a Thelio Astra. Decided by isolation and firmware openness. Choose it over both
   if an SMMUv3 in front of every DMA master, from firmware that turns it on, outranks Armv9
   features and $4,099 is acceptable. A server in a tower, it would not test milestone 241's claim
   that a second board within an architecture is cheap.

Rented server hardware does not change that ranking. It adds a step, and it is not a board:

- Keep an owned board first: no rented machine has a USB controller.
- Rent AWS Graviton metal as a gate, not a replacement. One short `c7g.metal` run that records
  the IORT and the IOMMU groups costs about a dollar or two (inferred) and shows which devices sit
  behind the SMMU AWS says is there. Then `c8g.metal-24xl` ($3.83 per hour) if Armv9.0's BTI and
  SVE2 matter. Opening an AWS account is an architect's call.
- Probe Google C4A metal next, and phoenixNAP's Altra ($0.99 per hour) after asking about console
  and custom boot. Skip Oracle, Azure and Grace rentals for the reasons above.
- A bought ALTRAD8UD-1L2T replaces the Thelio as the Altra option, once ASRock Rack confirms
  Serial over LAN.

Not recommended, with the criterion that excluded each:

- Raspberry Pi 5: no IOMMU, and GICv2.
- Jetson Orin: SMMUv2 with one stream ID per PCIe controller, and no ITS.
- Jetson Thor: price, and an immature upstream tree.
- i.MX 95: Armv8.2 on A55s, and its SMMU disabled upstream.
- Genio and QCS6490: a vendor IOMMU or SMMUv2.
- DGX Spark: closed firmware, and nothing about its IOMMU published.

## To check before buying an Orion O6

- Whether the PCIe hub's SMMUv3 works when a device tree enables it: translation of an xHCI card's
  DMA at stream ID 0xc100, and why CIX ships it off. Asking CIX or Radxa may answer the second.
- That a UEFI application starts at EL2, and that the firmware's device-tree mode hands over a
  table nife can replace.
- `PMCCNTR_EL0` readable at EL1 and EL0 under the shipped TF-A.
- MTE through the setup option, on the RAM size bought.
- A seller with stock, and the lead time.

## To check before buying an RK3588 board

- That an xHCI card on an M.2-to-PCIe adapter enumerates on the slot's root complex, that
  `mmu600_pcie` translates its DMA, and that its MSIs reach `its1`.
- `PMCCNTR_EL0` and the debug UART at 1,500,000 baud on the board bought.

## BUGS

- The O6's IORT comes from CIX's published source, not a dump from a board; that the shipped
  binary matches the source is inferred.
- A search found no RK3588 or O6 log of an xHCI card on PCIe with the SMMU translating.
- The SystemReady SR claim for the O6 rests on Radxa's certificate PDF; Arm's own device list
  returned 404 when read, and Arm has since moved SystemReady to self-declared compliance.
- Altra's on-die I/O is inferred from Ampere's brief listing none, not from a statement that the
  board's USB and NICs sit behind the SMMU.
- Prices marked "(secondary)" come from search snippets; ameriDroid, Amazon and AliExpress refused
  the fetcher. DRAM costs moved every price in 2026; re-check before ordering.
- The NVIDIA Orin and Thor TRMs need a developer login and were not read; their IOMMU facts come
  from the upstream device tree.
- GICv4 on the O6 and RK3588 is inferred from redistributor stride, not read from a GIC TRM.
- The server appendix's BUGS apply: no IORT from any rented machine, and aggregator prices.
