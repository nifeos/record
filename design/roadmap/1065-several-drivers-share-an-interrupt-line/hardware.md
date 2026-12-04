# Hardware the ITS and AIA steps serve

An appendix to [the milestone](../1065-several-drivers-share-an-interrupt-line.md).

Read means a Linux mainline device tree or driver at the commit above. Prices are from vendor and
press pages fetched 2026-12-01 unless marked recalled. QEMU's `virt` models both the ITS
(`gic-version=3`) and the AIA (`aia=aplic-imsic`). No board below has a QEMU machine of its own
(recalled, not re-read).

nife's aarch64 runners use a GICv2 under TCG by default, to match argon and the recorded baselines.
QEMU's `virt` with a GICv2 offers a GICv2m frame and no ITS, and under HVF QEMU gives a GICv2m
either way (`helpers/qemu-runner-aarch64.sh` in nife). `NIFE_GIC=3` under TCG gives it an ITS.
The kernel image's tests run again that way; step 2 also needs a system-image leg on GICv3.

| part, board | MSI path | buyable, rough price | bench fit |
|---|---|---|---|
| QEMU `virt`, aarch64 and riscv64 | ITS with `NIFE_GIC=3` under TCG; AIA | the runners today | the reason steps 2 to 4 exist: the move to virtio-pci |
| Rockchip RK3588 (Orange Pi 5, Rock 5B) | GIC-600 with two ITSes, every PCIe controller `msi-map`ped to one (read). Linux applies erratum RK3588001, which makes the ITS tables non-shareable (read), so caches need maintaining by hand. Two SMMUv3 nodes (read) | yes, about $100 to $200 (recalled) | a candidate for milestone 241 (what a fourth board would have to be for); serves steps 2 and 4 and 1068's step 4 |
| CIX P1 (Radxa Orion O6) | GICv3 ITS, five PCIe controllers `msi-map`ped (read) | yes, from about $200 (2025 press) | as RK3588, and a mini-ITX x16 slot |
| NXP i.MX 95 (FRDM-IMX95) | GICv3 ITS, PCIe `msi-map`ped (read) | yes, about 134 euros before tax; a Pro board $300 | possible; no milestone names it |
| NVIDIA Tegra264 (Jetson Thor) | GICv3 ITS, PCIe `msi-map`ped (read) | yes, about $3,500 (recalled) | argon's lineage, at a price no milestone has weighed |
| Qualcomm X Elite laptops (`hamoa`) | GICv3 ITS, PCIe `msi-map`ped (read) | yes, laptops | unlikely: no serial console |
| Ampere Altra | GICv3 ITS (recalled; ACPI, no device tree to read) | developer platform $3,999 at its 2022 launch | unlikely to be owned; see the cloud row |
| Oracle A1 and AWS Graviton guests | GICv3 ITS in the guest (recalled) | A1 free, Graviton metal by the hour | milestone 88 (nife on rented silicon); the likeliest real ITS nife meets |
| SpacemiT K3 (Pico-ITX, Jupiter 2) | APLIC and IMSIC (read). Its PCIe driver is under review, not in mainline; the series says its MSIs go to the IMSIC | yes since 2026-05, $299 to $639, stock uneven | the board of milestone 143 (silicon IOMMU: carrying 16b's driver to a board that ships the ratified spec); serves step 3 and 1068's step 2 |

Hardware with neither an ITS nor the AIA, read in the same trees except where marked:

- Raspberry Pi 5 (BCM2712): GIC-400, and two MIP blocks that give each vector its own GIC SPI (64
  and 8). About $60 to $80.
- NVIDIA Orin (Tegra234) and NXP i.MX 8M Plus: GICv3 without an ITS, and the DesignWare
  controller's built-in MSI on one `msi` line, argon's shape.
- SpacemiT K1, ESWIN EIC7700X, Tenstorrent Blackhole: a PLIC. For the EIC7700X and Blackhole,
  nobody read the PCIe MSI controller. Sophgo SG2042: a PLIC and a doorbell that gives each of 16
  vectors its own PLIC source (`msi-ranges`); SG2044 has the same shape with 512. UltraRISC DP1000 (Milk-V Titan,
  $329): a PLIC, per its merged PLIC quirk; an AIA was not established either way.

So three shapes exist. A translating controller (ITS, IMSIC) is steps 2 and 3. A doorbell with one
root source per vector (Pi 5, SG2044, GICv2m) fits `alloc_msi_vector` as it stands. A root-complex
controller that funnels many vectors onto one line (argon, radon, the DesignWare boards) needs a
demultiplexer; on argon it is a userspace program (door B).
