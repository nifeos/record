# The Radxa Orion O6 (CIX P1 CD8180), for the modern aarch64 board survey

Appendix to [the modern aarch64 board survey](../aarch64-modern-board-survey.md). The other CIX P1
boards, MediaTek Genio, NXP, TI and Qualcomm sit in [their own appendix](cix-genio-nxp-qualcomm.md).

The survey read this board on 2026-10-21 and again on 2026-12-08 (UTC); each source line carries
its read date. An IOMMU covers a master only if the master's device-tree node carries `iommus`, or
its PCIe host carries `iommu-map`. "(inference)" marks a GIC version read from the redistributor
stride. Source lines cite pinned commits through prefixes.

- `L:`, `T:`, `U:` and `M:` mean what [the CIX appendix](cix-genio-nxp-qualcomm.md) says: Linux 7.3-rc,
  TF-A, U-Boot, and Linux 7.4-rc6 (the top of `master` on 2026-12-08).
- `V:` is `https://github.com/armbian/linux-cix/blob/2943eb37d2172fccd0246433ce934b6a98c28332/arch/arm64/boot/dts/cix/` (the vendor kernel's device tree).
- `E:` is `https://github.com/cixtech/cix_opensource__release__edk2-platforms/blob/e5cb70f632756654672c66e0c2628d501feffa2c/` (CIX's published EDK2 platform source, which builds the shipping firmware).

| item | fact |
|---|---|
| CPU | 4x A520 + 8x A720 in two clusters, Armv9.2; A720 up to 2.6 or 2.8 GHz, 12 MB L3 |
| GIC | `arm,gic-v3` + ITS at 0x0e050000; GICR 0x300000 for 12 CPUs, 0x40000 stride, GICv4 layout (inference); vendor DT says `arm,gic-700` |
| ITS | described in mainline DT (`msi-map` on all five root complexes), in the firmware's DT and in the ACPI MADT and IORT; MSI-X working on a published O6 log: not found |
| IOMMU | three SMMUv3 instances in silicon (syshub, mmhub, pciehub); shipping firmware enables only mmhub, so PCIe, USB and both GMACs are untranslated; see below |
| MTE | a setup option enables it; see below |
| Boot | EDK2 UEFI at EL2; a setup checkbox chooses ACPI or the firmware's built-in DT; SystemReady SR v2.5 |
| Serial | four PL011 (`arm,pl011`); console uart2; serial console header on the board |
| PMU | separate `arm,cortex-a520-pmu` and `arm,cortex-a720-pmu` nodes; PMUv3p7; firmware gating not found |
| I/O | x16 slot wired Gen4 x8; M.2 M-key Gen4 x4; M.2 E-key Gen4 x2 + USB; 2x 5GbE; 4x USB 3.2 Gen2 (2 A, 2 C); 2x USB 2.0 |

Sources:

- CPU DT: L:cix/sky1.dtsi#L24-L146 (read 2026-10-21)
- CPU clocks, sales via partners only: https://radxa.com/products/orion/o6/ (read 2026-10-21 and 2026-12-08)
- GIC and ITS DT: M:cix/sky1.dtsi#L736-L751 ; `msi-map` at M:cix/sky1.dtsi#L631 , #L656 , #L681 , #L706 , #L732 (read 2026-12-08)
- Vendor GIC node: V:sky1.dtsi#L2397 (read 2026-10-21)
- ITS in ACPI: E:Platform/CIX/Sky1/Drivers/AcpiSocTables/Madt.aslc and E:Platform/CIX/Sky1/Drivers/AcpiSocTables/Iort.aslc (read 2026-12-08)
- UARTs: L:cix/sky1.dtsi#L382-L414 ; console: L:cix/sky1-orion-o6.dts#L21 (read 2026-10-21)
- PMU: L:cix/sky1.dtsi#L261-L267 (read 2026-10-21)
- Product brief (I/O, console header): https://dl2.radxa.com/orion/o6/docs/radxa_orion_o6_product_brief.pdf (read 2026-10-21)

## SMMU coverage: mainline DT, vendor DT and the firmware's own tables

No shipped description of the O6 puts a PCIe device behind an SMMU. The silicon has a PCIe SMMUv3,
and every description that ships leaves it off.

- Mainline DT (7.4-rc6) has no SMMU node at all. Its five PCIe hosts carry `msi-map` to the ITS
  and no `iommu-map`. So under mainline DT no IOMMU translates anything, and MSIs reach the ITS directly.
- The vendor dtsi has three `arm,smmu-v3` nodes, all `status = "disabled"`. The O6 board file
  enables `smmu_mmhub` and sets `smmu_pciehub` to `disabled` explicitly. The PCIe hosts carry
  `iommu-map` to `smmu_pciehub`, and the GMACs carry `iommus` to `smmu_syshub`, but both targets
  are off, so those maps take no effect.
- The firmware's built-in DTB (`sky1-orion-o6.dtb` in CIX's platform tree) says the same:
  `iommu@0b010000` (pciehub) disabled, `iommu@0b1b0000` (mmhub) okay, `iommu@0b0e0000` (syshub)
  disabled.
- The ACPI IORT is public as source; a search found no dump of the shipped table. Its build switches
  set `PCIE_SMMU_ENABLE 0`, `MM_HUB_SMMU_ENABLE 1` and `SUB_SYSTEM_SMMU_ENABLE 0`. With the PCIe
  switch at 0 the IORT has one ITS group and a root-complex node that maps IDs 0 to 0xffff straight
  to the ITS ("MSI only"); the build leaves the PCIe SMMU node out. The mmhub SMMU serves named
  components only (display, NPU, ISP, camera DMA). Radxa's newest firmware (edk2-cix 1.3.3,
  2026-11-23) pins a platform tree with the same switches.
