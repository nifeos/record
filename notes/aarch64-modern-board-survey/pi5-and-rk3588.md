# Raspberry Pi 5 and RK3588 boards, for the modern aarch64 board survey

Appendix to [the modern aarch64 board survey](../aarch64-modern-board-survey.md).

Read 2026-10-21 (UTC) unless marked. "(secondary)" marks a claim resting on a non-primary source.
"not found" means the fact was looked for and no source stated it.

L: is torvalds/linux at commit `a804c5742bff` (top of `master` on 2026-10-21, version 7.3), so
`L:/arch/arm64/boot/dts/rockchip/rk3588-base.dtsi` means
https://github.com/torvalds/linux/blob/a804c5742bff/arch/arm64/boot/dts/rockchip/rk3588-base.dtsi.
Line numbers are from that commit. On 2026-12-08 the RK3588 sections were read again against
`M:`, torvalds/linux at commit `a881f0a88e12` (top of `master` on 2026-12-08, 7.4-rc6). Between the
two commits the RK3588 device trees and the ITS quirk match line for line, apart from an HDMI audio
rename on 2026-10-04. Below, `bcm2712.dtsi` and `rp1-common.dtsi` live under
`L:/arch/arm64/boot/dts/broadcom/`, and the `rk3588*` files under `L:/arch/arm64/boot/dts/rockchip/`.

The Cortex-A76 and A55 feature tables are in [cores-and-sel4.md](cores-and-sel4.md). In short, both
SoCs are Armv8.2-A with VHE, LSE and PAN, and neither has PAC, BTI, MTE or SVE.

## Raspberry Pi 5 (BCM2712)

Pi 500, Pi 500+ and CM5 use the same SoC.

| item | fact |
|---|---|
| CPU | 4x Cortex-A76 at 2.4 GHz, PSCI enable method; a separate DT covers the D0 stepping |
| GIC | GICv2 (`arm,gic-400`); no GICv3, no ITS, no LPIs, 8 CPUs at most |
| MSI | Broadcom MIP blocks turn MSI writes into SPIs (64 from SPI 128, 8 from SPI 247); pcie0 has its own MSI controller |
| IOMMU | none in mainline DT; the downstream kernel adds Broadcom IOMMUs for HEVC, PiSP back end and HVS only |
| DMA masters behind an IOMMU | none: PCIe, USB, Ethernet and SD/eMMC are all untranslated |
| TF-A | upstream `PLAT=rpi5`, a minimal BL31 for EL2 payloads; its doc says it is not secure (no secure memory controller); loaded as `armstub8-2712.bin` |
| U-Boot | board code knows Pi 5, CM5, CM5 Lite and Pi 500; the `rpi_arm64_defconfig` docs stop at Pi 4; peripheral coverage not found |
| EDK2 | worproject/rpi5-uefi is archived; RP1 Ethernet never worked |
| SystemReady | not certified (Pi 4 and Pi 400 were, under IR and ES); a GICv2 with no SMMU cannot meet BSA |
| serial | PL011 `uart10` at 0x7d001000, `stdout-path = "serial10:115200n8"`, on the 3-pin JST-SH debug connector; Pi 500 and 500+ list no debug connector; Pi 5 connector voltage not found |
| PMU | PMUv3; mainline DT has no `arm,cortex-a76-pmu` node, the downstream DT does |
| PCIe | pcie0 x1, pcie1 x1 (external FFC), pcie2 x4 (to RP1), all `max-link-speed = <2>` |
| NVMe | Pi 5 needs an M.2 HAT on the FFC; Pi 500+ has an internal M.2 2280 slot |
| USB, Ethernet | 2x USB 3.0 and 2x USB 2.0 on two DWC3 xHCI, and Gigabit Cadence GEM, all inside RP1 |
| SD | `brcm,bcm2712-sdhci` on the SoC |
| price, stock | vendor 16GB $305; PiShop 4GB $110, 8GB $175, 16GB $305, in stock; Adafruit 8GB $200, in stock, 2 per customer; Pi 500 $180, Pi 500+ from $410 |
| desktop | Ubuntu certifies Pi 5 for 26.04 LTS and Core 24 with desktop images; Raspberry Pi OS runs the downstream kernel; Fedora status not found |

