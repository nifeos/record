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

## The interface a stack drives

`embassy-net-driver` 0.2.0, `src/lib.rs`, 217 lines. `trait Driver` has `receive` and `transmit`,
each returning tokens and taking a task `Context`. It also has `link_state`, `capabilities` and
`hardware_address`, and a blanket implementation covers `&mut T`. `RxToken::consume` lends the
frame as `&mut [u8]`. `TxToken::consume` takes a length and cannot fail. `LinkState` is `Down` or
`Up`, with no speed or duplex. `Capabilities` holds the MTU, an optional burst size and checksum
offloads. Its only dependency is an optional `defmt` 0.3, and its licence is MIT or Apache-2.0.
Versions: 0.1.0 on 2023-06-29 and 0.2.0 on 2023-10-18. Its changelog says 0.2.0 added IEEE 802.15.4
and `hardware_address` and removed `Medium`.

embassy-rs/embassy@daac2c6ab5 (2026-08-28, "net: port to new xarxa") deletes the
`embassy-net-driver` directory. It moves `embassy-net` and every in-tree driver to `xarxa-driver`,
pinned by git revision. `embassy-net`'s unreleased changelog says drivers must now implement
`xarxa-driver` instead.

`xarxa-driver`, `xarxa-driver/src/lib.rs`, 425 lines, licence 0BSD. `trait Driver` has
`capabilities`, `hardware_address` and `link_state` (`Up` by default). The buffer methods are
`rx_wanted`, `rx_give`, `receive`, `can_transmit` and `transmit(DriverBuf) -> Result<(), DriverBuf>`.
It also has `register_waker` behind the `async` feature, `poll_tx_timestamp` and
`set_multicast_filter`. A `DriverBuf` carries a raw `free` function pointer, so the stack lends
buffers the driver owns until it hands them back. A commit of 2026-11-23, after the 0.1.0 release of
2026-09-03, renames `PacketBuf` to `DriverBuf`.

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

OpenBSD `sys/dev/mii/ukphy_subr.c`, `ukphy_status`. It reads `MII_BMSR` twice, because the link bit
latches low. An isolated PHY reports no media. With autonegotiation on and incomplete, it reports
none. Otherwise it ANDs `MII_ANAR` with `MII_ANLPAR` and takes the highest common ability:
1000BASE-T full, then half, then 100BASE-TX full, 100BASE-T4, 100BASE-TX half, 10BASE-T full,
10BASE-T half. With autonegotiation off it reports the configured media. FreeBSD's copy of the
file keeps the same order. Both carry the NetBSD Foundation's two-clause licence.
`designware_ethernet`'s `link_from_registers` follows this order and cites it.

OpenBSD `sys/dev/mii/mii.h` names the registers `MII_BMCR` 0x00, `MII_BMSR` 0x01, `MII_PHYIDR1`
0x02, `MII_PHYIDR2` 0x03, `MII_ANAR` 0x04, `MII_ANLPAR` 0x05, `MII_100T2CR` 0x09 and `MII_100T2SR`
0x0a. OpenBSD's `mii_physubr.c` holds `mii_phy_auto` and `mii_phy_update`, and FreeBSD's holds the
same pair.

Linux `drivers/net/phy/phy-core.c`, `phy_resolve_aneg_linkmode`. It ANDs the partner's and its own
advertised link-mode bitmaps, looks up the fastest common mode in a capability table and sets speed
and duplex. Pause resolution follows in `phy_resolve_aneg_pause`. `phy_device.c` has
`genphy_read_lpa` and `genphy_read_status`, which read the clause 22 registers into the bitmaps.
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
Linux `include/uapi/linux/virtio_net.h` defines `VIRTIO_NET_F_STATUS`, `VIRTIO_NET_S_LINK_UP` and
`VIRTIO_NET_F_SPEED_DUPLEX`, with a 32-bit `speed` and an 8-bit `duplex` in the device
configuration.

## Where the new chips read speed

Linux `drivers/net/ethernet/intel/igc/igc_mac.c`, `igc_get_speed_and_duplex_copper`, reads
`IGC_STATUS` and maps `IGC_STATUS_SPEED_2500` to `SPEED_2500`. Linux
`drivers/net/phy/realtek/realtek_main.c`, `rtl822x_read_status`, runs `rtlgen_read_status`, which
reads `RTL_PHYSR` (`MII_RESV2`, 0x1a). It then reads the partner's 2.5G ability from the vendor
register set `MDIO_MMD_VEND2`.