- A setup option, "SMMU Enable", chooses between that IORT and a table with no SMMU at all. Neither
  puts PCIe behind an SMMU. Whether Radxa's setup menu shows the option: not found (Radxa's build
  has its own configuration menu).

| instance | masters | vendor DT | firmware DTB | firmware IORT | mainline DT |
|---|---|---|---|---|---|
| smmu_pciehub | all five PCIe root complexes via `iommu-map` | disabled | disabled | compiled out | absent |
| smmu_syshub | both GMACs via `iommus` | disabled | disabled | compiled out | absent |
| smmu_mmhub | display, NPU, ISP, camera DMA | enabled | enabled | present | absent |
| none | USB (Cadence USBSSP and USBHS): no `iommus` | n/a | n/a | n/a | n/a |

Confining a PCIe xHCI card on the O6 therefore takes one of two steps, and a search found nobody
who has taken either. One is to supply a DT that enables `smmu_pciehub`: the firmware hands over
its built-in DT, and a payload may bring its own. The other is to rebuild the firmware with
`PCIE_SMMU_ENABLE 1`. Whether the PCIe SMMU works
when enabled, and why CIX ships it off, are not found.

Stream IDs, with the SMMU turned on. The vendor DT marks `pcie_x8_rc` as the "PCIe X16 Slot",
with bus range 0xc0 to 0xff and `iommu-map = <0xc000 &smmu_pciehub 0xc000 0x3fff>`, an identity
map. The IORT's disabled path is identity too: stream ID equals requester ID. So a card in the slot
at bus 0xc1, device 0, function 0 would have stream ID 0xc100, its own (inferred; bus numbering not
confirmed on a board). Every vendor `iommu-map` length is one short of the matching `msi-map`
length (0x3fff against 0x4000, 0x2fff against 0x3000), so the `iommu-map` leaves out the last ID of each range (inferred, apparently an off-by-one).

Users report heavy `arm-smmu-v3` log spam on recent kernels, and a CIX developer asked a reviewer
about the SMMU and IORT tables (secondary). No published O6 `dmesg` shows `arm-smmu-v3` probing a
PCIe device, and none shows a `/sys/kernel/iommu_groups` listing.

Sources:

- Mainline PCIe and ITS: M:cix/sky1.dtsi#L609-L751 ; the directory's history https://github.com/torvalds/linux/commits/master/arch/arm64/boot/dts/cix (last DT change 2026-08-26) (read 2026-12-08)
- Vendor SMMU nodes: V:sky1.dtsi#L505-L540 ; board overrides V:sky1-orion-o6.dts#L2091-L2097 ; PCIe maps V:sky1-orion-o6.dts#L2099-L2390 ; GMAC `iommus` V:sky1-orion-o6.dts#L1415 , #L1436 ; USB V:sky1-orion-o6.dts#L1454-L2030 (read 2026-12-08)
- Firmware DTB: E:Platform/Radxa/Orion/O6/DeviceTree/sky1-orion-o6.dtb , decompiled (read 2026-12-08)
- IORT switches: E:Platform/CIX/Sky1/Drivers/AcpiSocTables/CommonDefines.h (`PCIE_SMMU_ENABLE`, `MM_HUB`, `SUB_SYSTEM`) ; IORT nodes: E:Platform/CIX/Sky1/Drivers/AcpiSocTables/Iort.aslc#L58-L251 (read 2026-12-08)
- Radxa's pin: https://github.com/radxa/edk2-platforms/blob/86821803b0730860b5e4f32b112f46bc259fd602/Platform/CIX/Sky1/Drivers/AcpiSocTables/CommonDefines.h ; releases https://github.com/radxa-pkg/edk2-cix/releases (read 2026-12-08)
- Setup option: E:Platform/CIX/Sky1/Drivers/AcpiSocDxe/AcpiSocDxe.c ; E:Platform/CIX/Sky1/Drivers/SetupManagerDxe/SetupManagerStrings.uni (read 2026-12-08)
- Log spam, the SMMU and IORT question, idle power, desktop friction: https://github.com/geerlingguy/sbc-reviews/issues/62 (secondary, read 2026-10-21 and 2026-12-08)