The RP1 chain is the main cost for nife. USB and Ethernet need a PCIe root-complex driver, then the
RP1 bus driver, then DWC3 or GEM. RP1's PCI driver is mainline (`L:/drivers/misc/rp1`).

Prices rose with RAM costs. On 1 Apr 2026 the 4GB went up $25, the 8GB $50 and the 16GB $100. On
1 Oct 2026 the 2GB went from $65 to $77.50. The 16GB went from $120 through $145 and $205 to $305.

Sources:
- `bcm2712.dtsi`: CPUs and PSCI lines 64 to 175, `gic-400` line 338, MIP and PCIe lines 513 to 644, PL011 line 245, SDHCI line 210, BT UART line 281
- `L:/arch/arm64/boot/dts/broadcom/bcm2712-rpi-5-b-base.dtsi` lines 13 to 17 (console); `rp1-common.dtsi` lines 121, 165, 179 (GEM, DWC3)
- https://github.com/raspberrypi/linux/blob/rpi-6.12.y/arch/arm64/boot/dts/broadcom/bcm2712-ds.dtsi lines 26 to 27 (PMU), 283 to 311 and 375 to 393 (IOMMUs)
- https://www.raspberrypi.com/products/raspberry-pi-5/ (clock, caches, PCIe 2.0 x1, price)
- https://trustedfirmware-a.readthedocs.io/en/latest/plat/rpi5.html
- https://github.com/u-boot/u-boot/blob/master/board/raspberrypi/rpi/rpi.c lines 199 to 218; https://docs.u-boot.org/en/latest/board/broadcom/raspberrypi.html
- https://github.com/worproject/rpi5-uefi
- https://www.arm.com/architecture/system-architectures/systemready-compliance-program/systemready-past-certifications
- https://www.raspberrypi.com/documentation/computers/raspberry-pi.html (BOOT_UART); https://www.raspberrypi.com/documentation/microcontrollers/debug-probe.html (3.3 V probe)
- https://www.raspberrypi.com/products/raspberry-pi-500/ ; https://www.raspberrypi.com/products/raspberry-pi-500-plus/
- https://www.pishop.us/product/raspberry-pi-5-8gb/ (and the 4gb and 16gb pages); https://www.adafruit.com/product/5813
- https://www.raspberrypi.com/news/a-new-3gb-raspberry-pi-4-for-83-75-and-more-memory-driven-price-increases/ ; https://www.omgubuntu.co.uk/2026/10/raspberry-pi-2gb-costs-how-much-now (secondary); https://www.notebookcheck.net/Raspberry-Pi-5-now-costs-up-to-205-due-to-RAM-crisis.1218213.0.html (secondary)
- https://ubuntu.com/download/raspberry-pi

## RK3588 and RK3588S, shared by every board below

| item | fact |
|---|---|
| CPU | 4x Cortex-A55 and 4x Cortex-A76, PSCI; RK3588S drops `rk3588-extra.dtsi` |
| GIC | GICv3 (GIC-600) at 0xfe600000, two ITSes (`its0` 0xfe640000, `its1` 0xfe660000), all `dma-noncoherent`, MBI range 424 to 479 |
| GICv4 | not claimed by DT or quirk; GIC-600 TRM not checked |
| IOMMU | two SMMUv3 (MMU-600): `mmu600_pcie` at 0xfc900000 enabled; `mmu600_php` at 0xfcb00000 disabled and unreferenced (unchanged at `M:`; a posted series would enable it, below) |
| behind SMMUv3 | all five PCIe root complexes: pcie3x4 (RID 0x0000, its1), pcie3x2 (0x1000, its1), pcie2x1l0 (0x2000, its0), pcie2x1l1 (0x3000, its0), pcie2x1l2 (0x4000, its0) |
| not behind any IOMMU | USB xHCI (DWC3), EHCI/OHCI, GMAC0/1, SATA, SDMMC/SDIO/eMMC |
| media IOMMUs | Rockchip-proprietary units front NPU, VPU, RGA, VEPU, VDEC, VICAP and VOP; AV1 uses `verisilicon,iommu-1.2` |
| TF-A | upstream `plat/rockchip/rk3588`, BL31 only; DDR init is still the rkbin blob as TPL |
| U-Boot | mainline, with `generic-rk3588` and the board targets below |
| EDK2 | edk2-porting/edk2-rk3588 (community, active), ACPI (tested against Windows only) or DT with a mainline mode on Platinum boards; SMMU and ITS in its ACPI tables not stated |
| SystemReady | IR list has Rockchip TB-RK3588X and ArmSoM Sige7; none of the boards below; no ES certification and no BSA claim found |
| serial | DesignWare APB 16550 UARTs; console `serial2` at 1,500,000 baud on all four boards |
| PMU | PMUv3 on both clusters, separate A55 and A76 PMU nodes on partitioned PPI 7 |

