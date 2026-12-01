# 1201: prior art, read at source

The appendix to [milestone 1201](../1201-shared-network-driver-pieces.md). The lane that wrote it
read each source below on 2026-12-01 (UTC), at the commit or version named, rather than from memory.

| source | revision |
|---|---|
| `embassy-net-driver` | 0.2.0 from crates.io |
| `smoltcp` | 0.14.0 from crates.io |
| `ieee802_3_miim` | 0.10.0 from crates.io |
| embassy-rs/embassy | `ebfae5c3a1c4` (main, 2026-12-01) |
| embassy-rs/xarxa | `7097e5451fb6` (main, 2026-11-30) |
| torvalds/linux | `19cc08c1a6a6` (master, 2026-11-30) |
| openbsd/src | `5679229d3b07` (master, 2026-12-01) |
| freebsd/freebsd-src | `2b4bc0ffe940` (main, 2026-12-01) |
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

embassy-rs/embassy PR #6860 ("net: port to new xarxa") merged on 2026-08-29 as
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

Linux `include/linux/netdevice.h`. `struct net_device_ops` holds 93 function pointers, among them
`ndo_open`, `ndo_stop`, `ndo_start_xmit` and `ndo_set_mac_address`. A driver reports the link
through `netif_carrier_on` and `netif_carrier_off`, not through an operation.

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
file keeps the same order. Both carry the NetBSD Foundation's two-clause license.
`designware_ethernet`'s `link_from_registers` follows this order and cites it. It returns `None` for
a link bit of 0, an isolated PHY, incomplete autonegotiation or no common ability. Its `read_link`
discards the first status read rather than ORing the two, and always reads registers 9 and 10.

OpenBSD `sys/dev/mii/mii.h` names the registers `MII_BMCR` 0x00, `MII_BMSR` 0x01, `MII_PHYIDR1`
0x02, `MII_PHYIDR2` 0x03, `MII_ANAR` 0x04, `MII_ANLPAR` 0x05, `MII_100T2CR` 0x09 and `MII_100T2SR`
0x0a. OpenBSD's `mii_physubr.c` holds `mii_phy_auto` and `mii_phy_update`, and FreeBSD's holds the
same pair.

Linux `drivers/net/phy/phy-core.c`, `phy_resolve_aneg_linkmode`. It ANDs the partner's and its own
advertised link-mode bitmaps, looks up the fastest common mode in a capability table and sets speed
and duplex. Pause resolution follows in `phy_resolve_aneg_pause`. `phy_device.c` has
`genphy_read_lpa` and `genphy_read_status`, which read the clause 22 registers into the bitmaps.
Its `genphy_update_link` clears the link when autonegotiation is enabled and not complete.
`include/uapi/linux/mii.h` holds the register names `designware_ethernet` gives as doc aliases.

`ieee802_3_miim` 0.10.0, 1,785 lines. `trait Mdio` reads with
`fn read(&mut self, phy, reg) -> u16`, which cannot fail. `trait Miim` adds typed register access,
`status`, `phy_link_up` and `phy_ident`. `link_state.rs` (499 lines) runs autonegotiation as a
state machine. `LinkSpeed` has `Mbps10`, `Mbps100` and `Mbps1000`. `mmd.rs` reaches clause 45
devices through clause 22 registers 13 and 14. It depends on `bitbybit` and `arbitrary-int` and has
no Kani harness.

## The link vocabulary

OpenBSD `sys/net/if_media.h` defines `IFM_1000_T`, `IFM_2500_T` and `IFM_FDX`, apart from
`sys/dev/mii`. Linux `include/uapi/linux/ethtool.h` defines `SPEED_10` to `SPEED_2500` and
`DUPLEX_HALF`, `DUPLEX_FULL` and `DUPLEX_UNKNOWN`, apart from phylib.
Linux `ethtool.h` also defines `SPEED_5000`, `SPEED_10000` and `SPEED_UNKNOWN` (-1).
`ethtool_validate_speed` accepts a speed up to `INT_MAX` or `SPEED_UNKNOWN`, so Linux holds speed
as a number, not as a list.

OpenBSD's `IFM_2500_T` names a medium, 2.5GBASE-T, not a rate. OpenBSD's `sys/net/if.h` carries the
rate itself as `u_int64_t ifi_baudrate` in `struct if_data`, so the BSDs hold a number as well.

