# CIX P1, MediaTek Genio, NXP i.MX 95, TI and Qualcomm boards, for the modern aarch64 board survey

Appendix to [the modern aarch64 board survey](../aarch64-modern-board-survey.md).

Read 2026-10-21 (UTC) unless marked. Per-core features (VHE, LSE, PAN, PAC, BTI, MTE, SVE, PMU)
come from Arm's technical reference manuals and live in [cores-and-sel4.md](cores-and-sel4.md).

Device tree (DT) evidence is cited at pinned commits:

- `L:` is `https://github.com/torvalds/linux/blob/a804c5742bff224d4cb4d25dd383554d598be32b/arch/arm64/boot/dts/` (Linux 7.3-rc).
- `T:` is `https://github.com/ARM-software/arm-trusted-firmware/blob/552f249c7313c5888955e8e57ca348f8ccfd88a9/` (TF-A).
- `U:` is `https://github.com/u-boot/u-boot/blob/62c9805d8d57cad407f0295879cc9a6182da464a/` (U-Boot).
- `M:` is `https://github.com/torvalds/linux/blob/a881f0a88e12fc971c84ea699875540ecc3681e0/arch/arm64/boot/dts/` (Linux 7.4-rc6, the top of `master` on 2026-12-08).

An IOMMU covers a master only if the master's node carries `iommus`, or its PCIe host carries
`iommu-map`. A master with neither does untranslated DMA as far as the OS is told. GIC versions
read from redistributor stride are marked "(inference)". A stride of 0x20000 per CPU is the GICv3
two-frame layout; 0x40000 means the GICv4 vLPI and vSGI frames are present.

An MTE-capable core is not enough for MTE. The memory system must provide tag storage, and
firmware must enable it (SCR_EL3.ATA and a tag carve-out).

## Radxa Orion O6 (CIX P1 CD8180)

[The Orion O6 appendix](orion-o6.md) carries the O6: its SMMU coverage, boot path, MTE, firmware,
mainline status, price and stock.

## Other CIX P1 boards

Read 2026-10-21 and 2026-12-08 (UTC), as marked. No CIX P1 board and no P1 successor announced
after 2026-10-21 was found.

- Radxa Orion O6N uses the CD8160: A720 at 2.6 GHz, 2.5GbE instead of 5GbE, Nano-ITX, EDK2 UEFI. https://www.cnx-software.com/?p=158462 (secondary, read 2026-10-21)
- Mainline has no O6N DTS; M:cix/ holds only `sky1-orion-o6.dts` and `sky1-xcp.dts`. SystemReady for the O6N: not found. (read 2026-12-08)
- O6N price: Arace pre-order, 16 GB $329, 24 GB $489, 32 GB $649, every variant sold out. https://arace.tech/products/radxa-orion-o6n (read 2026-12-08)
- O6N stock: Radxa staff said on 2026-01-09 that a new batch would cost more because of DRAM prices. https://forum.radxa.com/t/when-will-new-stock-of-orion-o6n-be-available/30070 (secondary, read 2026-12-08)
- O6N China launch: 1,499 to 1,599 yuan. https://www.ithome.com/0/888/873.htm (secondary, read 2026-10-21)
- Orange Pi 6 Plus: launched at $199 for 16 GB (2025-10); a comparison site lists 32 GB at $669. https://www.cnx-software.com/2025/10/15/orange-pi-6-plus-cix-p1-sbc-64gb-lpddr5-45-tops-ai-performance/ (secondary, read 2026-12-08); https://sbc.compare/cix-p1 (secondary, page dated 2026-09-29, read 2026-12-08)
- Orange Pi 6 (CD8180, June 2026): $239 to $569 at launch; the comparison site lists 16 GB at $359. https://www.cnx-software.com/2026/06/25/orange-pi-6-cix-cd8180-12-core-arm-sbc-gets-2-5gbe-networking-smaller-form-factor-drops-battery-support/ (secondary, read 2026-10-21); https://sbc.compare/cix-p1 (secondary, read 2026-12-08)
- Minisforum MS-R1, a P1 mini PC: $503 for 32 GB, up to $695.90 for 64 GB with 1 TB, at launch. https://www.cnx-software.com/2025/11/11/500-minisforum-ms-r1-arm-linux-ai-mini-pc-features-cix-cp8180-12-core-soc-up-to-64gb-lpddr5x/ (secondary, read 2026-12-08)
- These share the O6's CPU, GIC and IOMMU. Each vendor builds CIX's BIOS; whether any vendor's build enables the PCIe SMMU is not found.