Three quirks matter to nife here.

- Erratum RK3588001: Linux matches GIC IIDR 0x0201743b on rk3588 and forces ITS and redistributor tables non-shareable. LPI property and pending tables, ITS command queues and ITS tables must be mapped Non-cacheable or cleaned to PoC. The 32-bit PA quirk (3568002) is rk3566/rk3568 only.
- The PMU interrupt is PPI 7 split by `ppi-partitions` (A55 partition 0, A76 partition 1), so the kernel must handle per-cluster PPI affinity.
- On boards with a PCIe NIC, Ethernet is behind SMMUv3. On RK3588S boards, Ethernet is GMAC1 and untranslated. USB is never translated.

`mmu600_php` serves the GMACs, the SATA controllers and one USB3 controller. A series posted on
2026-11-13, "RK3588: Enable the PHP SMMU" (v1, nine patches, not merged), says the SMMU is off
because nothing programs the PHP GRF stream ID registers, which reset to 0. It programs stream IDs
1 to 6 from the kernel and attaches GMAC0 (1), GMAC1 (2), SATA0 to SATA2 (3 to 5) and the xHCI at
0xfcd00000 (6); the other two USB3 controllers stay untranslated. It reports testing on an Orange
Pi 5. Robin Murphy objected on 2026-11-27 that the OS must not program stream IDs (Arm BSA rule
R_ITS_DEV_9) and asked for U-Boot to set them and add the `iommus` entries; the DT maintainers
dropped its two binding patches. A search found no v2. Its last patch also waits on an SMMUv3
runtime-power-management series, because the SMMU resumes in bypass after deep suspend.

A second series, "iommu/arm-smmu-v3: Keep the clock of the RK3588 PCIe SMMU running" (v4,
2026-11-26, reviewed, not merged), fixes a reboot hang on boards with no PCIe controller enabled,
where Linux gates the PCIe SMMU's clock as unused. Its cover letter says `mmu600_pcie` sits in a power
domain (PD_PHP) Linux does not control.

`M:` carries the same ITS quirk, and a search of the linux-rockchip, linux-arm-kernel and
linux-pci patchwork projects found no RK3588 ITS patch, disable or regression report since October.
A generic series cleaning non-shareable vPE tables to PoC (v4, 2026-11-30) touches GICv4 tables
only, so it should not matter to RK3588's GICv3 (inferred).

Rockchip's binary BL31 is the vendor default; its MDCR settings were not found. With upstream TF-A, nife owns MDCR_EL3.

