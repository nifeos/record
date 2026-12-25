# 1201: the public names the two crates add

The appendix to [milestone 1201](../1201-shared-network-driver-pieces.md), for door G. The
[doors appendix](doors.md) holds each ruling and its date. Every name in the section on register
types and their fields, with `AUTONEGOTIATION_EXPANSION_REGISTER`, is the maintainer's provisional
name (2026-12-08 UTC), two-way until the release review. The architect ruled every other name here.
This lane read the existing drivers' names at partsfoundry/designware_ethernet_quality_of_service@1495f95 and
partsfoundry/e1000e_ethernet@825c823.

Each register, field and enum carries `e1000e_ethernet`'s documentation style, as door B rules: a
doc alias for the standard's name, doc aliases for the OpenBSD and FreeBSD names and a citation of its source
file. Where only NetBSD names a register or field, NetBSD's name is the alias. Driver names (igc's, ixgbe's, rge's) and Linux
names stay sources, not aliases.

## Crates

| crate | holds |
|---|---|
| `ethernet_link_state` | `Link`, `Up`, `MegabitsPerSecond`, `Duplex` |
| `ethernet_physical_layer_device` | the register types, `ManagementDataIo`, the address types, the typed functions and the decode |

## The link crate

| name | what |
|---|---|
| `Link`, with variants `Down` and `Up(Up)` | what every driver reports; `#[non_exhaustive]` |
| `Up`, with `new`, `speed` and `duplex` | a link that carries frames; private fields |
| `MegabitsPerSecond`, with `new` and `get` | a rate over a `u32` |
| `Duplex`, with variants `Half` and `Full` | an unknown duplex is `None`; `#[non_exhaustive]`, provisional call F |

## The PHY crate's interface

| name | what |
|---|---|
| `PhysicalLayerDeviceBusAddress`, with `new` and `get` | the PHY's address on the bus, 0 to 31 |
| `ClauseTwentyTwoRegister`, with `new` and `get` | a clause 22 register number, 0 to 31 |
| `ManageableDeviceAddress`, with `new` and `get` | a clause 45 device, 0 to 31 |
| `ClauseFortyFiveRegister`, with `new` and `get` | a clause 45 register number, any `u16` |
| `RegisterLocation`, with variants `ClauseTwentyTwo` and `ManageableDevice` | where a register lives; `#[non_exhaustive]` |
| `RegisterValue`, with `LOCATION`, `from_bits` and `to_bits` | a typed register value; sealed |
| `WritableRegisterValue` | the marker for a register a driver may write |
| `ManagementDataIo`, with `Error: core::fmt::Debug`, `read`, `write`, `read_manageable_device_register` and `write_manageable_device_register` | the bus |
| `read_register`, `write_register`, `modify_register` | typed access to any register |
| `read_through_access_window`, `write_through_access_window` | the clause 45 window through registers 13 and 14 |
| `ClauseFortyFiveFrames` | native clause 45 frames, a later trait; provisional (2026-12-09 UTC) |
| `physical_layer_device_id` | reads registers 2 and 3 into a `PhysicalLayerDeviceId` |
| `is_link_up` | reads register 1 twice and keeps the second read |
| `restart_autonegotiation` | one `modify_register` of register 0 that sets autonegotiation and its restart and clears isolate and power-down |
| `read_link` | reads registers 0, 1, 4, 5 and 15, and 9 and 10 when register 15 reports 1000BASE-T, and decodes a `Link` |

`physical_layer_device_id`, `is_link_up`, `restart_autonegotiation` and `read_link` come from
`designware_ethernet_quality_of_service`, the decode from its Motorcomm module.

## Register constants

Each is a free constant at the crate root, of the register type its column names.

