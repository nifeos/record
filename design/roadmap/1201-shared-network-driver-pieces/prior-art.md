# 1201: prior art, read at source

The appendix to [milestone 1201](../1201-shared-network-driver-pieces.md). The lane that wrote it
read each source below between 2026-12-01 and 2026-12-08 (UTC), at the commit or version named, rather than from memory.

| source | revision |
|---|---|
| `embassy-net-driver` | 0.2.0 from crates.io |
| `smoltcp` | 0.14.0 from crates.io |
| `ieee802_3_miim` | 0.10.0 from crates.io |
| embassy-rs/embassy | `ebfae5c3a1c4` (main, 2026-12-01) |
| embassy-rs/xarxa | `7097e5451fb6` (main, 2026-11-30) |
| openbsd/src | `5679229d3b07` (master, 2026-12-01) |
| freebsd/freebsd-src | `2b4bc0ffe940` (main, 2026-12-01) |
| openbsd/src | `67bfa48e18f3`, for `igc`, `rge`, `vio`, `mii.h`, `if.h`, `if_media.h` and `if_em.c` |
| NetBSD/src | `9a62250b4c30`, for `mii.h` |
| openbsd/src, freebsd/freebsd-src, NetBSD/src | `f3ca9d7dc2e4`, `72ddbb6854cc` and `292bf67766c2` (2026-12-08), for `ukphy_subr.c` and `mii_physubr.c` |
| freebsd/freebsd-src | `f5f924ebd309`, for `virtio_net.h`, `mii.h`, `if_em.c` and `e1000_82575.c` |
| redox-os/drivers | `20ffe4d7f4a8` (master) |
| oasis-tcs/virtio-spec | `bb1dd2e1fe89` (master, 2026-12-01) |

## The interface a stack drives

`embassy-net-driver` 0.2.0, `src/lib.rs`, 217 lines. `trait Driver` has `receive` and `transmit`,
each returning tokens and taking a task `Context`. It also has `link_state`, `capabilities` and
`hardware_address`, and a blanket implementation covers `&mut T`. `RxToken::consume` lends the
frame as `&mut [u8]`. `TxToken::consume` takes a length and cannot fail. `LinkState` is `Down` or
`Up`, with no speed or duplex. `Capabilities` holds the MTU, an optional burst size and checksum
offloads. Its only dependency is an optional `defmt` 0.3, and its license is MIT or Apache-2.0.
Versions: 0.1.0 on 2023-06-29 and 0.2.0 on 2023-10-18. Its changelog says 0.2.0 added IEEE 802.15.4
and `hardware_address` and removed `Medium`.

embassy-rs/embassy#6860 (a pull request) ("net: port to new xarxa") merged on 2026-08-29 as
embassy-rs/embassy@a9f18ed8af and deletes the `embassy-net-driver` directory. It moves `embassy-net` and every in-tree driver to `xarxa-driver`,
pinned by git revision. `embassy-net`'s unreleased changelog says drivers must now implement
`xarxa-driver` instead.

`xarxa-driver`, `xarxa-driver/src/lib.rs`, 425 lines, license 0BSD. `trait Driver` has
`capabilities`, `hardware_address` and `link_state` (`Up` by default). The buffer methods are
`rx_wanted`, `rx_give`, `receive`, `can_transmit` and `transmit(DriverBuf) -> Result<(), DriverBuf>`.
It also has `register_waker` behind the `async` feature, `poll_tx_timestamp` and
`set_multicast_filter`. A `DriverBuf` carries a raw `free` function pointer, so the stack lends
buffers the driver owns until it hands them back. After the 0.1.0 release of 2026-09-03 the trait
changed at least three times, none of them released. On 2026-10-02 the packet pool moved out of
`xarxa-driver` (`dc58bd9f52`). On 2026-10-03 headroom became a driver capability (`93228f1ec6`). On
2026-11-23 `PacketBuf` became `DriverBuf` (`0ff2904f89`).

smoltcp 0.14.0, `src/phy/mod.rs`. `trait Device` has `receive(timestamp)` and `transmit(timestamp)`,
which return tokens, and `capabilities()`. It has no link state and no hardware address; the
interface configuration holds the address. `DeviceCapabilities` holds the medium, MTU, burst size,
checksum offloads and segmentation offload.

FreeBSD `sys/net/iflib.h`. `struct if_txrx` splits transmit into `ift_txd_encap`, `ift_txd_flush`
and `ift_txd_credits_update`, and receive into `ift_rxd_available`, `ift_rxd_pkt_get`,
`ift_rxd_refill` and `ift_rxd_flush`. iflib owns the rings' bookkeeping and the driver fills
descriptors.

Redox `net/driver-network/src/lib.rs`, 290 lines. `trait NetworkAdapter` has `mac_address`,
`available_for_read`, `read_packet(&mut [u8]) -> Result<Option<usize>>` and `write_packet`. That is
the copy-in, copy-out shape of the two partsfoundry data planes.

## The clause 22 registers and the decode