Sources:
- `rk3588-base.dtsi`: CPUs lines 94 to 229, PMU lines 390 to 399, PSCI line 402, GIC lines 2587 to 2616, UARTs lines 783 to 790 and 2796 to 2916
- `rk3588-base.dtsi`: SMMUv3 lines 554 and 565, media IOMMUs lines 1168 to 1691, pcie2x1l1/l2 lines 2188 to 2266, USB/GMAC/SATA/SD lines 467 to 534 and 2292 to 2428
- `rk3588-extra.dtsi`: pcie3x4 lines 344 to 372, pcie3x2 lines 431 to 459, pcie2x1l0 lines 483 to 509, lines 51 and 535
- `L:/drivers/irqchip/irq-gic-v3-its.c` lines 4867 to 4986; `L:/Documentation/arch/arm64/silicon-errata.rst`
- https://trustedfirmware-a.readthedocs.io/en/latest/plat/rockchip.html ; https://github.com/ARM-software/arm-trusted-firmware/tree/master/plat/rockchip/rk3588
- https://docs.u-boot.org/en/latest/board/rockchip/rockchip.html ; https://github.com/u-boot/u-boot/blob/master/doc/board/rockchip/rockchip.rst lines 151 to 181
- https://github.com/edk2-porting/edk2-rk3588
- Read 2026-12-08: https://github.com/torvalds/linux/blob/a881f0a88e12fc971c84ea699875540ecc3681e0/arch/arm64/boot/dts/rockchip/rk3588-base.dtsi#L554-L575 and #L2602-L2616 ; https://github.com/torvalds/linux/blob/a881f0a88e12fc971c84ea699875540ecc3681e0/drivers/irqchip/irq-gic-v3-its.c#L4873-L4989
- PHP SMMU series (read 2026-12-08): https://patchwork.kernel.org/series/1210763/ ; attach patch https://patchwork.kernel.org/project/linux-rockchip/patch/20261113-mmu600-php-v1-8-231196049a3b@gmail.com/ ; review https://patchwork.kernel.org/comment/27415027/ and https://patchwork.kernel.org/comment/27397568/
- PCIe SMMU clock series (read 2026-12-08): https://patchwork.kernel.org/series/1223185/ ; https://patchwork.kernel.org/comment/27417266/
- vPE table series (read 2026-12-08): https://patchwork.kernel.org/project/linux-arm-kernel/patch/20261106120221.347309-4-fuad.tabba@linux.dev/
- https://www.arm.com/architecture/system-architectures/systemready-compliance-program/systemready-past-certifications

## Per-board facts (RK3588 family)

| item | Radxa ROCK 5B / 5B+ | Orange Pi 5 (RK3588S) | Orange Pi 5 Plus | Orange Pi 5 Max |
|---|---|---|---|---|
| debug UART | 40-pin header pins 8, 10, 6; voltage not found | 3-pin header; voltage not stated | 3-pin header; voltage not stated | on the 40-pin header |
| NVMe | 5B: M.2 Gen3 x4; 5B+: two M.2 Gen3 x2 | M.2 on pcie2x1l2, Gen2 x1 | M.2 2280 on pcie3x4 | M.2 on pcie3x4 |
| NVMe behind SMMUv3 | yes | yes | yes | yes |
| Ethernet | 2.5GbE on PCIe (RTL8125B, secondary) | 1 GbE on GMAC1 | 2x 2.5GbE RTL8125BG on pcie2x1l1 and l2 | 2.5GbE RTL8125BG on pcie2x1l1 |
| Ethernet behind SMMUv3 | yes | no | yes | yes |
| USB (never behind IOMMU) | two DWC3 xHCI, a third on 5B | xHCI host0 and host2 | xHCI host0 and host1 | 2x USB 3.0, 2x USB 2.0 |
| U-Boot target | `rock5b-rk3588` | `orangepi-5-rk3588s` | `orangepi-5-plus-rk3588` | `orangepi-5-max-rk3588` |
| EDK2 | 5B Platinum, 5B+ Bronze | Platinum | Platinum | not listed |
| price, stock (2026-12-08) | 5B+ sold out at Arace ($75 to $299 by variant) and Allnet ($79.99 to $426.99); 5B $199.95 to $374.95, sold out (ameriDroid); RS Ireland 4 GB, 98 in stock (secondary, snippet) | 16 GB $373, 8 GB $199, in stock (orangepi.net) | 16 GB $390, in stock (orangepi.net); Amazon 16 GB $353.99 on 2026-11-29 (secondary, price tracker) | 16 GB $389, in stock (orangepi.net) |
| desktop (Armbian) | Standard, 6.18 mainline and 6.1 vendor, Ubuntu 26.04 desktops | Standard, same kernels | Standard, same kernels | Community, edge 7.3 and vendor 6.1 |

The 5B+ DT cuts pcie3x4 to two lanes and enables pcie3x2. CNX reports the 5B+ 8GB launched at $90
and now lists at $129.99, with marketplace listings near $450 (secondary).

