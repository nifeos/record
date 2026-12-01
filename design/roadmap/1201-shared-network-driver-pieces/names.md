# 1201: the public names the two crates would add

The appendix to [milestone 1201](../1201-shared-network-driver-pieces.md), for door G. Every name
here is provisional until the architect rules G. This lane read today's names on 2026-12-01 (UTC) at
partsfoundry/designware_ethernet@1495f95 and partsfoundry/e1000e@825c823. In both crates today the
register constants are `pub(crate)`, except `e1000e`'s control register, which is `pub`. In the
shared crate each becomes public, so each becomes a published name.

## Crates

| crate | holds | alternatives |
|---|---|---|
| `ethernet_physical_layer_device` | the registers, `ManagementDataIo`, the helpers and the decode | `media_independent_interface`, after the IEEE term for the clause 22 register set |
| `ethernet_link` | `Link`, `MegabitsPerSecond`, `Duplex` | `ethernet_link_state`; `network_link`, not tied to Ethernet |

`ethernet_link` can read as the link layer, the MAC's layer. It means the physical link's state.
All four crate names were free on crates.io on 2026-12-01.

## Types and functions

| name | crate | from |
|---|---|---|
| `Link`, with variants `Down` and `Up { speed, duplex }` | link | new; replaces `designware_ethernet`'s `Link` struct |
| `MegabitsPerSecond`, with `new` and `get` | link | new; replaces both `LinkSpeed` enums |
| `Duplex`, with variants `Half`, `Full` and `Unknown` | link | new; replaces both `full_duplex: bool` fields |
| `ManagementDataIo`, with `read`, `write` and the associated type `Error` | PHY | `designware_ethernet`, which has a concrete `Error` |
| `physical_layer_device_id`, `is_link_up`, `restart_autonegotiation` | PHY | `designware_ethernet` |
| `read_link`, which reads the registers and runs the decode | PHY | `designware_ethernet`'s Motorcomm module |
| `read_manageable_device_register`, `write_manageable_device_register` | PHY | new, the clause 45 reach through registers 13 and 14 |

## Clause 22 registers and bits

The shared crate takes `designware_ethernet`'s spellings, which already follow the ratified rules.
Each register is a `u8`, each bit a `u16`. Each carries `e1000e`'s documentation style, as ruled
under door B: a doc alias for the standard's name, doc aliases for the OpenBSD and FreeBSD names,
and a citation of its source file. The last column shows where `e1000e` spells the same
thing differently today.

| shared name | value | `e1000e` today |
|---|---|---|
| `BASIC_MODE_CONTROL_REGISTER` | 0x00 | `PHYSICAL_LAYER_DEVICE_CONTROL_REGISTER`, a `u32` with Intel's page encoding |
| `BASIC_MODE_CONTROL_SPEED_1000` | 0x0040 | |
| `BASIC_MODE_CONTROL_FULL_DUPLEX` | 0x0100 | |
| `BASIC_MODE_CONTROL_AUTONEGOTIATION_RESTART` | 0x0200 | `MII_CR_RESTART_AUTO_NEG` |
| `BASIC_MODE_CONTROL_ISOLATE` | 0x0400 | |
| `BASIC_MODE_CONTROL_AUTONEGOTIATION_ENABLE` | 0x1000 | `MII_CR_AUTO_NEG_EN` |
| `BASIC_MODE_CONTROL_SPEED_100` | 0x2000 | |
| `BASIC_MODE_CONTROL_RESET` | 0x8000 | |
| `BASIC_MODE_STATUS_REGISTER` | 0x01 | `PHYSICAL_LAYER_DEVICE_STATUS_REGISTER`, `u32` |
| `BASIC_MODE_STATUS_LINK_STATUS` | 0x0004 | `PHYSICAL_LAYER_DEVICE_STATUS_LINK` |
| `BASIC_MODE_STATUS_AUTONEGOTIATION_COMPLETE` | 0x0020 | |
| `PHYSICAL_LAYER_DEVICE_ID_1_REGISTER` | 0x02 | `PHYSICAL_LAYER_DEVICE_IDENTIFIER_WORD_1_REGISTER`, `u32` |
| `PHYSICAL_LAYER_DEVICE_ID_2_REGISTER` | 0x03 | `PHYSICAL_LAYER_DEVICE_IDENTIFIER_WORD_2_REGISTER`, `u32` |
| `AUTONEGOTIATION_ADVERTISEMENT_REGISTER` | 0x04 | `PHYSICAL_LAYER_DEVICE_AUTONEGOTIATION_ADVERTISEMENT_REGISTER`, `u32` |
| `AUTONEGOTIATION_ADVERTISEMENT_10BASE_T` | 0x0020 | `NWAY_AR_10_MEGABITS_HALF_DUPLEX_CAPABILITY` |
| `AUTONEGOTIATION_ADVERTISEMENT_10BASE_T_FULL_DUPLEX` | 0x0040 | `NWAY_AR_10_MEGABITS_FULL_DUPLEX_CAPABILITY` |
| `AUTONEGOTIATION_ADVERTISEMENT_100BASE_TWISTED_PAIR` | 0x0080 | `NWAY_AR_100_MEGABITS_HALF_DUPLEX_CAPABILITY` |
| `AUTONEGOTIATION_ADVERTISEMENT_100BASE_TWISTED_PAIR_FULL_DUPLEX` | 0x0100 | `NWAY_AR_100_MEGABITS_FULL_DUPLEX_CAPABILITY` |
| `AUTONEGOTIATION_ADVERTISEMENT_PAUSE` | 0x0400 | `NWAY_AR_PAUSE` |
| `AUTONEGOTIATION_ADVERTISEMENT_ASYMMETRIC_PAUSE` | 0x0800 | `NWAY_AR_ASYMMETRIC_PAUSE_DIRECTION` |
| `AUTONEGOTIATION_LINK_PARTNER_ABILITIES_REGISTER` | 0x05 | |
| `AUTONEGOTIATION_LINK_PARTNER_10BASE_T` | 0x0020 | |
| `AUTONEGOTIATION_LINK_PARTNER_10BASE_T_FULL_DUPLEX` | 0x0040 | |
| `AUTONEGOTIATION_LINK_PARTNER_100BASE_TWISTED_PAIR` | 0x0080 | |
| `AUTONEGOTIATION_LINK_PARTNER_100BASE_TWISTED_PAIR_FULL_DUPLEX` | 0x0100 | |
| `AUTONEGOTIATION_LINK_PARTNER_100BASE_T4` | 0x0200 | |
| `CONTROL_1000BASE_T_REGISTER` | 0x09 | `PHYSICAL_LAYER_DEVICE_1000BASE_T_CONTROL_REGISTER`, `u32` |
| `CONTROL_1000BASE_T_ADVERTISE_HALF_DUPLEX` | 0x0100 | `CR_1000_MEGABITS_HALF_DUPLEX_CAPABILITY` |
| `CONTROL_1000BASE_T_ADVERTISE_FULL_DUPLEX` | 0x0200 | `CR_1000_MEGABITS_FULL_DUPLEX_CAPABILITY` |
| `STATUS_1000BASE_T_REGISTER` | 0x0a | |
| `STATUS_1000BASE_T_LINK_PARTNER_HALF_DUPLEX_CAPABLE` | 0x0400 | |
| `STATUS_1000BASE_T_LINK_PARTNER_FULL_DUPLEX_CAPABLE` | 0x0800 | |