OpenBSD `sys/dev/mii/ukphy_subr.c`, `ukphy_status`. It reads `MII_BMSR` twice and ORs the two
reads, because the link bit latches low; a set bit marks the link active. An isolated PHY reports
the medium `IFM_NONE` with no status bits, and loopback reports `IFM_LOOP`. With autonegotiation on
and incomplete, it reports `IFM_NONE`, and the link can still read active. It reads `MII_100T2CR`
and `MII_100T2SR` only when the PHY has `MIIF_HAVE_GTCR`, which `mii_physubr.c` sets when the
extended status register reports 1000BASE-T ability; otherwise it takes both as 0. Otherwise it ANDs `MII_ANAR` with `MII_ANLPAR` and takes the highest common ability:
1000BASE-T full, then half, then 100BASE-TX full, 100BASE-T4, 100BASE-TX half, 10BASE-T full,
10BASE-T half. At full duplex it adds the flow-control result of `mii_phy_flowstatus`, and at
1000BASE-T with the master bit set it adds `IFM_ETH_MASTER`. With autonegotiation off it reports
the configured media. FreeBSD's copy of the
file keeps the same order. NetBSD's reads `MII_BMSR` twice into one variable, so the second read
decides, and gates registers 9 and 10 the same way. All three carry the NetBSD Foundation's
two-clause license.
`designware_ethernet`'s `link_from_registers` follows this order and cites it. It returns `None` for
a link bit of 0, an isolated PHY, incomplete autonegotiation or no common ability. Its `read_link`
keeps the second status read, as NetBSD does, and reads registers 9 and 10 only when the extended
status register reports 1000BASE-T.

OpenBSD `sys/dev/mii/mii.h` names the registers `MII_BMCR` 0x00, `MII_BMSR` 0x01, `MII_PHYIDR1`
0x02, `MII_PHYIDR2` 0x03, `MII_ANAR` 0x04, `MII_ANLPAR` 0x05, `MII_100T2CR` 0x09 and `MII_100T2SR`
0x0a. OpenBSD's `mii_physubr.c` holds `mii_phy_auto` and `mii_phy_update`, and FreeBSD's holds the
same pair. `mii.h` holds the register names `designware_ethernet` gives as doc aliases, and
NetBSD's and FreeBSD's copies agree on every value the names appendix uses.

`ieee802_3_miim` 0.10.0, 1,785 lines. `trait Mdio` reads with
`fn read(&mut self, phy: PhyAddress, reg: RegisterAddress) -> u16`, which cannot fail. Both
arguments are newtypes over `u8` whose `const fn new` returns `None` for a value over 31. `trait Miim` adds typed register access,
`status`, `phy_link_up` and `phy_ident`. `link_state.rs` (499 lines) runs autonegotiation as a
state machine. `LinkSpeed` has `Mbps10`, `Mbps100` and `Mbps1000`. `mmd.rs` reaches clause 45
devices through clause 22 registers 13 and 14. It depends on `bitbybit` and `arbitrary-int` and has
no Kani harness.

## The link vocabulary

OpenBSD `sys/net/if_media.h` defines `IFM_1000_T`, `IFM_2500_T`, `IFM_5000_T`, `IFM_10G_T` and
`IFM_FDX`, apart from `sys/dev/mii`. Each `IFM_*_T` names a medium, such as 2.5GBASE-T, not a
rate; `IFM_FDX` is an option.
OpenBSD's `sys/net/if.h` carries the rate itself as `u_int64_t ifi_baudrate` in `struct if_data`,
with `IF_Mbps` and `IF_Gbps` to build it, so OpenBSD holds the rate as a number, not as a list.

FreeBSD `sys/dev/virtio/network/virtio_net.h` defines `VIRTIO_NET_F_STATUS`, `VIRTIO_NET_S_LINK_UP`
and `VIRTIO_NET_F_SPEED_DUPLEX`, with a 32-bit `speed` and an 8-bit `duplex` in the device
configuration. Its comment makes every speed from 0 to `INT_MAX` legal, in units of 1 Mbit/s, and
any other value unknown. Its comment on `duplex` (lines 94 and 95) makes 0x00 half and 0x01 full.

The virtio specification contradicts itself on duplex, in `device-types/net/description.tex`. Its
section "Device configuration layout" (lines 254 and 255) makes 0x01 full and 0x00 half, as
FreeBSD's header does. Its section "Device Requirements: Device configuration layout" (lines 314 to
316) makes 0x00 full and 0x01 half, the reverse. Its section "Driver Requirements: Device
configuration layout" makes the driver treat any other value as unknown and does not settle the
two. A driver that follows FreeBSD's header and the descriptive text reads 0x01 as full duplex. A
device built to the normative text reports the opposite, and no driver can tell which it faces.
OpenBSD `sys/dev/pv/if_vio.c`, `vio_link_state`, starts at `LINK_STATE_FULL_DUPLEX`. Only with
`VIRTIO_NET_F_STATUS` negotiated does it read the status word, and it reports the link down when
`VIRTIO_NET_S_LINK_UP` is clear. It defines `VIRTIO_NET_F_SPEED_DUPLEX` but does not request it,
and reports the medium as `IFM_AUTO` with no rate. So without `VIRTIO_NET_F_STATUS` the link is up,
at full duplex, with no speed.