| name | type | value | doc alias | in 0.1 |
|---|---|---|---|---|
| `BASIC_MODE_CONTROL_REGISTER` | `ClauseTwentyTwoRegister` | 0 | `MII_BMCR` | yes |
| `BASIC_MODE_STATUS_REGISTER` | `ClauseTwentyTwoRegister` | 1 | `MII_BMSR` | yes |
| `PHYSICAL_LAYER_DEVICE_ID_1_REGISTER` | `ClauseTwentyTwoRegister` | 2 | `MII_PHYIDR1` | yes |
| `PHYSICAL_LAYER_DEVICE_ID_2_REGISTER` | `ClauseTwentyTwoRegister` | 3 | `MII_PHYIDR2` | yes |
| `AUTONEGOTIATION_ADVERTISEMENT_REGISTER` | `ClauseTwentyTwoRegister` | 4 | `MII_ANAR` | yes |
| `AUTONEGOTIATION_LINK_PARTNER_ABILITY_REGISTER` | `ClauseTwentyTwoRegister` | 5 | `MII_ANLPAR` | yes |
| `AUTONEGOTIATION_EXPANSION_REGISTER` | `ClauseTwentyTwoRegister` | 6 | `MII_ANER` | yes |
| `CONTROL_1000BASE_T_REGISTER` | `ClauseTwentyTwoRegister` | 9 | `MII_100T2CR`, NetBSD's `MII_GTCR` | yes |
| `STATUS_1000BASE_T_REGISTER` | `ClauseTwentyTwoRegister` | 10 | `MII_100T2SR`, NetBSD's `MII_GTSR` | yes |
| `MANAGEABLE_DEVICE_ACCESS_CONTROL_REGISTER` | `ClauseTwentyTwoRegister` | 13 | `MII_MMDACR` | yes, for raw access; its type is crate-private |
| `MANAGEABLE_DEVICE_ACCESS_ADDRESS_DATA_REGISTER` | `ClauseTwentyTwoRegister` | 14 | `MII_MMDAADR` | yes, for raw access; no type |
| `EXTENDED_STATUS_REGISTER` | `ClauseTwentyTwoRegister` | 15 | `MII_EXTSR` | yes |
| `AUTONEGOTIATION_MANAGEABLE_DEVICE` | `ManageableDeviceAddress` | 7 | `MDIO_MMD_AN` | yes |
| `AUTONEGOTIATION_CONTROL_1_MULTIGBASE_T_REGISTER` | `ClauseFortyFiveRegister` | 32 | `MDIO_AN_10GTANCTRL` | yes |
| `AUTONEGOTIATION_STATUS_1_MULTIGBASE_T_REGISTER` | `ClauseFortyFiveRegister` | 33 | `MDIO_AN_10GTANSTAT` | held with 7.33 |

The `MDIO_` aliases are NetBSD's `sys/dev/mii/mdio.h`. The register 13 constants that select a
function and mask a device address leave the interface: the window helpers use crate-private
values, and `ManageableDeviceAddress::new` holds the range check.

## Register types and their fields

The maintainer's provisional names (2026-12-08 UTC). Each type's first doc aliases are the IEEE
register name and the BSD one. LL marks a bit that latches low, LH one that latches high, and RC one
that clears on read. `from_bits` and `to_bits` keep every bit, so a `modify_register` never clears a
bit its change does not name.

### Register 0: `BasicModeControl`, writable

Aliases `Control`, `MII_BMCR`.

| bits | getter | setter | BSD name |
|---|---|---|---|
| 15 | `is_reset_in_progress` | `with_reset` | `BMCR_RESET` |
| 14 | `is_loopback_enabled` | `with_loopback` | `BMCR_LOOP` |
| 13, 6 | `speed_selection`, an `Option<SpeedSelection>` | `with_speed_selection(SpeedSelection)` | `BMCR_SPEED0`, `BMCR_SPEED1` |
| 12 | `is_autonegotiation_enabled` | `with_autonegotiation` | `BMCR_AUTOEN` |
| 11 | `is_powered_down` | `with_power_down` | `BMCR_PDOWN` |
| 10 | `is_isolated` | `with_isolation` | `BMCR_ISO` |
| 9 | `is_autonegotiation_restart_in_progress` | `with_autonegotiation_restart` | `BMCR_STARTNEG` |
| 8 | `is_full_duplex` | `with_full_duplex` | `BMCR_FDX` |
| 7 | `is_collision_test_enabled` | `with_collision_test` | `BMCR_CTEST` |
| 5 | `is_unidirectional_enabled` | `with_unidirectional` | NetBSD's `BMCR_UNIDIR` |