## MediaTek Genio

All Genio parts below use A78 + A55 cores (Armv8.2), a vendor M4U IOMMU rather than Arm SMMU, and
a 16550-type UART (`mediatek,mt6577-uart`) with the console at 921600. GIC is `arm,gic-v3` with
no ITS. UEFI, ACPI and SystemReady: not found.

| part | cores | IOMMU coverage | boot | board price |
|---|---|---|---|---|
| Genio 1200 (MT8395) | 4x A78 2.2 GHz + 4x A55 2.0 GHz | PCIe via `iommu-map`, multimedia; Ethernet, xHCI/MTU3, MSDC, UFS have no `iommus` | mainline U-Boot defconfig; closed DDR loader | NIO 12L $99, sold out; EVK not found |
| Genio 700 (MT8390) | 2x A78 2.2 GHz + 6x A55 2.0 GHz | PCIe via `iommu-map`; Ethernet, xHCI, MMC uncovered | BootROM, closed DDR loader, U-Boot SPL, BL31, OP-TEE, U-Boot | EVK EUR 1,135.99, 13 to 16 weeks |
| Genio 510 (MT8370) | 2x A78 + 4x A55, 2.0 GHz | as Genio 700 | as Genio 700 | EVK not found |
| Genio 720 / 520 (MT8391 / MT8371) | 2x A78 + 6x A55; 2.6 or 2.2 GHz | no Linux DT; not found | U-Boot defconfigs; MT8189 family | 720 EVK about EUR 1,230; NIO 5A not found |
| Genio Pro 5100 (MT8894) | X925 + 3x X4 + 4x A720, Armv9.2 | not found | not found | not found |

Genio 1200 sources:

- CPU, GIC, IOMMU, UART, PMU: L:mediatek/mt8195.dtsi#L57-L192 , #L465-L473 , #L932 , #L1062 , #L313-L438
- Uncovered masters: same file, Ethernet L1301, USB L1394-L1584, MSDC L1430-L1458, UFS L1473; PCIe maps L1611, L1660.
- Specs: https://genio.mediatek.com/genio-1200
- U-Boot: U:configs/mt8395_genio_1200_evk_defconfig ; TF-A documents only the Chromebook flow: T:docs/plat/mt8195.rst
- NIO 12L: https://docs.radxa.com/en/nio/12l ; https://arace.tech/products/radxa-nio-12l
- Canonical-certified Ubuntu, five years of updates: https://www.cnx-software.com/2024/04/11/radxa-nio-12l-low-profile-mediatek-genio-1200-sbc-ubuntu-certification-5-years-software-updates/ (secondary)

Genio 700 and 510 sources:

- DT: L:mediatek/mt8188.dtsi#L66-L201 , GIC #L939 , IOMMU #L1388 , PCIe map #L2025 ; Ethernet L1736, xHCI L1724, MMC L1834-L1861.
- Boot chain and closed loader: U:doc/board/mediatek/mt8188-genio-evk.rst ; TF-A: T:docs/plat/mt8188.rst
- Whether Genio's BL31 is the upstream port or a MediaTek fork: not found.
- Specs: https://genio.mediatek.com/genio-700 ; https://genio.mediatek.com/genio-510
- Price: https://www.digikey.es/en/products/detail/mediatek/GENIO-700-EVK/24633568 (secondary)

Genio 720, 520 and Pro sources:

- https://genio.mediatek.com/genio-720 ; U:configs/mt8391_genio_720_evk_defconfig ; T:docs/plat/mt8189.rst
- Mainline has no `mt8189.dtsi` at the pinned commit (L:mediatek/ listing).
- EVK price: https://www.mouser.bg/c/embedded-solutions/?pg=5 (secondary)
- NIO 5A: https://www.cnx-software.com/2025/05/20/radxa-nio-5a-credit-card-sized-mediatek-genio-520-sbc-showcased-at-computex-2025/ (secondary)
- Genio Pro: https://www.cnx-software.com/?p=166840 (secondary); docs reportedly under NDA.