OpenBSD `sys/dev/pci/if_rge.c` claims the RTL8126 and RTL8127. `rge_ifmedia_sts` reports
`IFM_5000_T` and `IFM_10G_T`, and on the RTL8127ATF fiber part it reports full duplex with a
10-gigabit fiber medium. `rge_ifmedia_upd` sets `if_baudrate` to `IF_Gbps(5)` or `IF_Gbps(10)` for
those media.

FreeBSD `sys/dev/e1000/e1000_82575.c`, `e1000_get_pcs_speed_and_duplex_82575`. On the I354 it
reports `SPEED_2500` at full duplex when `STATUS` carries the 2.5-gigabit strap bit
(`E1000_STATUS_2P5_SKU`) and not its override. FreeBSD's `if_em.c` claims
`E1000_DEV_ID_I354_BACKPLANE_2_5GBPS` and OpenBSD's claims `PCI_PRODUCT_INTEL_I354_BP_2_5GBPS`; OpenBSD reports no 2.5-gigabit rate for it.

## Where the new chips read speed

OpenBSD `sys/dev/pci/igc_mac.c`, `igc_get_speed_and_duplex_copper_generic`, reads `IGC_STATUS` and
maps `IGC_STATUS_SPEED_2500` to `SPEED_2500`. OpenBSD `if_rge.c`, `rge_ifmedia_sts`, reads the
MAC's `RGE_PHYSTAT` (0x6c): bit 0x1 is full duplex, and bits 0x4, 0x8, 0x10, 0x400, 0x1000 and
0x4000 are 10 through 10000 Mbit/s. A link at 1000 Mbit/s or above is full duplex. With no speed
bit it knows, it reports the link active with no medium. It reports no master or slave role.

## Where the new chips advertise 2.5 gigabits

OpenBSD `sys/dev/pci/igc_phy.c`, `igc_phy_setup_autoneg`, sets `CR_2500T_FD_CAPS` (0x0080) in
`ANEG_MULTIGBT_AN_CTRL` (0x0020) of device `STANDARD_AN_REG_MASK` (7), MMD 7 register 32, to
advertise 2.5GBASE-T full duplex. It refuses a half-duplex request at 2.5 gigabits.
`igc_read_phy_reg_gpy` splits an offset at `GPY_MMD_SHIFT` (16) into device and register for
`igc_read_xmdio_reg`. `__igc_access_xmdio_reg` writes clause 22 registers 13 and 14 (`IGC_MMDAC`,
`IGC_MMDAAD`, in `igc_regs.h`) with `IGC_MMDAC_FUNC_DATA` (0x4000, in `igc_defines.h`), and ends by
writing 0 to register 13. Each of those calls goes through `igc_write_phy_reg_gpy` or
`igc_read_phy_reg_gpy`, which take and release the firmware semaphore once per register access.
OpenBSD's `mii.h` names the pair for every PHY `MII_MMDACR` (0x0d) and `MII_MMDAADR` (0x0e), with
`MMDACR_FN_DATANPI` 0x4000; NetBSD's agrees on the values and spells the data function
`MMDACR_FN_DATA`. No BSD source this lane read names 7.33.

OpenBSD `if_rge.c`, `rge_ifmedia_upd`, writes `RGE_ADV_2500TFDX` (0x0080), `RGE_ADV_5000TFDX`
(0x0100) and `RGE_ADV_10000TFDX` (0x1000) into PHY register 0xa5d4, at the bit positions 7.32 holds
in the names appendix.

## Measured demand

From crates.io on 2026-12-08; "90 days" is the site's recent-downloads figure.

| crate | total downloads | 90 days | dependents | last release |
|---|---|---|---|---|
| `embassy-net-driver` | 2,825,383 | 1,065,221 | 18 | 2023-10-18 |
| `xarxa-driver` | 156,210 | 155,626 | 3 | 2026-12-03 (0.2.0) |
| `ieee802_3_miim` | 84,243 | 31,255 | 2 | 2026-08-25 |
| `mdio` | 31,952 | 1,408 | 2 | 2022-10-01 |
| `eth-mdio-phy` | 626 | 407 | 3 | 2026-06-09 |
| `smoltcp` | 11,914,983 | 3,989,456 | 147 | 2026-08-17 |

`ieee802_3_miim` (MIT or Apache-2.0) is the one close comparable for the PHY crate. Its `Mdio` trait
cannot fail, it depends on `bitbybit` and `arbitrary-int`, its speeds read `Mbps10` and
`Mbps1000`, and it carries no Kani proof. Taking it would have meant a third-party dependency, an
MDIO read with no timeout, and names the ratified rules refuse.