`speed_selection` is `None` when both speed bits are set, which the standard reserves.

### Register 1: `BasicModeStatus`, read-only

Aliases `Status`, `MII_BMSR`.

| bit | getter | BSD name |
|---|---|---|
| 15 | `supports_100base_t4` | `BMSR_100T4` |
| 14 | `supports_100base_x_full_duplex` | `BMSR_100TXFDX` |
| 13 | `supports_100base_x_half_duplex` | `BMSR_100TXHDX` |
| 12 | `supports_10_megabits_per_second_full_duplex` | `BMSR_10TFDX` |
| 11 | `supports_10_megabits_per_second_half_duplex` | `BMSR_10THDX` |
| 10 | `supports_100base_t2_full_duplex` | `BMSR_100T2FDX` |
| 9 | `supports_100base_t2_half_duplex` | `BMSR_100T2HDX` |
| 8 | `supports_extended_status` | `BMSR_EXTSTAT` |
| 7 | `supports_unidirectional` | NetBSD's `BMSR_UNIDIR` |
| 6 | `supports_management_frame_preamble_suppression` | `BMSR_MFPS` |
| 5 | `is_autonegotiation_complete` | `BMSR_ACOMP` |
| 4 | `has_remote_fault` (LH) | `BMSR_RFAULT` |
| 3 | `supports_autonegotiation` | `BMSR_ANEG` |
| 2 | `has_link_stayed_up_since_last_read` (LL) | `BMSR_LINK` |
| 1 | `has_jabber_detected` (LH) | `BMSR_JABBER` |
| 0 | `supports_extended_capabilities` | `BMSR_EXTCAP` |

A typed read of register 1 is one read, and its latching getter says whether the link has stayed up
since the last read, hence its name. The free function `is_link_up` and `read_link` keep the double
read and answer whether the link is up now.

### Registers 2 and 3: `PhysicalLayerDeviceId`

One type over both reads, a `u32` with register 2 in the high half: `from_bits(u32)`, `to_bits`,
`organizationally_unique_id`, `model_number` and `revision_number`. `organizationally_unique_id`
returns the 22 bits the registers carry in the OUI's published form, each byte bit-reversed as
FreeBSD's and NetBSD's `mii_oui` do; OpenBSD's `MII_OUI` returns the raw order. The model is register 3 bits 9 to 4, and the revision its bits
3 to 0. Aliases
`MII_PHYIDR1`, `MII_PHYIDR2`, `MII_OUI`, `MII_MODEL`, `MII_REV`.

### Register 4: `AutonegotiationAdvertisement`, writable

Aliases `Auto-Negotiation advertisement`, `MII_ANAR`. The twisted-pair base page of clause 28 only.

| bits | getter | setter | BSD name |
|---|---|---|---|
| 15 | `advertises_next_page` | `with_next_page` | `ANAR_NP` |
| 13 | `advertises_remote_fault` | `with_remote_fault` | `ANAR_RF` |
| 12 | `advertises_extended_next_page` | `with_extended_next_page` | NetBSD's `ANAR_XNP` |
| 11 | `advertises_asymmetric_pause` | `with_asymmetric_pause` | `ANAR_PAUSE_ASYM` |
| 10 | `advertises_pause` | `with_pause` | `ANAR_FC` |
| 9 | `advertises_100base_t4` | `with_100base_t4` | `ANAR_T4` |
| 8 | `advertises_100base_tx_full_duplex` | `with_100base_tx_full_duplex` | `ANAR_TX_FD` |
| 7 | `advertises_100base_tx_half_duplex` | `with_100base_tx_half_duplex` | `ANAR_TX` |
| 6 | `advertises_10base_t_full_duplex` | `with_10base_t_full_duplex` | `ANAR_10_FD` |
| 5 | `advertises_10base_t_half_duplex` | `with_10base_t_half_duplex` | `ANAR_10` |
| 4 to 0 | `protocol_selector`, an `Option<ProtocolSelector>` | `with_protocol_selector(ProtocolSelector)` | `ANAR_CSMA` |

