# 1201: the link vocabulary, case by case

The appendix to [milestone 1201](../1201-shared-network-driver-pieces.md), for door E. It lists every
case the shared `Link` must hold, sets how a driver maps what it reads onto `Link`, and separates
reporting the link from programming the MAC. The sources are in the
[prior-art appendix](prior-art.md), at the commits it names.

## The cases

The crate names follow §333 (how the Ethernet driver crates are named).

| source | speed | duplex |
|---|---|---|
| `designware_ethernet_quality_of_service`, `e1000e_ethernet`, `r8168_ethernet`, `igb_ethernet` | 10, 100 or 1000 Mbit/s | half or full |
| `r8125_ethernet` (1198), `igc_ethernet` (1200) | 2500 Mbit/s as well | full at 2500 |
| `igb_ethernet` on the I354's 2.5-gigabit backplane part | 2500 Mbit/s | full |
| future `r8126_ethernet` and `r8127_ethernet` | 5000 and 10000 Mbit/s | full |
| `virtual_io_network` with `VIRTIO_NET_F_SPEED_DUPLEX` | any number from 0 to `INT_MAX`; any other value means unknown | half, full or unknown |
| `virtual_io_network` without it | unknown | unknown |
| `virtual_io_network` without `VIRTIO_NET_F_STATUS` | link assumed up, speed and duplex unknown | unknown |

Milestone 1198 (a driver crate for the Realtek RTL8125 2.5-gigabit family) covers the RTL8125 alone.
The RTL8126 and RTL8127 get crates of their own when a milestone takes them up. FreeBSD's
`e1000_get_pcs_speed_and_duplex_82575` reports 2500 Mbit/s at full duplex for the I354 when
`STATUS` carries the 2.5-gigabit strap bit and not its override. OpenBSD's `em` claims
the part but reports no 2.5-gigabit rate. Without `VIRTIO_NET_F_STATUS`, OpenBSD's `vio` takes the
link as up at full duplex; `Up` holds that duplex as `None`, since the device states none.

## From registers to `Link`

`Up` means frames can flow, and `Down` means they cannot. Each rule below names what the
recommended mapping follows.

- Autonegotiation enabled and not complete: `Down`. `designware_ethernet_quality_of_service`'s
  `link_from_registers` returns `None` here. OpenBSD's `ukphy_status` differs: it can report the
  link active with the medium `IFM_NONE`. `Link` follows the crate, since no frame flows before both
  ends agree.
- Autonegotiation complete with no ability both ends share: `Down`, for the same reason.
  `ukphy_status` reports `IFM_NONE` and `link_from_registers` returns `None`.
- An isolated PHY: `Down`. `ukphy_status` reports `IFM_NONE` with no status bits.
- Link up at a rate the driver cannot name: `Up` with no speed. OpenBSD's `rge_ifmedia_sts` reads the
  RTL8125's `RGE_PHYSTAT` and, when it finds no speed bit it knows, reports the link active with no
  medium. It still sets the duplex, so the duplex stays known.
- Loopback: no state of its own. Loopback is a mode the driver sets, through bit 0x4000 of register 0
  or a MAC bit such as `mac_configuration`'s `loopback` argument. `ukphy_status` reports it as the
  medium `IFM_LOOP`, which is a mode word, not a link word.
- A link the driver has not looked at: no variant. `Link` holds no "unknown link" state. A driver
  that has not checked says so in its own type, as `e1000e_ethernet`'s `NotChecked` does, and a read
  that fails returns the bus's error.

Flow control, the leader or follower role, and loopback all sit outside `Link` today. OpenBSD's `ukphy_status`
reports flow control through `mii_phy_flowstatus` and the gigabit master role as `IFM_ETH_MASTER`.
Door E1's shape
lets `Up` gain such fields later as accessors.

## Reporting the link and programming the MAC

Two jobs read a speed. A network stack needs only up or down. The person or tool that inspects an
interface wants speed and duplex too, as `ifconfig` shows them on the BSDs.
In nife, `components/src/nic_device.rs` would pass them on. The driver itself needs the speed to set
its MAC's timing and port bits, and that job never leaves the driver.

Programming matches a closed set of rates:

- `designware_ethernet_quality_of_service`'s `mac_configuration` and `start`, in
  `network_interface_controller.rs` at lines 619 and 676, match its `LinkSpeed` exhaustively. So does
  its Kani harness, in `proofs.rs` around line 83.
- `e1000e_ethernet`'s `transmit_gap_and_receive_configuration` and `configure_for_speed`, in
  `platform_controller_hub/link.rs`, do the same.

A MAC runs only the rates it has, and no exhaustive match can cover an open number. So the shared
`Link` is what a driver reports, and each driver keeps a private closed speed type to program its
MAC. Under G4, ruled A on 2026-12-08 UTC and amended on 2026-12-25 UTC,
`designware_ethernet_quality_of_service`'s `mac_configuration` and `start` take the shared `Up`.
They refuse a speed other than 10, 100 or 1000 Mbit/s, or an unknown duplex, with
`link::UnsupportedLinkError`; its own `Link` and `LinkSpeed` leave its interface. `e1000e_ethernet` keeps a private enum.

## What the number costs (E2)

With a number, a driver converts in both directions. To report, it turns its closed speed into a
`MegabitsPerSecond`, which always succeeds. To program the MAC from the shared decode, it turns the
number back into its closed speed. That match needs an arm for a rate the MAC lacks, which
`designware_ethernet_quality_of_service` answers with `link::UnsupportedLinkError`. Clause 22 never yields
such a rate, but the type cannot say so.

The decode's Kani proof therefore changes as it moves. Its match over three `LinkSpeed` variants
becomes checks that the number is 10, 100 or 1000, and the extended-status path that call D adds
joins the harness. An enum of named rates would not save this. A shared enum stays
`#[non_exhaustive]`, so every driver outside the crate still needs the fallback arm.

The BSDs back a number as well. `IFM_2500_T` names a medium, 2.5GBASE-T, rather than a rate.
OpenBSD's and FreeBSD's `struct if_data` carry the rate as a 64-bit count of bits per second,
`ifi_baudrate`, in `net/if.h`; door E2's option B is that form. One limit of option A holds: a whole number of megabits cannot hold Wi-Fi's fractional rates, such as 5.5 Mbit/s. That
limit argues for keeping Ethernet in the link crate's name.

## `e1000e_ethernet`'s side

`LinkReport { NotChecked, Down, Up { speed, full_duplex } }` becomes
`LinkReport { NotChecked, Checked(Link) }`. The public `LinkSpeed` and its `megabits_per_second`
leave the crate's interface. A private enum keeps the three rates for
`transmit_gap_and_receive_configuration` and `configure_for_speed`. `LinkSpeed::from_status` becomes
the private free function `speed_from_status(status: u32)`, which returns that enum and still
follows FreeBSD's `e1000_get_speed_and_duplex_copper_generic`.