Genio boards are IoT and HMI parts; desktop use: not found.

## NXP i.MX 95 and i.MX 8M Plus

| item | i.MX 95 (EVK, FRDM-IMX95, FRDM-IMX95-PRO) | FRDM i.MX 8M Plus (contrast) |
|---|---|---|
| CPU | 6x A55 (+ M7, M33), Armv8.2 | 4x A53, Armv8.0 |
| GIC | `arm,gic-v3` + ITS; 0x20000 stride, GICv3 layout (inference) | `arm,gic-v3`, no ITS |
| IOMMU | Arm MMU-700 (SMMUv3), disabled in mainline | none |
| Boot | upstream TF-A `PLAT=imx95` + ELE blob; mainline U-Boot | upstream TF-A; no FRDM U-Boot defconfig |
| Serial | LPUART (`fsl,imx95-lpuart`) | i.MX UART (`fsl,imx8mp-uart`) |
| I/O | 2x PCIe Gen3 x1, USB 3.0 + 2.0, 10GbE + 2x GbE | PCIe Gen3 x1, 2x USB 3.0, 2x GbE |
| Price | FRDM-PRO $300, pending stock; FRDM 15-week lead | about $221 to $232 |

On the i.MX 95 the SMMU covers USB3, USB2, both PCIe hosts and NETC Ethernet. uSDHC and eDMA have
no `iommus`. The node is `status = "disabled"`, and neither the EVK nor FRDM DTS enables it; that
was still so at M: on 2026-12-08, where board files carry `iommu-map` entries to the disabled node. NXP
posted an RFC to bypass StreamID 0 because eDMA3 goes through a TBU. The M33 runs the imx-sm system
manager. SystemReady is not found for i.MX 95; NXP marks SystemReady-IR only for i.MX 8M EVK images.

i.MX 95 sources:

- DT: L:freescale/imx95.dtsi#L42-L132 , GIC #L534-L552 , SMMU #L1773-L1783 , LPUART #L911
- Same file: USB L1904, L1928; PCIe L1988, L2081; NETC L2230; uSDHC L1242-L1276; eDMA L634, L709, L1366.
- Boards: L:freescale/imx95-19x19-evk.dts , L:freescale/imx95-15x15-frdm.dts
- MMU-700 named in commits: https://github.com/torvalds/linux/commits/master/arch/arm64/boot/dts/freescale/imx95.dtsi
- StreamID RFC: https://lkml.iu.edu/hypermail/linux/kernel/2410.1/10592.html
- Boot: T:docs/plat/imx9.rst ; U:doc/board/nxp/imx95_evk.rst ; U:doc/board/nxp/imx95_frdm.rst
- Specs: https://www.nxp.com/products/i.MX95
- SystemReady note: https://www.nxp.com/design/design-center/software/embedded-software/i-mx-software/embedded-linux-for-i-mx-applications-processors:IMXLINUX
- FRDM-IMX95-PRO (two M.2, 10GbE, USB-C debug UART, $300): https://www.cnx-software.com/2026/08/11/nxp-frdm-imx95-pro-i-mx-95-board-features-10gbe-faster-6400-mt-s-lpddr5-memory-dual-m-2-expansion/ (secondary)
- FRDM-IMX95 stock: https://www.digikey.com.br/en/products/detail/nxp-usa-inc/FRDM-IMX95/29285213 (secondary); unit price not found.

i.MX 8M Plus sources:

- DT: L:freescale/imx8mp.dtsi#L68 , GIC #L2400 , UART #L1121 ; console L:freescale/imx8mp-frdm.dts#L15
- TF-A: T:docs/plat/imx8m.rst
- Price: https://www.avnet.com/americas/product/nxp/frdm-imx8mplus/evolve-120302042/ (secondary)
- Price: https://www.futureelectronics.com/p/development-tools--microcontroller-microprocessor--32-bit-eval-board/frdm-imx8mplus-nxp-8205681 (secondary)