Linux `include/uapi/linux/virtio_net.h` defines `VIRTIO_NET_F_STATUS`, `VIRTIO_NET_S_LINK_UP` and
`VIRTIO_NET_F_SPEED_DUPLEX`, with a 32-bit `speed` and an 8-bit `duplex` in the device
configuration. Its comment makes every speed from 0 to `INT_MAX` legal, in units of 1 Mbit/s, and
any other value unknown. A duplex of 0 is half, 1 is full, and any other value is unknown.
The virtio specification, `device-types/net/description.tex`, says the same in its descriptive text
(0x01 full, 0x00 half). Its device-normative text says the reverse: 0x00 full, 0x01 half.
`drivers/net/virtio_net.c` starts at `SPEED_UNKNOWN` and `DUPLEX_UNKNOWN` (`virtnet_init_settings`).
It keeps them unless `VIRTIO_NET_F_SPEED_DUPLEX` is negotiated and the values pass validation
(`virtnet_update_settings`). Without `VIRTIO_NET_F_STATUS` it sets `VIRTIO_NET_S_LINK_UP` itself,
so the link is up with speed and duplex unknown.

Linux `drivers/net/ethernet/realtek/r8169_main.c` names the RTL8126A and RTL8127A. With the RTL8127
in its fiber mode it reports `SPEED_10000` and `DUPLEX_FULL`.

Linux `drivers/net/ethernet/intel/igb/igb_ethtool.c`, `igb_get_link_ksettings`. On the I354
backplane part (`E1000_DEV_ID_I354_BACKPLANE_2_5GBPS`) it reports `SPEED_2500` when `STATUS` carries
the 2.5-gigabit bit and not its override. It reports full duplex for every medium other than copper.

## Where the new chips read speed

Linux `drivers/net/ethernet/intel/igc/igc_mac.c`, `igc_get_speed_and_duplex_copper`, reads
`IGC_STATUS` and maps `IGC_STATUS_SPEED_2500` to `SPEED_2500`. Linux
`drivers/net/phy/realtek/realtek_main.c`, `rtl822x_read_status`, runs `rtlgen_read_status`, which
reads `RTL_PHYSR` (`MII_RESV2`, 0x1a). It then reads the partner's 2.5G ability from the vendor
register set `MDIO_MMD_VEND2`. `rtlgen_decode_physr` takes duplex from bit 3 and maps six speed codes
to 10 through 10000 Mbit/s. For any other code it leaves the speed as it was, `SPEED_UNKNOWN` at
first. At 1000 Mbit/s and above it sets `master_slave_state` from bit 11.

## Where the new chips advertise 2.5 gigabits

Linux `drivers/net/ethernet/intel/igc/igc_phy.c`, `igc_phy_setup_autoneg`, sets
`CR_2500T_FD_CAPS` (0x0080) in `IGC_ANEG_MULTIGBT_AN_CTRL`, MMD 7 register 32, to advertise
2.5GBASE-T full duplex. A half-duplex request at 2.5 gigabits is refused. `igc_read_phy_reg_gpy`
sends an offset with a device address in its high half to `igc_read_xmdio_reg`, and
`__igc_access_xmdio_reg` writes clause 22 registers 13 and 14 (`IGC_MMDAC`, `IGC_MMDAAD`) with
`IGC_MMDAC_FUNC_DATA` (0x4000, in `igc_defines.h`), and ends by writing 0 to register 13. Each of
those calls goes through `igc_write_phy_reg_gpy` or `igc_read_phy_reg_gpy`, which take and release
the firmware semaphore once per register access. `include/uapi/linux/mii.h` names the pair for every
PHY as `MII_MMD_CTRL` and `MII_MMD_DATA`, with `MII_MMD_CTRL_NOINCR` 0x4000. `include/uapi/linux/mdio.h`
names 7.32 `MDIO_AN_10GBT_CTRL` and 7.33 `MDIO_AN_10GBT_STAT`, with the 2.5G, 5G and 10G bits the
names appendix lists.

Linux `realtek_main.c`, `rtl822x_config_aneg`, writes the same three advertisement bits into
`RTL_MDIO_AN_10GBT_CTRL` (0xa5d4) in `MDIO_MMD_VEND2`, a vendor copy of 7.32.

## Measured demand

From crates.io on 2026-12-01; "90 days" is the site's recent-downloads figure.

| crate | total downloads | 90 days | dependents | last release |
|---|---|---|---|---|
| `embassy-net-driver` | 2,720,903 | 1,000,432 | 17 | 2023-10-18 |
| `xarxa-driver` | 137,143 | 137,143 | 0 | 2026-09-03 |
| `ieee802_3_miim` | 81,070 | 31,088 | 2 | 2026-08-25 |
| `mdio` | 31,873 | 1,483 | 2 | 2022-10-01 |
| `eth-mdio-phy` | 587 | 375 | 3 | 2026-06-09 |

`ieee802_3_miim` (MIT or Apache-2.0) is the one close comparable for the PHY crate. Its `Mdio` trait
cannot fail, it depends on `bitbybit` and `arbitrary-int`, its speeds read `Mbps10` and
`Mbps1000`, and it carries no Kani proof. Taking it would have meant a third-party dependency, an
MDIO read with no timeout, and names the ratified rules refuse.