Pause stays two booleans: the BSDs' pause names label the pair by outcome, which misstates what bit
11 alone means.

### Register 5: `AutonegotiationLinkPartnerAbility`, read-only

Aliases `Auto-Negotiation link partner base page ability`, `MII_ANLPAR`. The twisted-pair page only.

| bits | getter | BSD name |
|---|---|---|
| 15 | `link_partner_supports_next_page` | `ANLPAR_NP` |
| 14 | `link_partner_acknowledges_page` | `ANLPAR_ACK` |
| 13 | `link_partner_reports_remote_fault` | `ANLPAR_RF` |
| 12 | `link_partner_supports_extended_next_page` | NetBSD's `ANLPAR_XNP` |
| 11 | `link_partner_supports_asymmetric_pause` | `ANLPAR_PAUSE_ASYM` |
| 10 | `link_partner_supports_pause` | `ANLPAR_FC` |
| 9 | `link_partner_supports_100base_t4` | `ANLPAR_T4` |
| 8 | `link_partner_supports_100base_tx_full_duplex` | `ANLPAR_TX_FD` |
| 7 | `link_partner_supports_100base_tx_half_duplex` | `ANLPAR_TX` |
| 6 | `link_partner_supports_10base_t_full_duplex` | `ANLPAR_10_FD` |
| 5 | `link_partner_supports_10base_t_half_duplex` | `ANLPAR_10` |
| 4 to 0 | `protocol_selector`, an `Option<ProtocolSelector>` | `ANLPAR_CSMA` |

### Register 6: `AutonegotiationExpansion`, read-only

Aliases `Auto-Negotiation expansion`, `MII_ANER`.

| bit | getter | BSD name |
|---|---|---|
| 6 | `supports_next_page_storage_location` | NetBSD's `ANER_RNPLA` |
| 5 | `is_received_next_page_in_register_8` | NetBSD's `ANER_RNPSL` |
| 4 | `has_parallel_detection_fault` (LH) | `ANER_MLF` |
| 3 | `link_partner_supports_next_page` | `ANER_LPNP` |
| 2 | `supports_next_page` | `ANER_NP` |
| 1 | `has_page_received` (LH) | `ANER_PAGE_RX` |
| 0 | `link_partner_supports_autonegotiation` | `ANER_LPAN` |

### Register 9: `Control1000BaseT`, writable

Aliases `MASTER-SLAVE control`, `MII_100T2CR`, NetBSD's `MII_GTCR`. The 1000BASE-T layout only;
the register's 100BASE-T2 layout has no type.

| bits | getter | setter | BSD name |
|---|---|---|---|
| 15 to 13 | `test_mode`, an `Option<TestMode>` | `with_test_mode(TestMode)` | `GTCR_TEST_MASK` |
| 12 | `is_manual_leader_follower_enabled` | `with_manual_leader_follower` | `GTCR_MAN_MS` |
| 11 | `manual_leader_follower_role`, a `Role` | `with_manual_leader_follower_role` | `GTCR_ADV_MS` |
| 10 | `port_type`, a `PortType` | `with_port_type` | `GTCR_PORT_TYPE` |
| 9 | `advertises_1000base_t_full_duplex` | `with_1000base_t_full_duplex` | `GTCR_ADV_1000TFDX` |
| 8 | `advertises_1000base_t_half_duplex` | `with_1000base_t_half_duplex` | `GTCR_ADV_1000THDX` |

