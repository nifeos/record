# 1201: the public names the two crates would add

The appendix to [milestone 1201](../1201-shared-network-driver-pieces.md), for door G. Every name
here is provisional until the architect rules G. This lane read today's names on 2026-12-01 (UTC) at
partsfoundry/designware_ethernet_quality_of_service@1495f95 and partsfoundry/e1000e_ethernet@825c823. In both crates today the
register constants are `pub(crate)`, except `e1000e`'s control register, which is `pub`. In the
shared crate each becomes public, so each becomes a published name. §333 (how the Ethernet driver
crates are named) renames the two crates `designware_ethernet_quality_of_service` and
`e1000e_ethernet`; the tables below use the names at those commits.

## Crates

| crate | holds | alternatives |
|---|---|---|
| `ethernet_physical_layer_device` | the registers, `ManagementDataIo`, the helpers and the decode | `media_independent_interface`, after the IEEE term for the clause 22 register set |
| `ethernet_link_state` (recommended) | `Link`, `MegabitsPerSecond`, `Duplex` | `ethernet_link`; `network_link`, not tied to Ethernet |

`ethernet_link` can read as the link layer, the MAC's layer. The crate holds the physical link's state, so the recommendation spells
that out. All four crate names were free on crates.io on 2026-12-01.

## Types and functions

| name | crate | from |
|---|---|---|
| `Link`, with variants `Down` and `Up { speed, duplex }` | link | new; what every driver reports |
| `Link::up`, the constructor of door E1's option A | link | new |
| `MegabitsPerSecond`, with `new` and `get` | link | new; replaces `megabits_per_second` |
| `Duplex`, with variants `Half`, `Full` and `Unknown` | link | new; replaces `full_duplex: bool` in reports |
| `ManagementDataIo`, with `read`, `write` and the associated type `Error` | PHY | `designware_ethernet`, which has a concrete `Error` |
| `physical_layer_device_id`, `is_link_up`, `restart_autonegotiation` | PHY | `designware_ethernet` |
| `read_link`, which reads the registers and runs the decode | PHY | `designware_ethernet`'s Motorcomm module |
| `read_manageable_device_register`, `write_manageable_device_register` | PHY | new, the clause 45 reach through registers 13 and 14 |

## Ratified names this changes

- `e1000e`'s `LinkReport { NotChecked, Down, Up { speed, full_duplex } }` becomes
  `LinkReport { NotChecked, Checked(Link) }`. `Checked` is a new name.
- `e1000e`'s public `LinkSpeed` and its `megabits_per_second` leave the crate's interface. A private
  enum keeps the three rates for the MAC.
- `designware_ethernet`'s `LinkSpeed` and `Link { speed, full_duplex }` stay public, as the input to
  `mac_configuration` and `start`. Its `Link` then shares a name with the shared crate's `Link`
  under a different path. The maintainer's provisional call keeps both, since the paths differ and
  each name says what it holds in its own crate.

## Clause 22 registers and bits

The shared crate takes `designware_ethernet`'s spellings, which already follow the ratified rules.
Each register is a `u8`, each bit a `u16`. Each carries `e1000e`'s documentation style, as ruled
under door B: a doc alias for the standard's name, doc aliases for the OpenBSD and FreeBSD names,
and a citation of its source file. The last column shows where `e1000e` spells the same
thing differently today.