A PCIe xHCI controller on these boards. None of them has a full-size PCIe slot, so an xHCI card
goes in the M.2 M-key slot through an M.2-to-PCIe adapter (inferred from the slot lists above). The
slot's root complex (pcie3x4 on the Orange Pi 5 Plus and 5 Max) carries
`iommu-map = <0x0000 &mmu600_pcie 0x0000 0x1000>` and `msi-map = <0x0000 &its1 0x0000 0x1000>`.
Both maps are identity, so the card's stream ID and its ITS device ID both equal its requester ID.
A card at bus 1, device 0, function 0 would use 0x0100 for both (inferred; no board confirms the
bus numbering). No other board family in this survey describes and enables, in the mainline
device tree, a PCIe xHCI controller behind an SMMUv3 with its MSIs reaching a GICv3 ITS. Whether
anyone has run an xHCI card there with the SMMU translating: not found.

Sources, ROCK 5B / 5B+:
- `rk3588-rock-5b-5bp-5t.dtsi` lines 9, 19, 475 to 497, 976, 1050 to 1069; `rk3588-rock-5b-plus.dts` lines 51 to 95; `rk3588-rock-5b.dtsi` line 77
- https://docs.radxa.com/en/rock5/rock5b/radxa-os/serial ; https://radxa.com/products/rock5/5bp/
- https://shop.allnetchina.cn/products/rock5-model-b-1 ; https://arace.tech/products/radxa-rock-5b-plus ; https://ameridroid.com/products/rock5-model-b (all read 2026-12-08); https://www.cnx-software.com/?p=169435 (secondary)
- https://ie.rs-online.com/web/p/rock-sbc-boards/0162222 (secondary, search snippet; the page refused the fetcher, read 2026-12-08)
- https://www.armbian.com/rock-5b/

Sources, Orange Pi 5:
- `rk3588s-orangepi-5.dtsi` lines 10, 14, 646; `rk3588s-orangepi-5.dts` line 28; `rk3588s-orangepi-5-5b.dtsi` lines 72, 221, 232
- http://www.orangepi.org/html/hardWare/computerAndMicrocontrollers/details/Orange-Pi-5.html
- https://www.cnx-software.com/?p=101401 (secondary); https://www.armbian.com/orange-pi-5/

Sources, Orange Pi 5 Plus:
- `rk3588-orangepi-5.dtsi` lines 13, 22, 363 to 367, 823, 845 to 857; `rk3588-orangepi-5-plus.dts` lines 268 to 284, 399
- http://www.orangepi.org/html/hardWare/computerAndMicrocontrollers/details/Orange-Pi-5-plus.html
- https://www.orangepi.net/ (an official distributor's listing, read 2026-12-08; the same page gives the Orange Pi 5 and 5 Max prices); https://pricehistory.app/p/orange-pi-5-plus-16gb-rockchip-rk3588-BtshZ1zp (secondary, read 2026-12-08); Amazon refused the fetcher
- https://www.armbian.com/orange-pi-5-plus/

Sources, Orange Pi 5 Max:
- `rk3588-orangepi-5-max.dts`; `rk3588-orangepi-5-compact.dtsi` lines 7, 66 to 68, 137, 159
- http://www.orangepi.org/html/hardWare/computerAndMicrocontrollers/details/Orange-Pi-5-Max.html
- https://liliputing.com/orange-pi-5-max-is-a-credit-card-sized-rk3588-pc-with-2-5-gbe-ethernet-pcie-3-0-and-wifi-6e/ (secondary); https://orangepi.net/product/orange-pi-5-max-16gb-ram (secondary)
- https://www.armbian.com/orange-pi-5-max/

## Newer Rockchip parts

RK3688 (Armv9.3, announced 2024) and RK3668 (Cortex-A730 and A530, announced 2025) have no DTSI in
Linux, no binding compatible and no TF-A platform, at `L:` and again at `M:` on 2026-12-08. A search
found no shipping boards. [The CIX appendix](cix-genio-nxp-qualcomm.md) carries the other parts
checked on 2026-12-08.

Sources: https://www.cnx-software.com/2024/10/04/rockchip-rk3688-armv9-3-aiot-processor-to-feature-a-16-tops-npu-ufs-4-0-storage/ (secondary); https://www.cnx-software.com/2025/07/18/rockchip-unveils-rk3668-10-core-arm-cortex-a730-cortex-a530-soc-with-16-tops-npu-rk182x-llm-vlm-co-processor/ (secondary); `L:/arch/arm64/boot/dts/rockchip`; https://github.com/ARM-software/arm-trusted-firmware/tree/master/plat/rockchip