## Booting a payload that is not Linux

- The firmware runs at EL2: PrePi checks `ArmReadCurrentEL () == AARCH64_EL2` and sets the EL2
  trap and timer controls. A UEFI application it starts would also begin at EL2 (inferred; a search found no board log).
- Radxa's build includes EmbeddedPkg's `DtPlatformDxe` with the built-in `sky1-orion-o6.dtb`, and
  its Compliance menu has an "Enable ACPI" checkbox that chooses ACPI or that DT. In DT mode the
  firmware installs the DT in the EFI configuration table, where any EFI payload can read it
  (inferred from source; not tried on a board).
- `DtbUpdateDxe` rewrites, in place, any file named `sky1-orion-o6.dtb` it finds on an EFI file
  system (`PcdSiliconDtbUpdateEnable TRUE`). A payload that brings its own DT should give it
  another name.

Sources:

- E:Platform/CIX/Sky1/PrePi/AArch64/ArchPrePi.c, the `ArmReadCurrentEL` check (read 2026-12-08)
- E:Platform/Radxa/Platforms/CIX/Sky1/Sky1Common.dsc.inc ; E:Platform/Radxa/Platforms/CIX/Sky1/Drivers/PlatformConfigDxe/ComplianceMenu/ComplianceConfig.hfr (read 2026-12-08)
- E:Platform/CIX/Sky1/Drivers/DtbUpdateDxeSi/DtbUpdateDxe.c (read 2026-12-08)

## MTE

Radxa announced MTE on the O6, at first only through a BIOS built from the edk2-cix sources. CIX's
platform source now has an Enabled/Disabled "Memory Tagging Extension" setup option, set through a
mailbox call to the security engine. The kernel needs `CONFIG_ARM64_MTE` and `KASAN_HW_TAGS`. A user
reports tag failures on 64 GB boards and suspects the tag carve-out does not match the memory map;
nobody has confirmed it, and a search found no fix. The newest post in the announcement thread reports the
setup option's "disable" misbehaving, and that about 2 GiB of a 64 GiB board goes to tag storage.
Neither firmware release since 2026-11-01 mentions MTE. PAC and BTI have no reported firmware
gating (not found otherwise).

- Setup option: E:Platform/Radxa/Platforms/CIX/Sky1/Drivers/SeConfigUpdateDxe/SeConfigUpdateDxe.c (read 2026-12-08)
- Announcement and later posts: https://forum.radxa.com/t/mte-feature-is-now-available-to-developers/28156 (secondary, vendor forum, read 2026-12-08)
- 64 GB failures: https://forum.radxa.com/t/mte-on-64-gb-failures-explanation-cix-please-help/29781 (secondary, read 2026-10-21)

## SystemReady certificate

The board holds SystemReady SR v2.5. The certificate lists SRS 2.2, ACS 2.0.0, and BSA 1.0c with
SBSA level 6, plus BBR/SBBR. It gives the firmware as "UEFI 9.0.0, ATF v2.7". Testing ran with only the
eight A720 cores enabled. A listing on Arm's own device list is not confirmed.

- Certificate: https://dl.radxa.com/orion/o6/images/bios/SystemReady/240411/arm-systemready-sr-certification-radxa_sz.pdf (read 2026-10-21)
- Report: https://www.cnx-software.com/2025/04/30/radxa-orion-o6-mini-itx-motherboard-gets-arm-systemready-sr-v2-5-certification/ (secondary, read 2026-10-21)

## Firmware openness