| shared name | value | `e1000e` today |
|---|---|---|
| `BASIC_MODE_CONTROL_REGISTER` | 0x00 | `PHYSICAL_LAYER_DEVICE_CONTROL_REGISTER`, a `u32` with Intel's page encoding |
| `BASIC_MODE_CONTROL_SPEED_1000_MEGABITS_PER_SECOND` (respelled) | 0x0040 | |
| `BASIC_MODE_CONTROL_FULL_DUPLEX` | 0x0100 | |
| `BASIC_MODE_CONTROL_AUTONEGOTIATION_RESTART` | 0x0200 | `MII_CR_RESTART_AUTO_NEG` |
| `BASIC_MODE_CONTROL_ISOLATE` | 0x0400 | |
| `BASIC_MODE_CONTROL_POWER_DOWN` (added) | 0x0800 | |
| `BASIC_MODE_CONTROL_AUTONEGOTIATION_ENABLE` | 0x1000 | `MII_CR_AUTO_NEG_EN` |
| `BASIC_MODE_CONTROL_SPEED_100_MEGABITS_PER_SECOND` (respelled) | 0x2000 | |
| `BASIC_MODE_CONTROL_LOOPBACK` (added) | 0x4000 | |
| `BASIC_MODE_CONTROL_RESET` | 0x8000 | |
| `BASIC_MODE_STATUS_REGISTER` | 0x01 | `PHYSICAL_LAYER_DEVICE_STATUS_REGISTER`, `u32` |
| `BASIC_MODE_STATUS_LINK_STATUS` | 0x0004 | `PHYSICAL_LAYER_DEVICE_STATUS_LINK` |
| `BASIC_MODE_STATUS_AUTONEGOTIATION_COMPLETE` | 0x0020 | |
| `BASIC_MODE_STATUS_EXTENDED_STATUS` (added) | 0x0100 | |
| `PHYSICAL_LAYER_DEVICE_ID_1_REGISTER` | 0x02 | `PHYSICAL_LAYER_DEVICE_IDENTIFIER_WORD_1_REGISTER`, `u32` |
| `PHYSICAL_LAYER_DEVICE_ID_2_REGISTER` | 0x03 | `PHYSICAL_LAYER_DEVICE_IDENTIFIER_WORD_2_REGISTER`, `u32` |
| `AUTONEGOTIATION_ADVERTISEMENT_REGISTER` | 0x04 | `PHYSICAL_LAYER_DEVICE_AUTONEGOTIATION_ADVERTISEMENT_REGISTER`, `u32` |
| `AUTONEGOTIATION_ADVERTISEMENT_10BASE_T` | 0x0020 | `NWAY_AR_10_MEGABITS_HALF_DUPLEX_CAPABILITY` |
| `AUTONEGOTIATION_ADVERTISEMENT_10BASE_T_FULL_DUPLEX` | 0x0040 | `NWAY_AR_10_MEGABITS_FULL_DUPLEX_CAPABILITY` |
| `AUTONEGOTIATION_ADVERTISEMENT_100BASE_TWISTED_PAIR` | 0x0080 | `NWAY_AR_100_MEGABITS_HALF_DUPLEX_CAPABILITY` |
| `AUTONEGOTIATION_ADVERTISEMENT_100BASE_TWISTED_PAIR_FULL_DUPLEX` | 0x0100 | `NWAY_AR_100_MEGABITS_FULL_DUPLEX_CAPABILITY` |
| `AUTONEGOTIATION_ADVERTISEMENT_100BASE_T4` (added) | 0x0200 | |
| `AUTONEGOTIATION_ADVERTISEMENT_PAUSE` | 0x0400 | `NWAY_AR_PAUSE` |
| `AUTONEGOTIATION_ADVERTISEMENT_ASYMMETRIC_PAUSE` | 0x0800 | `NWAY_AR_ASYMMETRIC_PAUSE_DIRECTION` |
| `AUTONEGOTIATION_LINK_PARTNER_ABILITIES_REGISTER` | 0x05 | |
| `AUTONEGOTIATION_LINK_PARTNER_10BASE_T` | 0x0020 | |
| `AUTONEGOTIATION_LINK_PARTNER_10BASE_T_FULL_DUPLEX` | 0x0040 | |
| `AUTONEGOTIATION_LINK_PARTNER_100BASE_TWISTED_PAIR` | 0x0080 | |
| `AUTONEGOTIATION_LINK_PARTNER_100BASE_TWISTED_PAIR_FULL_DUPLEX` | 0x0100 | |
| `AUTONEGOTIATION_LINK_PARTNER_100BASE_T4` | 0x0200 | |
| `AUTONEGOTIATION_LINK_PARTNER_PAUSE` (added) | 0x0400 | |
| `AUTONEGOTIATION_LINK_PARTNER_ASYMMETRIC_PAUSE` (added) | 0x0800 | |
| `CONTROL_1000BASE_T_REGISTER` | 0x09 | `PHYSICAL_LAYER_DEVICE_1000BASE_T_CONTROL_REGISTER`, `u32` |
| `CONTROL_1000BASE_T_ADVERTISE_HALF_DUPLEX` | 0x0100 | `CR_1000_MEGABITS_HALF_DUPLEX_CAPABILITY` |
| `CONTROL_1000BASE_T_ADVERTISE_FULL_DUPLEX` | 0x0200 | `CR_1000_MEGABITS_FULL_DUPLEX_CAPABILITY` |
| `STATUS_1000BASE_T_REGISTER` | 0x0a | |
| `STATUS_1000BASE_T_LINK_PARTNER_HALF_DUPLEX_CAPABLE` | 0x0400 | |
| `STATUS_1000BASE_T_LINK_PARTNER_FULL_DUPLEX_CAPABLE` | 0x0800 | |
| `EXTENDED_STATUS_REGISTER` (added) | 0x0f | |
| `EXTENDED_STATUS_1000BASE_T_HALF_DUPLEX` (added) | 0x1000 | |
| `EXTENDED_STATUS_1000BASE_T_FULL_DUPLEX` (added) | 0x2000 | |

Nine constants are added. OpenBSD's `sys/dev/mii/mii.h` holds each value, and NetBSD's and
FreeBSD's agree: `BMCR_PDOWN`, `BMCR_LOOP`, `BMSR_EXTSTAT`, `ANAR_T4`, `ANLPAR_FC`,
`ANLPAR_PAUSE_ASYM`, `MII_EXTSR`, `EXTSR_1000THDX` and `EXTSR_1000TFDX`. The decode needs the extended status
bits for call D, and loopback and power-down complete register 0.