Toradex, Variscite, TQ and PHYTEC i.MX 95 modules have mainline DTs (L:freescale/ listing); prices
not collected.

## TI AM62 and AM69 (excluded)

AM62 uses A53 and AM69 uses A72, both Armv8.0, with GICv3 and ITS. Neither mainline dtsi has an
`arm,smmu*` node or any `iommus`. TI uses its own Peripheral Virtualization Unit, and its TRM
section for AM69 was reported empty (secondary). TF-A and U-Boot support is strong.

- L:ti/k3-am62-main.dtsi#L18-L38 ; L:ti/k3-j784s4-j742s2-main-common.dtsi#L202-L220
- https://e2e.ti.com/support/processors-group/processors/f/processors-forum/1470371/tda4vh-q1-documentation-issues (secondary)
- T:docs/plat/ti-k3.rst ; U:doc/board/ti/j784s4_evm.rst

## Qualcomm

| item | Snapdragon X Elite (X1E80100) | QCS6490 (RB3 Gen 2, RUBIK Pi 3, Dragon Q6A) | IQ-9075, IQ-8275 |
|---|---|---|---|
| CPU | 12x Oryon (custom); Armv8.7-A reported; PAC, BTI seen; SVE, MTE not found | 8x Kryo 670 (A78/A55-derived), Armv8.2 | A78C + A55 class, Armv8.2 |
| GIC | GICv3, 0x40000 stride (inference), ITS | GICv3, 0x20000 stride (inference), ITS disabled | GICv3, no ITS |
| IOMMU | MMU-500 (SMMUv2) for USB, UFS, SDHC; SMMUv3 for PCIe reserved by Gunyah | MMU-500 (SMMUv2) for PCIe, UFS, SDHC, USB | MMU-500 |
| Boot | closed UEFI + ACPI; Linux uses DT; Gunyah at EL2 | closed PBL/XBL, then TF-A port or mainline U-Boot | TF-A ports, QTI-signed BL2 |
| Serial | Qualcomm GENI | Qualcomm GENI | not checked |
| Price | Dev Kit ($899) cancelled | RUBIK Pi 3 $179 list; Q6A $95, sold out | not found |

X Elite notes. At EL1, PCIe is translated by the hypervisor, not the OS; the PCIe nodes carry no
`iommu-map`. The `x1-el2.dtso` overlay enables the SMMUv3 and maps PCIe3 to PCIe6a, and adds
`msi-map` because ITS emulation under Gunyah is broken for some controllers. Upstream TF-A has no X1
port and U-Boot has no X1 board doc. SystemReady: not found. Mainline carries about 30 X1 laptop DTs.
The X2 Elite (Glymur) adds SME (secondary).

- DT: L:qcom/hamoa.dtsi#L72-L213 , GIC #L8535-L8558 , SMMU #L8412 , #L8520-L8532 , PMU #L372
- Overlay: L:qcom/x1-el2.dtso ; console: L:qcom/x1e001de-devkit.dts#L49
- ISA: https://en.wikipedia.org/wiki/Oryon (secondary)
- cpuinfo flags: https://openbenchmarking.org/s/Snapdragon%20X%20Elite%20X1E78100%20Qualcomm%20Oryon (secondary)
- X2: L:qcom/glymur.dtsi#L43 ; https://signal65.com/research/snapdragon-x2-elite-and-x2-elite-extreme-raising-the-bar-for-ai-pcs/ (secondary)
- Dev Kit cancelled: https://www.tomshardware.com/desktops/mini-pcs/qualcomm-abruptly-cancels-snapdragon-x-elite-dev-kit-refunds-customers-for-mini-pc-ends-sales-and-support-for-the-device-immediately (secondary)
- IQ-X EVK, no public price: https://docs.qualcomm.com/bundle/publicresource/80-80023-261/topics/iqx-ug-introduction.md

QCS6490 notes. The TF-A `rb3gen2` port replaces Qualcomm's TZ image. It still needs the binary
`qtiseclib` and a QTI-signed BL2. Mainline U-Boot replaces Qualcomm's EDK2 in `uefi_a` on RUBIK Pi 3
and RB3 Gen 2. Desktop use: not found.

