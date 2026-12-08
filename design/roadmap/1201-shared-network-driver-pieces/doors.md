# 1201: the doors for the architect

The appendix to [milestone 1201](../1201-shared-network-driver-pieces.md). Each door is one-way,
since a caller outside the repository acts on it once a release is out. Each option list puts its
recommendation first.

## Door R: two repositories, not one

Background. The link vocabulary (`Link`, a speed, a duplex) and the PHY pieces (registers,
`ManagementDataIo`, the decode) can ship as one crate or two. A crate is a repository, and a
nobody can take back a repository with a published name. The 2026-11-04 rule gives a crate its own
repository only if it is publishable on its merits or shared; both are both. The review clearance
of each crate is the go to create its repository, as for every crate so far.

Prior art. OpenBSD and FreeBSD keep the vocabulary in `sys/net/if_media.h`, apart from the PHY layer
in `sys/dev/mii`. virtio-net reports speed and duplex with no PHY at all. `ieee802_3_miim` keeps its
`LinkState` inside the PHY crate, because it has no other user.

Options.

- A (recommended). Two crates: the link crate, with no dependencies, and the PHY crate, which depends
  on it. virtio-net and every driver that reads speed from its MAC take only the link crate.
- B. One crate holding both. virtio-net would depend on clause 22 registers it never reads, and
  every PHY change would version the type every driver reports.
- C. No shared link crate: each driver reports its own type, as today. A stack that drives seven
  drivers matches seven types.

Example. A virtio-net driver's `Cargo.toml` names `ethernet_link_state` (door G's spelling) and
nothing else; its `link()` returns `ethernet_link_state::Link`, the same type `e1000e_ethernet`
returns.

## Door E: the link vocabulary

The [link appendix](link-vocabulary.md) holds the cases and the
mapping. Background: a driver reports whether the link is up and, when it knows, at what speed and
duplex. A stack needs only up or down; `ifconfig` and the driver's own MAC programming need the rest.

- E1, whether `Up` can grow. Without an attribute, a new field in `Up` breaks every caller.
  Prior art: OpenBSD's `ukphy_status` also reports flow control, master or slave, and loopback, as
  bits of one media word that grows by adding bits. `ieee802_3_miim`'s `LinkState` is a plain
  struct with public fields, so it cannot grow without a break.
  - A (recommended, the stricter). Mark `Up` `#[non_exhaustive]` and build it only through
    `Link::up(speed, duplex)`. Callers match `Up { speed, duplex, .. }`, and a field can join later
    without a break. Dropping the attribute later is compatible; adding it after release is not.
  - B. Leave `Up` open, and record that flow control, master or slave, and loopback stay out of
    `Link` for good. A driver reports them through its own interface.

  Example. Under A, a caller writes `Link::Up { speed, duplex, .. } => show(speed, duplex)`, and a
  later `flow_control` field leaves that line compiling. Under B the same caller writes
  `Link::Up { speed, duplex }`, and the field would break it.
- E2, the speed's representation.
  - A (recommended). A number, `Option<MegabitsPerSecond>` over a `u32`, as OpenBSD's `ifi_baudrate`
    and virtio-net's 32-bit `speed` hold the rate. A `u32` of megabits holds 4.29 petabits per
    second, past any Ethernet rate in view. No new rate is ever a breaking change or a naming
    question. The cost: a driver converts its closed speed to the number to report, and the decode's
    number back to its closed speed to program the MAC, with an arm for rates its MAC lacks. The
    decode's Kani proof changes to check the number.
  - B. An enum of named rates, as the BSDs' media words are, plus an `Other(u32)` for virtio. It
    needs a name for each rate and gives 2500 two spellings. Being `#[non_exhaustive]`, it still
    needs the same fallback arm in every driver, so it saves none of A's cost. `ieee802_3_miim`'s
    three-variant `LinkSpeed` is this shape without the escape, and cannot describe 2.5 gigabits.

  Example. A virtio-net device that reports speed 2500 gives
  `Link::up(Some(MegabitsPerSecond::new(2500)), Duplex::Full)` under A. Under B the same link is
  either `Speed::Megabits2500` or `Speed::Other(2500)`, and two drivers may pick differently.

## Door H: typed bus addresses and registers

Background. Every MDIO call names a PHY by its bus address (0 to 31) and a register (0 to 31).
`ManagementDataIo` takes both as `u8` today, and `designware_ethernet_quality_of_service` masks each
to five bits when it builds the command word, so a caller who passes address 33 silently reads the
PHY at address 1.

Prior art. OpenBSD and FreeBSD pass both as `int` with no check. `ieee802_3_miim`, the closest crate
in Rust, checks both: `PhyAddress::new(u8) -> Option<PhyAddress>` and
`RegisterAddress::new(u8) -> Option<RegisterAddress>`, each refusing a value over 31, each with
`get`. The 2026-12-07 rulings for `pci_configuration_space` took the same direction there, with a
checked constructor for `BusDeviceFunction` and typed register offsets.

Options.

- A (recommended, the stricter). Two newtypes with a checked `const fn new(u8) -> Option<Self>` and
  `get`, and every register constant typed as the register newtype. A bad address cannot reach the
  wire, and the trait states the range.
- B. Plain `u8`, as built, with the range in documentation and the mask in each bus. Each of the five
  new drivers repeats the mask.

Example. Under A, `PhysicalLayerDeviceBusAddress::new(33)` is `None` and the caller handles it at
the point it reads the address from a device tree. Under B, `bus.read(33, BASIC_MODE_STATUS_REGISTER)`
compiles and reads PHY 1. Going from A to B later breaks callers, and so does going from B to A,
so the ruling holds for good.

## Door G: every new public name

The [names appendix](names.md) lists them, the ratified names they
change, and the spellings that sit unevenly today. G includes door H's two type names if H goes
to A; the provisional names are `PhysicalLayerDeviceBusAddress` and `ClauseTwentyTwoRegister`.

- A (recommended). The crate names `ethernet_physical_layer_device` and `ethernet_link_state`,
  and `designware_ethernet_quality_of_service`'s ratified spellings for every register, with the
  additions and the two respellings the appendix gives. `ethernet_link_state` says what the crate
  holds; `ethernet_link` can read as the link layer, the MAC's.
- B. `ethernet_link` for the link crate, shorter but open to that misreading.
- C. `network_link`, not tied to Ethernet. Whole megabits cannot hold Wi-Fi's fractional rates,
  so the crate is an Ethernet crate in fact.

G does not wait on §333. §333 (how the Ethernet driver crates are named) names driver crates by the owner's identifier plus a kind word, and
neither shared crate drives a chip, so §333 leaves both alone. All four crate names, and
`media_independent_interface`, were free on crates.io on 2026-12-08.
