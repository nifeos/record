# 1201: the doors, as ruled

The appendix to [milestone 1201](../1201-shared-network-driver-pieces.md). Each door is one-way,
since a caller outside the repository acts on it once a release is out. Each section states the
rule in force, the date of its ruling (UTC), and the prior art it rests on. The
[names appendix](names.md) lists every public name the rulings give; the names its group 4 tables
carry are the maintainer's provisional names, and the architect ruled every other
name there.

## Door B: partsfoundry writes its own PHY crate

Ruled A, 2026-12-01. partsfoundry writes its own PHY crate rather than take `ieee802_3_miim`, whose
MDIO read cannot fail or time out. The crate takes from each existing driver:

- From `designware_ethernet_quality_of_service`: the register set, the decode from both ends'
  advertisements, and the Kani proof.
- From `e1000e_ethernet`: the naming and documentation style. Each register and field has a
  spelled-out name, a doc alias for the standard's name, doc aliases for the OpenBSD and FreeBSD
  names, and a citation of its source file.

## Door R: two crates

Ruled A, 2026-12-08. The link vocabulary and the PHY pieces ship as two crates, each in its own
repository. The link crate has no dependencies. The PHY crate depends on it. virtio-net and every
other driver that reads speed from its MAC take only the link crate.

Amendment A, 2026-12-23 (provisional): `e1000e_ethernet` takes the PHY crate,
`ethernet_physical_layer_device`, in addition to the link crate, and moves its clause 22 register
and bit constants onto it
([the owner's ruling on nifeos/record#726](https://github.com/nifeos/record/issues/726#issuecomment-7974594042)).

Prior art. OpenBSD and FreeBSD keep the vocabulary in `sys/net/if_media.h`, apart from the PHY layer
in `sys/dev/mii`. virtio-net reports speed and duplex with no PHY at all. `ieee802_3_miim` keeps its
`LinkState` inside the PHY crate, because it has no other user. Declined: one crate holding both,
which would make virtio-net depend on registers it never reads; and no shared link crate, which
would leave a stack matching seven report types.

## Door E: the link vocabulary

The [link appendix](link-vocabulary.md) holds the cases and the mapping.

- E1, the shape of `Up`. The decoded-struct rulings of 2026-12-07 (1211 D5 and 1210 D3: private
  fields and accessors) settle it, because the decode builds `Up` from register words.
  `Link::Up(Up)` carries a struct with private fields, a constructor `Up::new(speed, duplex)`, and
  the accessors `speed()` and `duplex()`. A field such as flow control joins later as one more
  accessor, with no break. `Link` itself is `#[non_exhaustive]`, the maintainer's provisional call
  (2026-12-08), so that a later interface state such as testing or dormant (RFC 2863) can join it.
- E2, the speed. Ruled A, 2026-12-08. `Up` holds speed as `Option<MegabitsPerSecond>` over a
  `u32`. `MegabitsPerSecond::new(u32)` checks nothing, since every `u32` is a rate. `None` is an
  unknown speed. A virtio driver maps the device's 0 to `Some(MegabitsPerSecond::new(0))`, because
  the specification lists 0 as a speed, and maps every value from 0x80000000 to 0xffffffff to
  `None`. The specification makes the driver treat any value above 0x7fffffff as unknown.
  A new rate is never a breaking change. Declined: a `u64` of bits per second, the BSDs' `ifi_baudrate`, which holds Wi-Fi's
  fractional rates that an Ethernet crate never sees. Also declined: an enum of named rates plus
  `Other(u32)`, which gives 2500 two spellings and still needs a fallback arm in every driver.

## Door H: typed bus addresses and registers

Ruled A, 2026-12-08. The PHY's bus address and the clause 22 register number are two checked
newtypes, `PhysicalLayerDeviceBusAddress` and `ClauseTwentyTwoRegister`, each with
`const fn new(u8) -> Option<Self>`, which refuses a value over 31, and `get`. Every clause 22
register constant has the register type. A bad address cannot reach the wire, where a plain `u8`
masked to five bits would read the PHY at address 1 for address 33. Clause 45 has its own types,
under G5b group 2.

Prior art. OpenBSD and FreeBSD pass both as `int` with no check. `ieee802_3_miim` checks both, with
`PhyAddress::new(u8) -> Option<PhyAddress>` and `RegisterAddress::new(u8) -> Option<RegisterAddress>`.
The 2026-12-07 rulings for `pci_configuration_space` took the same direction, with a checked
`BusDeviceFunction` constructor and typed register offsets.

## Door G: the names, in parts

Door G splits into the parts below. The two uneven spellings it first raised, `100BASE_TWISTED_PAIR`
and the speed bits with no unit, and the unconfirmed clause 45 values it held, find their answers inside G5b: groups 3a and 4 give the spellings, and group 5 the holds.

### G1: the crate names

Ruled A, 2026-12-08. The link crate is `ethernet_link_state` and the PHY crate is
`ethernet_physical_layer_device`. `ethernet_link_state` says what the crate holds, where
`ethernet_link` can read as the link layer, the MAC's. Whole megabits cannot hold Wi-Fi's
fractional rates, so the link crate is an Ethernet crate and says so. §333 (how the Ethernet driver
crates are named) names driver crates, and neither shared crate drives a chip.

### G2: the link crate's names

Ruled A, 2026-12-08. The link crate holds:

```rust
#[non_exhaustive]
pub enum Link {
    Down,
    Up(Up),
}

pub struct Up { /* private: speed, duplex */ }

impl Up {
    pub const fn new(speed: Option<MegabitsPerSecond>, duplex: Option<Duplex>) -> Up;
    pub const fn speed(self) -> Option<MegabitsPerSecond>;
    pub const fn duplex(self) -> Option<Duplex>;
}

pub struct MegabitsPerSecond(u32); // private field; const fn new(u32) and const fn get(self)

#[non_exhaustive]
pub enum Duplex {
    Half,
    Full,
}
```

An unknown duplex is `None`, as an unknown speed is. IEEE 802.3 defines only half and full duplex,
so `Duplex` holds those two. The ruling leaves `Duplex`'s attribute open; it stays
`#[non_exhaustive]` as the maintainer's provisional call F, since dropping the attribute later
breaks no caller and adding it would.

### G4: what the two drivers report and take

Ruled A, 2026-12-08.

- G4a. `e1000e_ethernet`'s `LinkReport { NotChecked, Down, Up { speed, full_duplex } }` becomes
  `LinkReport { NotChecked, Checked(Link) }`. Its public `LinkSpeed` and `megabits_per_second`
  leave its interface, and a private enum keeps the three rates for its MAC.
- G4b. `designware_ethernet_quality_of_service`'s `mac_configuration` and `start` take the shared
  `Up`. Each refuses a speed other than 10, 100 or 1000 Mbit/s, or an unknown duplex, with
  `UnsupportedLink`. The crate's own `Link` and `LinkSpeed` leave its interface.

Both drivers then follow `ethernet_link_state`'s version, the coupling door R's shared vocabulary
brings. `ethernet_link_state` goes to 1.0 soon after it runs on silicon, which ends that churn.

### G5a: one typed value per register

Ruled B, 2026-12-08. Each register the PHY crate covers is one hand-written type, in the style of
`ieee802_3_miim` 0.10 without its `bitbybit` dependency. Each type has `from_bits` and `to_bits`
and a const accessor per field, and its register number travels with it, so a typed read returns only
that register's type. The crate covers each register it covers whole: every field it defines has an accessor.
The flat bit constants are not published. Coverage (G5c) is then moot.

### G5b group 1: the interface shape

Ruled A, 2026-12-08. Amendment A, 2026-12-09: clause 45 reaches a register through the access window
only, and `Error` carries a `Debug` bound.

```rust
mod sealed { pub trait Sealed {} }

pub trait RegisterValue: Copy + sealed::Sealed {
    const LOCATION: RegisterLocation;
    fn from_bits(bits: u16) -> Self; // keeps every bit, reserved and vendor bits included
    fn to_bits(self) -> u16;
}

pub trait WritableRegisterValue: RegisterValue {}

#[non_exhaustive]
pub enum RegisterLocation {
    ClauseTwentyTwo(ClauseTwentyTwoRegister),
    ManageableDevice(ManageableDeviceAddress, ClauseFortyFiveRegister),
}

pub trait ManagementDataIo {
    type Error: core::fmt::Debug;
    fn read(&mut self, address: PhysicalLayerDeviceBusAddress, register: ClauseTwentyTwoRegister)
        -> Result<u16, Self::Error>;
    fn write(&mut self, address: PhysicalLayerDeviceBusAddress, register: ClauseTwentyTwoRegister,
        value: u16) -> Result<(), Self::Error>;
    // Provided: each runs the access window through registers 13 and 14.
    fn read_manageable_device_register(&mut self, address: PhysicalLayerDeviceBusAddress,
        device: ManageableDeviceAddress, register: ClauseFortyFiveRegister)
        -> Result<u16, Self::Error>;
    fn write_manageable_device_register(&mut self, address: PhysicalLayerDeviceBusAddress,
        device: ManageableDeviceAddress, register: ClauseFortyFiveRegister, value: u16)
        -> Result<(), Self::Error>;
}

pub fn read_register<T: RegisterValue, B: ManagementDataIo + ?Sized>(bus: &mut B,
    address: PhysicalLayerDeviceBusAddress) -> Result<T, B::Error>;
pub fn write_register<T: WritableRegisterValue, B: ManagementDataIo + ?Sized>(bus: &mut B,
    address: PhysicalLayerDeviceBusAddress, value: T) -> Result<(), B::Error>;
pub fn modify_register<T: WritableRegisterValue, B: ManagementDataIo + ?Sized>(bus: &mut B,
    address: PhysicalLayerDeviceBusAddress, change: impl FnOnce(T) -> T) -> Result<T, B::Error>;
pub fn read_through_access_window<B: ManagementDataIo + ?Sized>(/* bus, address, device,
    register */) -> Result<u16, B::Error>;
pub fn write_through_access_window<B: ManagementDataIo + ?Sized>(/* bus, address, device,
    register, value */) -> Result<(), B::Error>;
```

- `RegisterValue` stays sealed in 0.1. Opening a sealed trait later is compatible; sealing an open one
  is not. Until it opens, a driver cannot type its own vendor registers.
- `WritableRegisterValue` keeps writes off the read-only registers, where `ieee802_3_miim` lets
  them compile.
- `RegisterLocation` is `#[non_exhaustive]`, so a third kind of place, such as a vendor page
  selected through register 31, joins it without a break.
- `modify_register` returns the value it wrote.
- Each register type also has inherent `const fn from_bits` and `const fn to_bits`, since a trait
  method cannot be const on stable Rust. `to_bits` follows std's `Ipv4Addr` and `f32` pairs.
- Clause 45 goes through the two provided methods, and they always reach the register through the
  access window of registers 13 and 14. A bus overrides them only to hold its lock across the
  sequence, as a bus that shares the MDIO lines with firmware behind a semaphore does.
- Native clause 45 frames are not in 0.1. They come later as a separate trait, provisionally
  `ClauseFortyFiveFrames`, so a driver chooses per PHY. Whether a PHY answers clause 45 frames is a
  property of the PHY and not of the bus: window-only gigabit PHYs (RTL8211F, YT8531, KSZ9031) and
  frame-only 10G PHYs can share one bus. OpenBSD's igc `__igc_access_xmdio_reg` uses the window,
  and the mii(4) layers of OpenBSD, FreeBSD and NetBSD have no generic frame path. As a
  cross-check, Linux's `__phy_read_mmd` picks per PHY by `is_c45`, and the `mdio` crate keeps frames
  apart.
- `type Error` carries `core::fmt::Debug`, since adding a bound after release breaks implementors.
- The public helpers `read_through_access_window` and `write_through_access_window` issue plain
  `read` and `write` on the bus they receive, as OpenBSD's `__igc_access_xmdio_reg` does. They
  write register 13 with the device, register 14 with the register number, register 13 with the
  data function, the data on register 14, then 0 back to register 13. Their documentation, and the two
  methods', carry the lock re-entry warning. A bus whose own `read` and `write` take the semaphore,
  as OpenBSD's igc does in each register access, deadlocks on a non-reentrant lock if its override
  takes the semaphore and then passes itself to a helper. Such an override passes the helper an
  inner bus that does not lock, or writes the five calls itself. A direct call to a helper bypasses
  any override, so drivers call the trait methods.
- `modify_register` on a clause 45 register is two sequences, a read and then a write, and a bus
  holds its lock for each, not across both. Version 0.1 offers no atomic clause 45 modify; a
  provided `modify_manageable_device_register` can join later with no break.

### G5b group 2: the address types

Ruled B, 2026-12-08, with its two open names ruled A the same day.

| type | holds | constructor |
|---|---|---|
| `ManageableDeviceAddress` | a `u8`, 0 to 31 | `const fn new(u8) -> Option<Self>`, `get` |
| `ClauseFortyFiveRegister` | a `u16`, the whole range | `const fn new(u16) -> Self`, `get` |

- Every register number is a free `*_REGISTER` constant at the crate root, in the form
  `pci_configuration_space` uses (`pub const VENDOR_ID_REGISTER: Register<u32>`), typed
  `ClauseTwentyTwoRegister` or `ClauseFortyFiveRegister`. Consistency across the partsfoundry crates
  wins over an associated constant on each type. Each type builds its `LOCATION` from the same
  constant.
- `ManagementDataIo::read` and `write` take door H's `(PhysicalLayerDeviceBusAddress,
  ClauseTwentyTwoRegister)`.
- Device 7 is `pub const AUTONEGOTIATION_MANAGEABLE_DEVICE: ManageableDeviceAddress`, with the doc
  alias `MDIO_MMD_AN` from NetBSD's `sys/dev/mii/mdio.h`.
- Register 5's constant is `AUTONEGOTIATION_LINK_PARTNER_ABILITY_REGISTER`, singular, matching its
  type and the standard's register name.

### G5b group 3a: accessors and spellings

Ruled A, 2026-12-08.

1. A setter is `const fn with_<feature>(self, value) -> Self`. It builds a new value, which fits
   `modify_register`'s `FnOnce(T) -> T` and lets a `const` hold a whole register.
2. A getter asks the yes-or-no question about the same feature: `is_` or `advertises_`. A
   multi-bit field has a noun getter that returns an enum, or `Option` of an enum where the
   standard reserves some values.
3. A read-only bit has a getter only: `supports_` for an ability, `is_` for a state, `has_` for a
   detected condition.
4. The link partner always reads `link_partner_supports_<feature>`, on every register that reports
   the partner. The two partner bits that are not abilities read `link_partner_reports_remote_fault`
   and `link_partner_acknowledges_page`.
5. A medium is the standard's name in snake case, with the hyphen and the decimal point each an
   underscore: `10base_t`, `100base_tx`, `2_5gbase_t`. A medium never begins a name. In camel case
   the media read `1000BaseT` and `MultiGBaseT`.
6. Every medium spells out both duplex halves, `10base_t_half_duplex` beside
   `10base_t_full_duplex`.

### G5b group 3b: leader and follower

Ruled B, 2026-12-08. The interface names the 1000BASE-T and MultiGBASE-T roles leader and follower
(`Role::Leader`, `Role::Follower`), with the doc aliases `master` and `slave`, and the standard's
`MASTER-SLAVE` field name as a doc alias where a field carries it. A deliberate rename by the
standard's owner overrides the rule that takes hardware names from the BSDs.

The edition it rests on, checked 2026-12-08 against the working group's public files, since IEEE
Xplore refused automated reads:

- IEEE Std 802.3-2022, Annex K (informative), defines leader as the alternative for master and
  follower for slave, compound terms included, for implementations that use other terms. IEEE
  802.3dc, the revision that produced 802.3-2022, added it in answer to comment 164 on its draft
  2.0, citing the IEEE SA Standards Board resolution of 2020-12-03 (the comment report:
  <https://www.ieee802.org/3/dc/comments/P8023_D2p0_comments_final_by_cls.pdf>).
- The normative text of clauses 22, 40 and 45 keeps MASTER-SLAVE. The same response adds a note
  pointing to Annex K at the places it lists, among them 22.2.4, 40.1.3 and 45.2.7.10.
- New clauses in the P802.3dg and P802.3dm drafts use LEADER and FOLLOWER.
- The next revision of the standard is P802.3du, due at RevCom about October 2027
  (<https://www.ieee802.org/3/du/index.html>).

### G5b group 4: the names of each register

The maintainer's provisional names, 2026-12-08: the [names appendix](names.md#register-types-and-their-fields)
lists every type, accessor and enum. They follow the package that groups 1 to 3 ruled, with group
3's schemes applied. Registers 9 and 10 and bits 15 and 14 of 7.32 say leader and follower, with
doc aliases `master` and `slave` and the IEEE field name `MASTER-SLAVE`. Register 5's constant is
singular, per group 2. They are two-way until the release review.

### G5b group 5a: which clause 22 registers ship

Ruled B, 2026-12-08.

- Public in 0.1: registers 0, 1, 4, 5, 6, 9, 10 and 15, and `PhysicalLayerDeviceId` over registers 2
  and 3. Register 6 ships with its names.
- Register 13 is crate-private. The provided clause 45 methods and the window helpers write it;
  a public type would invite a write that redirects the window under another master.
- Registers 4 and 5 decode the twisted-pair base page of clause 28 only, and say so in their
  documentation. On a 1000BASE-X PHY the same bits mean other things; a pair of 1000BASE-X types at
  the same locations joins later with no break, chosen from register 15 as OpenBSD's
  `mii_phy_add_media` and `mii_phy_auto` choose.
- Registers 9 and 10 decode the 1000BASE-T layout only, not the 100BASE-T2 one, and say so.
- Registers 7 and 8 (next pages) and 11 and 12 (power sourcing equipment) are out, since neither
  driver uses them. Each joins later with no break.

### G5b group 5b: which clause 45 bits ship

Ruled B, 2026-12-08.

- 7.32, `AutonegotiationControl1MultiGBaseT`, ships with bits 7 (2.5GBASE-T), 8 (5GBASE-T) and 12
  (10GBASE-T).
- 7.33, `AutonegotiationStatus1MultiGBaseT`, waits whole, register constant included, until a
  reader checks its table in IEEE Std 802.3-2022. Its bits 4 to 0 rest on the working group's 2015 map
  alone.

The basis for 7.32's three bits:

- The register map that IEEE P802.3bq and P802.3bz adopted together for Table 45-207, in the
  resolution of 802.3bq comment 130 and 802.3bz comment 159 (zimmerman_3bq_03_0915,
  <https://www.ieee802.org/3/bq/public/sep15/zimmerman_3bq_03_0915.pdf>). It gives bit 12
  10GBASE-T ability, bit 8 5GBASE-T ability and bit 7 2.5GBASE-T ability, and bits 15 and 14 the
  MASTER-SLAVE manual configuration enable and value.
- The P802.3bz ballot comments (<https://www.ieee802.org/3/bz/comments/>), whose draft 2.0 report
  inserts rows 7.32.8 to 7.32.5 into Table 45-207 as that map places them, and the P802.3bq ones
  (<https://www.ieee802.org/3/bq/comments/>).
- As a cross-check of the values only, Linux's `include/uapi/linux/mdio.h`, whose
  `MDIO_AN_10GBT_CTRL_ADV2_5G`, `MDIO_AN_10GBT_CTRL_ADV5G` and `MDIO_AN_10GBT_CTRL_ADV10G` are
  0x0080, 0x0100 and 0x1000.
- OpenBSD's igc names bit 7 in 7.32 (`CR_2500T_FD_CAPS` in `igc_defines.h`), and its ixgbe names
  bit 12 (`IXGBE_MII_10GBASE_T_ADVERTISE` in `ixgbe_type.h`).

## Build requirements from the interface review

The maintainer's provisional rulings (2026-12-08 UTC), two-way until 0.1.0, after an independent
review of the interfaces above. The build meets each one.

1. A blanket `impl<T: ManagementDataIo + ?Sized> ManagementDataIo for &mut T` forwards all four
   methods, the two provided ones included, so that an override on `T` still runs through a
   borrowed bus.
2. `restart_autonegotiation` sets autonegotiation enable and restart and clears register 0 bits 11
   (power-down) and 10 (isolate) in the same write. OpenBSD's `mii_phy_auto` writes
   `BMCR_AUTOEN | BMCR_STARTNEG` as the whole value, which clears both.
3. When register 0 sets both speed bits, 6 and 13, which the standard reserves, the forced-mode
   decode returns `Up` with no speed, never 1000 Mbit/s.
4. `read_link` never reports a 1000BASE-X PHY as 10 Mbit/s. When register 15 reports 1000BASE-X
   ability only and register 1 reports no twisted-pair ability, it returns `Up` at 1000 Mbit/s with
   no duplex. Its documentation says that a MultiGBASE-T PHY's resolved speed comes from a register
   of the driver's own while 7.33 is held.
5. `PhysicalLayerDeviceId::organizationally_unique_id` returns the OUI in its published form, each
   byte bit-reversed as FreeBSD's and NetBSD's `mii_oui` do.
6. The latching getter of register 1 bit 2 is `has_link_stayed_up_since_last_read`; the free
   function that reads twice keeps `is_link_up`.
7. Group 4 takes these renames, which the [names appendix](names.md) carries. 7.32 becomes
   `AutonegotiationControl1MultiGBaseT`, with `AUTONEGOTIATION_CONTROL_1_MULTIGBASE_T_REGISTER`, and
   the held 7.33 takes the same order. Register 1 bits 12 and 11 follow the standard's "10 Mb/s", as
   bits 14 and 13 follow its 100BASE-X. Three getters become `has_jabber_detected`,
   `has_page_received` and `supports_extended_status`.
8. Every public type derives `Debug`, `Clone`, `Copy`, `PartialEq`, `Eq` and `Hash`, and
   `MegabitsPerSecond` also derives `PartialOrd` and `Ord`.