- DT: L:qcom/kodiak.dtsi#L207-L382 , ITS #L6899-L6914 , SMMU #L6733 , UART #L1462
- TF-A: T:docs/plat/qti/rb3gen2.rst
- U-Boot: U:doc/board/qualcomm/rubikpi3.rst ; U:doc/board/qualcomm/rb3gen2.rst
- RUBIK Pi 3: https://www.thundercomm.com/rubik-pi-3-ces-2025/ ; https://www.thundercomm.com/rubik-pi-3-99/
- Dragon Q6A: https://arace.tech/products/radxa-dragon-q6a

IQ-9075 and IQ-8275 sources:

- L:qcom/monaco.dtsi#L52 , #L5065 ; L:qcom/lemans.dtsi#L4763
- T:docs/plat/qti/monza.rst ; T:docs/plat/qti/lemans_evk.rst

## Other Armv9 hardware, and parts checked for an SMMUv3 with an ITS

Read 2026-12-08 (UTC) unless marked. No part below is a board under about $1,000 with an SMMUv3
that Linux drives at EL1 and a GICv3 ITS.

- Rockchip RK3688 and RK3668 (Armv9.3): announced, no buyable board, no device tree in M:rockchip/
  and no TF-A platform. Second-hand roadmaps put RK3668 samples in late 2026 or early 2027 and
  RK3688 in early 2027.
  https://www.cnx-software.com/2024/10/04/rockchip-rk3688-armv9-3-aiot-processor-to-feature-a-16-tops-npu-ufs-4-0-storage/ (secondary, read 2026-10-21);
  https://github.com/ARM-software/arm-trusted-firmware/tree/master/plat/rockchip ;
  https://sbcwiki.pages.dev/docs/soc-manufacturers/rockchip/rk3688/ (secondary)
- Snapdragon X2 Elite (Glymur): unlike X Elite, whose PCIe SMMU is `status = "reserved"` for
  Gunyah (M:qcom/hamoa.dtsi#L8544-L8556), Glymur's `pcie_smmu` (`arm,smmu-v3`) is not reserved,
  five PCIe controllers carry `iommu-map` to it, and there is an ITS (M:qcom/glymur.dtsi#L8149-L8180).
  That Linux at EL1 drives it is inferred. The cheapest machine found is the ASUS Ascent QN10 at
  $1,699 (https://phoronix.com/news/ASUS-Ascent-QN10-Linux, secondary).
- NXP LX2160A (16x A72, Armv8.0): MMU-500 (SMMUv2) and a GICv3 ITS; USB carries `iommus`, and
  U-Boot fills in the PCIe `iommu-map` (M:freescale/fsl-lx216x.dtsi#L1167). SolidRun's HoneyComb
  LX2 is $1,192.80 and ClearFog CX LX2 $1,403.20, both orderable
  (https://shop.solid-run.com/?s=honeycomb&post_type=product). Excluded by SMMU version and price.
- NXP i.MX 943, i.MX 952 (A55) and S32G3 (A53): ITS nodes on the i.MX 94 and 952, no SMMU node in
  any of their mainline dtsi files (M:freescale/imx952.dtsi).
- MediaTek Genio Pro 5100 (MT8894; X925, X4, A720, Armv9.2): MediaTek's page names no SMMU or GIC,
  Yocto support is planned for 2027Q1, and mainline has no MT8894 device tree
  (https://genio.mediatek.com/genio-pro-5100). The EVK exists only as pre-release images; price
  not found (https://genio-community.mediatek.com/t/genio-pro-5100-pre-release-2/3556, secondary).
- Allwinner A733: not in mainline; the posted device tree has a GICv3 and no ITS or SMMU node
  (https://lkml.iu.edu/2606.1/12609.html, secondary mirror).
- Ampere Altra under $1,000: none. The lowest found is a COM-HPC Altra kit at $1,650 on an undated
  reseller page (https://reach.dog/shop/i-pi-smarc/products/com-hpc-ampere-altra, secondary).
- Samsung Exynos dev boards: not found.
- NVIDIA Jetson Thor and DGX Spark are covered in another appendix.