The six advertisement bits come from `e1000e` and take names that follow the partner bits, which
sit at the same positions in register 5. `e1000e` keeps its two composites,
`NWAY_AR_SPEED_CAPABILITIES` and `CR_1000_MEGABITS_CAPABILITIES`, built from the shared bits.

Two spellings differ within the same register family: `ID` in `designware_ethernet` and
`IDENTIFIER_WORD` in `e1000e`. The 2026-11-03 ruling keeps `id` as a word, so the shared crate keeps `ID`.

## Clause 45 registers and bits, through registers 13 and 14

The values are Linux's `include/uapi/linux/mdio.h` and `igc_regs.h`. The spellings follow the
clause 22 names above.

| shared name | value | Linux |
|---|---|---|
| `MANAGEABLE_DEVICE_ACCESS_CONTROL_REGISTER` | clause 22 register 13 | `IGC_MMDAC` |
| `MANAGEABLE_DEVICE_ACCESS_ADDRESS_DATA_REGISTER` | clause 22 register 14 | `IGC_MMDAAD` |
| `MANAGEABLE_DEVICE_ACCESS_FUNCTION_DATA` | 0x4000 | `IGC_MMDAC_FUNC_DATA` |
| `AUTONEGOTIATION_MANAGEABLE_DEVICE` | 7 | `MDIO_MMD_AN` |
| `CONTROL_10GBASE_T_REGISTER` | 7.32 | `MDIO_AN_10GBT_CTRL` |
| `CONTROL_10GBASE_T_ADVERTISE_2500BASE_T` | 0x0080 | `MDIO_AN_10GBT_CTRL_ADV2_5G` |
| `CONTROL_10GBASE_T_ADVERTISE_5GBASE_T` | 0x0100 | `MDIO_AN_10GBT_CTRL_ADV5G` |
| `CONTROL_10GBASE_T_ADVERTISE_10GBASE_T` | 0x1000 | `MDIO_AN_10GBT_CTRL_ADV10G` |
| `STATUS_10GBASE_T_REGISTER` | 7.33 | `MDIO_AN_10GBT_STAT` |
| `STATUS_10GBASE_T_LINK_PARTNER_2500BASE_T_CAPABLE` | 0x0020 | `MDIO_AN_10GBT_STAT_LP2_5G` |
| `STATUS_10GBASE_T_LINK_PARTNER_5GBASE_T_CAPABLE` | 0x0040 | `MDIO_AN_10GBT_STAT_LP5G` |
| `STATUS_10GBASE_T_LINK_PARTNER_10GBASE_T_CAPABLE` | 0x0800 | `MDIO_AN_10GBT_STAT_LP10G` |

IEEE 802.3 calls a clause 45 device an MDIO manageable device, Linux's `MMD`. The name spells out
"manageable device" and drops the bus prefix, as the clause 22 names drop `MII_`. Each name carries
its `mdio.h` spelling as a doc alias.

## Count

Two crate names, three types, one trait with three items, six functions and 44 constants: 32 of
clause 22 and 12 of clause 45.