Each leader-follower accessor carries the doc aliases `master`, `slave` and the standard's field
name, `MASTER-SLAVE Manual Config Enable` or `MASTER-SLAVE Config Value`.

### Register 10: `Status1000BaseT`, read-only

Aliases `MASTER-SLAVE status`, `MII_100T2SR`, NetBSD's `MII_GTSR`. The 1000BASE-T layout only.

| bits | getter | BSD name |
|---|---|---|
| 15 | `has_leader_follower_configuration_fault` (LH, RC) | `GTSR_MAN_MS_FLT` |
| 14 | `leader_follower_resolution`, a `Role` | `GTSR_MS_RES` |
| 13 | `is_local_receiver_ok` | `GTSR_LRS` |
| 12 | `is_remote_receiver_ok` | `GTSR_RRS` |
| 11 | `link_partner_supports_1000base_t_full_duplex` | `GTSR_LP_1000TFDX` |
| 10 | `link_partner_supports_1000base_t_half_duplex` | `GTSR_LP_1000THDX` |
| 7 to 0 | `idle_error_count`, a `u8` (RC) | `GTSR_IDLE_ERR` |

The two leader-follower getters carry the doc aliases `master`, `slave` and the standard's
`MASTER-SLAVE configuration fault` or `MASTER-SLAVE configuration resolution`.

### Register 13: `ManageableDeviceAccessControl`, crate-private

Aliases `MMD access control`, `MII_MMDACR`. Its accessors `access_function` and
`with_access_function` (bits 15 and 14, a `ManageableDeviceAccessFunction`), and `device_address`
and `with_device_address` (bits 4 to 0, a `ManageableDeviceAddress`), stay inside the crate in 0.1.

### Register 15: `ExtendedStatus`, read-only

Aliases `Extended status`, `MII_EXTSR`.

| bit | getter | BSD name |
|---|---|---|
| 15 | `supports_1000base_x_full_duplex` | `EXTSR_1000XFDX` |
| 14 | `supports_1000base_x_half_duplex` | `EXTSR_1000XHDX` |
| 13 | `supports_1000base_t_full_duplex` | `EXTSR_1000TFDX` |
| 12 | `supports_1000base_t_half_duplex` | `EXTSR_1000THDX` |

### Register 7.32: `AutonegotiationControl1MultiGBaseT`, writable

Aliases `MultiGBASE-T AN control 1`, `MDIO_AN_10GTANCTRL`. Location: device
`AUTONEGOTIATION_MANAGEABLE_DEVICE`, register `AUTONEGOTIATION_CONTROL_1_MULTIGBASE_T_REGISTER`.

| bit | getter | setter | source | in 0.1 |
|---|---|---|---|---|
| 15 | `is_manual_leader_follower_enabled` | `with_manual_leader_follower` | the 802.3bq and 802.3bz map | no |
| 14 | `manual_leader_follower_role`, a `Role` | `with_manual_leader_follower_role` | the same map | no |
| 12 | `advertises_10gbase_t` | `with_10gbase_t` | OpenBSD ixgbe's `IXGBE_MII_10GBASE_T_ADVERTISE` | yes |
| 8 | `advertises_5gbase_t` | `with_5gbase_t` | the 802.3bq and 802.3bz map | yes |
| 7 | `advertises_2_5gbase_t` | `with_2_5gbase_t` | OpenBSD igc's `CR_2500T_FD_CAPS` | yes |