The six advertisement bits come from `e1000e` and take names that follow the partner bits, which
sit at the same positions in register 5. `e1000e` keeps its two composites,
`NWAY_AR_SPEED_CAPABILITIES` and `CR_1000_MEGABITS_CAPABILITIES`, built from the shared bits.

Two spellings differ within the same register family: `ID` in `designware_ethernet` and
`IDENTIFIER_WORD` in `e1000e`. The 2026-11-03 ruling keeps `id` as a word, so the shared crate keeps `ID`.

Two spellings sit unevenly, and door G settles both:

- `100BASE_TWISTED_PAIR` spells out the TX of 100BASE-TX, beside `10BASE_T` and `1000BASE_T`,
  which keep the standard's letter. The recommendation is `100BASE_TX`, the standard's name as it
  stands, like the other two.
- `SPEED_1000` and `SPEED_100` carry no unit. The 2026-11-03 rule spells units out, so the
  recommendation adds `_MEGABITS_PER_SECOND`, as the table shows.

## Clause 45 registers and bits, through registers 13 and 14

IEEE 802.3 calls a clause 45 device an MDIO manageable device (MMD). OpenBSD's `mii.h` names
the access pair for every PHY, and NetBSD's agrees on the values. OpenBSD's igc names the same pair `IGC_MMDAC`
and `IGC_MMDAAD` in `igc_regs.h`, and the data function, device 7, 7.32 and its 2.5-gigabit bit in
`igc_defines.h`. OpenBSD's `rge` sets 5G and 10G bits at these positions in Realtek's PHY register
0xa5d4, a vendor register, so it does not settle the standard's. No BSD source this lane read names
7.33 or its bits. Those six values stay as the table gives them, unsettled until a reading of IEEE
802.3 clause 45 confirms them.

| shared name | value | OpenBSD |
|---|---|---|
| `MANAGEABLE_DEVICE_ACCESS_CONTROL_REGISTER` | clause 22 register 13 | `MII_MMDACR` |
| `MANAGEABLE_DEVICE_ACCESS_ADDRESS_DATA_REGISTER` | clause 22 register 14 | `MII_MMDAADR` |
| `MANAGEABLE_DEVICE_ACCESS_FUNCTION_ADDRESS` | 0x0000 | `MMDACR_FN_ADDRESS` |
| `MANAGEABLE_DEVICE_ACCESS_FUNCTION_DATA` | 0x4000, data with no post-increment | `MMDACR_FN_DATANPI`, igc's `IGC_MMDAC_FUNC_DATA` |
| `MANAGEABLE_DEVICE_ACCESS_DEVICE_ADDRESS_MASK` | 0x001f | `MMDACR_DADDRMASK` |
| `AUTONEGOTIATION_MANAGEABLE_DEVICE` | 7 | igc's `STANDARD_AN_REG_MASK` |
| `MULTIGBASE_T_AUTONEGOTIATION_CONTROL_1_REGISTER` | 7.32 | igc's `ANEG_MULTIGBT_AN_CTRL` |
| `MULTIGBASE_T_AUTONEGOTIATION_CONTROL_1_ADVERTISE_2_5GBASE_T` | 0x0080 | igc's `CR_2500T_FD_CAPS` |
| `MULTIGBASE_T_AUTONEGOTIATION_CONTROL_1_ADVERTISE_5GBASE_T` | 0x0100 | unsettled; rge's `RGE_ADV_5000TFDX` in register 0xa5d4 |
| `MULTIGBASE_T_AUTONEGOTIATION_CONTROL_1_ADVERTISE_10GBASE_T` | 0x1000 | unsettled; rge's `RGE_ADV_10000TFDX` in register 0xa5d4 |
| `MULTIGBASE_T_AUTONEGOTIATION_STATUS_1_REGISTER` | 7.33 | none; unsettled |
| `MULTIGBASE_T_AUTONEGOTIATION_STATUS_1_LINK_PARTNER_2_5GBASE_T_CAPABLE` | 0x0020 | none; unsettled |
| `MULTIGBASE_T_AUTONEGOTIATION_STATUS_1_LINK_PARTNER_5GBASE_T_CAPABLE` | 0x0040 | none; unsettled |
| `MULTIGBASE_T_AUTONEGOTIATION_STATUS_1_LINK_PARTNER_10GBASE_T_CAPABLE` | 0x0800 | none; unsettled |

OpenBSD's `igc_defines.h` calls 7.32 the MULTI GBT AN Control Register, and a register list in
Ansuel/aqr_prov_table_parser at bb481a007bee calls 7.33 MultiGBASE-T AN status 1. The shared names
take control 1 and status 1 from that pair. This lane did not read the standard itself, so the
register names stay provisional with door G. Every speed takes the standard's spelling,
`2_5GBASE_T`, `5GBASE_T` and `10GBASE_T`. A name whose value `mii.h` holds carries the `mii.h`
spelling as a doc alias. igc's and rge's driver names stay in this table and are not aliases.

## Count

Two crate names, three types, one trait with three items, seven functions and 55 constants: 41 of
clause 22 and 14 of clause 45, six of them unsettled. In `e1000e`, one new variant name, `Checked`.