Firmware lives in vendor forks, not upstream. CIX publishes EDK2 based on a 2022 edk2 commit, with
O6 platform code under `Platform/Radxa/Orion/O6`, and the platform source that builds the shipping
ACPI tables is public (`E:` above). A binary `edk2-non-osi` repository sits beside it, and CIX also
keeps a TF-A fork. Upstream TF-A has no `cix` or `sky1` platform, and U-Boot has no CIX board doc.
`cixtech/bios`'s newest commit is "2026Q3 RC2.3 RELEASE" (2026-08-25). Radxa's own firmware
packages are `radxa-pkg/edk2-cix`: 1.3.2 (2026-11-05) and 1.3.3 (2026-11-23), whose notes name
memory-part support and no SMMU, ITS or MTE change. Radxa's download page still lists O6 BIOS
1.1.0-1.

Radxa states the SystemReady BIOS comes from CIX and Radxa has no source for it. CIX withholds some repositories and binaries under a binary distribution agreement. A reviewer reports
`bootloader1.img` is closed (secondary). A community fork patches the IORT to advertise SMMU
hardware access and dirty tracking; it does not turn on the PCIe SMMU (secondary).

- BIOS source: https://github.com/cixtech/bios (read 2026-12-08)
- TF-A fork in the org listing: https://github.com/cixtech (read 2026-10-21)
- Upstream absence: T:plat and U:doc/board (read 2026-10-21)
- Radxa packages: https://github.com/radxa-pkg/edk2-cix/releases ; https://docs.radxa.com/en/orion/download (read 2026-12-08)
- Withheld code: https://forum.radxa.com/t/initial-code-release-of-orion-o6/26057 (secondary, read 2026-10-21)
- Community fork: https://github.com/HeyMeco/edk2-cix-sky1 (secondary, read 2026-12-08)

## Mainline status

Per CIX's wiki (edited 2026-11-25), UART landed in 6.17-rc1 and PCIe in 6.19-rc1. USB, GPU and
DisplayPort are under review, and the wiki marks the on-chip GMAC "won't do". The wiki does not list
SMMU, ITS or MSI work. The USB series is at v9 for the glue driver and binding (2026-11-17) and v6
for the device-tree nodes (2026-11-05); the USB nodes carry no `iommus`. CIX's device-tree pull for
7.5-rc1 (2026-12-04) holds a PCIe x2 register fix and a DisplayPort PHY node. A search of patchwork (linux-arm-kernel, devicetree, linux-pci, linux-usb) found no sky1 or CIX
patch naming the SMMU, the IOMMU or the ITS; lore.kernel.org refused the fetcher.

- https://github.com/cixtech/linux-mainline/wiki (read 2026-12-08)
- USB glue v9: https://patchwork.kernel.org/project/linux-usb/patch/20261117021705.2202892-3-hongliang.yang@cixtech.com/ ; USB nodes v6: https://patchwork.kernel.org/project/devicetree/patch/20261105011803.4058557-4-hongliang.yang@cixtech.com/ (read 2026-12-08)
- 7.5-rc1 pull: https://patchwork.kernel.org/project/linux-arm-kernel/patch/20261204074242.GA512659@gary-System-Product-Name/ (read 2026-12-08)

## Price and stock

Arace lists every variant (8, 16, 32 and 64 GB, and the AI PC kit) from $226.90 on sale (regular
$289) to $476.90, all sold out, with no lead time. Radxa's product page names no seller and says only approved partners sell the board. A search snippet for Allnet Germany showed six available with delivery in one to five
days (in German), and one for Galaxus showed "Only 3 pieces in stock at supplier", both undated
(secondary). ameriDroid refused the fetcher; AliExpress and Amazon
were not read. Launch pricing was "from $199" for 8 GB (secondary). One reviewer paid $251 for
16 GB and $299 for 32 GB.

- https://arace.tech/products/radxa-orion-o6 (read 2026-12-08)
- https://radxa.com/products/orion/o6/ (read 2026-12-08)
- https://shop-en.allnet.de/Products/Makerspace/Development-boards/Rock-Radxa/Radxa-Orion/ (secondary, search snippet, read 2026-12-08)
- https://www.galaxus.de/en/s1/product/allnet-radxa-radxa-orion-o6-ai-board-single-board-computer-kits-64579839 (secondary, search snippet, read 2026-12-08)
- https://www.notebookcheck.net/Orion-O6-Open-source-mainboard-offers-numerous-ports-expansion-options-and-fast-NPU.937226.0.html (secondary, read 2026-10-21)
- Reviewer prices: the sbc-reviews issue above.

## Desktop use

Enthusiasts use it as a desktop, with friction (secondary). Idle draw is 14.2 W. Reports include
HDMI issues and shutdown or reboot regressions on 6.19 and later. ACPI mode hides the GPU on stock
Ubuntu. CIX recommends Debian 13 with its own 6.6 or 7.0 kernels. Source: the sbc-reviews issue
above.