7.32 is the one register version 0.1 covers in part: group 5b ships bits 7, 8 and 12. Bits 15 and
14 have their names, under the same leader-follower aliases as register 9, and join later with no
break. The register's other bits keep their values through `from_bits` and `to_bits`. The
[doors appendix](doors.md#g5b-group-5b-which-clause-45-bits-ship) gives the map's source.

### Register 7.33: `AutonegotiationStatus1MultiGBaseT`, held

Aliases `MultiGBASE-T AN status 1`, `MDIO_AN_10GTANSTAT`. Held whole with its register constant,
under group 5b. Its names wait: `link_partner_supports_2_5gbase_t` (0x0020),
`link_partner_supports_5gbase_t` (0x0040) and `link_partner_supports_10gbase_t` (0x0800).

### Enums

| enum | variants | used by | notes |
|---|---|---|---|
| `SpeedSelection` | `TenMegabitsPerSecond`, `HundredMegabitsPerSecond`, `ThousandMegabitsPerSecond` | register 0 | `const fn megabits_per_second(self) -> MegabitsPerSecond` |
| `ProtocolSelector` | `Ieee802_3` (1); `#[non_exhaustive]` | registers 4 and 5 | the one value a BSD names, `ANAR_CSMA` |
| `TestMode` | `Normal`, `TransmitWaveform`, `TransmitJitterAsLeader`, `TransmitJitterAsFollower`, `TransmitterDistortion` (0 to 4) | register 9 | NetBSD's `GTCR_TEST_*`; 5 to 7 are reserved, hence the `Option` |
| `Role` | `Leader` (1), `Follower` (0) | register 9 bit 11, register 10 bit 14, 7.32 bit 14 | aliases `master`, `slave`, `MASTER-SLAVE` |
| `PortType` | `SinglePort` (0), `Multiport` (1) | register 9 bit 10 | the standard's term |
| `ManageableDeviceAccessFunction` | `Address`, `DataNoPostIncrement`, `DataPostIncrementOnReadAndWrite`, `DataPostIncrementOnWriteOnly` (0 to 3) | register 13 | crate-private; OpenBSD's `MMDACR_FN_*` |

Group 3b rules `Role`'s name and variants; its aliases and uses are provisional with the
rest of this section.

### Where the sources disagree

- Register 1 bits 14 and 13: all three BSDs say 100TX, and the standard says 100BASE-X, which
  covers TX and FX. The names say `100base_x`, with the BSD names as aliases. Registers 4 and 5 bits
  8 and 7 are 100BASE-TX in every source.
- Register 4 bit 14: all three BSDs define `ANAR_ACK`, and the standard reserves the bit in
  register 4, since the arbitration process sets it. Register 4 has no accessor there; register 5
  has `link_partner_acknowledges_page`.
- Register 10 bit 9: OpenBSD and FreeBSD define `GTSR_LP_ASM_DIR`, and NetBSD and the standard treat
  it as reserved. No accessor.
- Register 9 bit 10: the standard's port type means a single-port or multiport device. The BSDs'
  comment says DCE or DTE, and `ieee802_3_miim` names it `port_type_preference`, a looser reading. The names follow the
  standard.

## Ratified names this changes

[Door G4](doors.md#g4-what-the-two-drivers-report-and-take) gives what each driver reports and
takes. The names it changes:

- In `e1000e_ethernet`: the new variant `LinkReport::Checked`, which replaces `Down` and `Up`;
  `LinkSpeed` and `megabits_per_second` leave the interface.
- In `designware_ethernet_quality_of_service`: the new refusal `link::UnsupportedLinkError`, whose
  `into_inner` method returns the refused link; a variant named `UnsupportedLink` keeps its name;
  `Link` and `LinkSpeed` leave the interface.
- Every clause 22 register and bit constant in both drivers leaves with the move. The PHY crate
  publishes no bit constants.

## Count

Two crate names. In the link crate, four types. In the PHY crate in 0.1: four address types,
`RegisterLocation`, two traits, `ManagementDataIo`, nine functions, 14 register constants,
`PhysicalLayerDeviceId` with three accessors, nine register types with 106 field accessors (76
getters and 30 setters), and five public enums. Held: 7.33's type, three getters and its constant;
7.32 bits 15 and 14, two getters and two setters. In the drivers, two new names, `Checked` and
`link::UnsupportedLinkError`, with the method `into_inner`.
