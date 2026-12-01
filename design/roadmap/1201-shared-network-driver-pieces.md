---
status: NOT-STARTED
raised: 2026-12-01
milestone_dependencies: none
decision_dependencies: 329
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1201. The shared network-driver pieces

*(The number, title and slug are provisional. The branch that wrote this block is
`milestone/1201-shared-network-driver-pieces`.)*

What drives it: the architect ruled on 2026-12-01 (UTC) that the pieces network drivers share get
settled before five new driver crates exist. Those five are virtio-net, RTL8111, RTL8125, I210 and
I225/I226, milestones 1196 to 1200 (record PR #197). What it saves: a sixth and seventh copy of the
clause 22 registers, of `LinkSpeed` and of the link decode. Two partsfoundry drivers carry those
copies today, and each new driver would add another.

Reuse: the clause 22 constants, `ManagementDataIo`, the link decode and its Kani proof in
`designware_ethernet`, which move rather than get rewritten. Considered and weighed below:
`embassy-net-driver`, its successor `xarxa-driver`, smoltcp's `phy::Device`, `ieee802_3_miim` and
`mdio`. The [prior-art appendix](1201-shared-network-driver-pieces/prior-art.md) records what this
lane read at source, at which commit.

## Goal

Two new partsfoundry crates hold what every Ethernet driver needs and no chip owns. One holds the
clause 22 registers of a physical layer device and the decode of speed and duplex. The other holds
the link vocabulary. `designware_ethernet` and `e1000e` move onto both, each followed by a nife pin
bump. The five new drivers then start from the shared crates.

## The four pieces

### Piece 1: The interface a network stack drives

Today nife's `components/src/nic_device.rs` (147 lines) wraps each transport into smoltcp's
`phy::Device` by hand. An enum `NicTransport` holds a virtio, an `e1000e` or a `designware_ethernet`
transport, and every method matches over it. It reports no link state.

The two drivers already share one inherent shape on their `DataPlane`:
`receive(&mut self, out: &mut [u8]) -> Option<usize>`,
`transmit(&mut self, frame: &[u8]) -> Result<(), TransmitError>` and `can_transmit(&mut self)`.
Redox's `NetworkAdapter` has the same copy-in, copy-out shape, with `read_packet` and
`mac_address`. Each crate reads its MAC address apart from the data plane, from different registers.

The brief asked this block to weigh `embassy-net-driver` behind a feature. The premise did not hold
when checked at source:

- `embassy-net-driver` 0.2.0 dates from 2023-10-18 and has had no release since. Embassy removed the
  crate from its main branch on 2026-08-28 (embassy-rs/embassy@daac2c6ab5, "net: port to new
  xarxa").
- On that branch, `embassy-net` now drives `xarxa-driver` (0BSD) and pins it by git revision. Its
  changelog says each driver must now implement `xarxa-driver` instead.
- `xarxa-driver` 0.1.0 shipped on 2026-09-03. Its trait changed again on 2026-11-23, unreleased
  (`PacketBuf` became `DriverBuf`). crates.io lists no crate that depends on it, because `embassy-net`
  takes it from git.
- `xarxa-driver` hands the driver buffers it owns through a raw `free` function pointer. That is a
  different ownership model from a data plane that copies into a caller's slice.

Released `embassy-net` 0.9.1 still drives `embassy-net-driver`, and the demand is real. The
recommendation below still keeps both out of version 0.1, because one trait is frozen and the other
still moves. A feature added later is additive; one removed after release breaks its users.

### Piece 2: The physical layer device's clause 22 registers and the link decode

Copies in the tree today:

| | `designware_ethernet` | `e1000e` |
|---|---|---|
| clause 22 registers | 8: control, status, both identifier words, advertisement, partner abilities, 1000BASE-T control and status | 6: the same less partner abilities and 1000BASE-T status |
| clause 22 bits | 18 | 11, plus 2 composites |
| registers in both | 6 | 6 |
| bits in both | 5: autonegotiation enable and restart, link status, 1000BASE-T full and half duplex advertisement | 5 |
| link decode | `link_from_registers`, after OpenBSD's `ukphy_status`, with a Kani harness | none; speed comes from the MAC's `STATUS` register |

`designware_ethernet` already reads and proves the decode
(`a_link_is_decoded_only_from_what_the_registers_say` in `src/proofs.rs`). The shared crate takes it
as built. `e1000e` gains the named registers and bits it lacks, and keeps its paged Intel registers
and its MDIC access.

Clause 45 stays out. None of the five new drivers needs it to learn speed. I225/I226 report speed,
2.5 Gbit/s included, in the MAC's `STATUS` register, as `e1000e` does (Linux `igc_mac.c`). RTL8125's
internal PHY reports it in a vendor clause 22 register, `RTL_PHYSR` at 0x1a. Linux reads only the
partner's 2.5G ability through a vendor register set (`rtl822x_read_status`), and that read stays
in the RTL8125 crate. Clause 45 access can come later as an added module.

Register names follow the ratified rules: spelled out, with the `mii.h` spelling as a doc alias,
and OpenBSD's `mii.h` cited first. `designware_ethernet`'s names already follow them, so the move
keeps them.

### Piece 3: The link vocabulary

`LinkSpeed` exists twice with the same three variants: `TenMegabitsPerSecond`,
`HundredMegabitsPerSecond` and `OneGigabitPerSecond`, ratified 2026-12-01 (UTC). Both carry
`megabits_per_second`. `designware_ethernet` adds `Link { speed, full_duplex }`; `e1000e` adds
`LinkReport { NotChecked, Down, Up { speed, full_duplex } }`. Both mark their types
`#[non_exhaustive]`.

Three of the five new drivers run at 2.5 Gbit/s, so the enum needs a fourth variant. Its name stays
provisional: `TwoAndAHalfGigabitsPerSecond`.

All three systems read keep this vocabulary apart from their PHY layer. OpenBSD and FreeBSD hold it
in `net/if_media.h` (`IFM_1000_T`, `IFM_2500_T`, `IFM_FDX`), apart from `dev/mii`. Linux holds it in
`uapi/linux/ethtool.h` (`SPEED_2500`, `DUPLEX_FULL`), apart from phylib. virtio-net has no PHY at all
and still reports speed and duplex (`VIRTIO_NET_F_SPEED_DUPLEX`). So the vocabulary gets its own
crate, which every driver takes, and the PHY crate depends on it.

### Piece 4: The DMA region and the register-and-time trait

Milestone 1129 (the combine review: each crate's interface against the best in its space) owns
both questions; its [shared-shapes table](1129-crate-interfaces-best-in-class.md#across-crates-what-they-share)
holds the rulings so far. This block adds the network evidence and decides nothing there.

- `DirectMemoryAccessRegion`: all five new drivers run descriptor rings, so the count of ring
  drivers that need the region goes from two to seven. The ruled shape (an `unsafe trait` that
  reports `direct_memory_access_bus_address() -> memory_address_kinds::VirtualDeviceAddress`, owned
  by the data plane) fits each of them. Seven copies of one `unsafe trait` means seven `# Safety`
  sections to keep in step. This block asks 1129 to settle one trait or two before the first of the
  five new drivers starts.
- `Hardware` and `RegisterWindowAndClock`: the common core is `read(u32) -> u32`, `write(u32, u32)`
  and a microsecond delay or clock. `e1000e` adds flash status, the PCI vendor and `note`;
  `designware_mobile_storage` keeps a clock read in the same trait (1142 D6, 2026-12-01). The four
  PCI chips among the five new drivers would each declare the same core again. 1129 decides whether
  that core becomes shared.

## What stays per chip

Descriptors and their layouts, rings and tails, bring-up and reset sequences, vendor PHY registers
(Intel's paged registers, Motorcomm's extended ones, Realtek's OCP), MAC address reads, simulators
and offloads. Each `Bus` that implements `ManagementDataIo` over a chip's MDIO registers stays with
that chip, as does `e1000e`'s `LinkReport::NotChecked`.

## The order of work

1. The architect rules the doors below.
2. The link crate and the PHY crate each get a repository from the crate template after their review
   clears, as every crate repository so far has.
3. `designware_ethernet` moves first, because it supplies most of the code: it deletes its copies
   and takes both crates. A pre-release tag follows, then a nife pin bump that cites the landed
   commit.
4. `e1000e` moves next, with its own tag and its own nife pin bump.
5. nife's `nic_device.rs` reads link state from each transport through the shared vocabulary.
6. Milestones 1196 to 1200 build on the shared crates.

## Measured cost

Counted at partsfoundry/designware_ethernet@1495f95 and partsfoundry/e1000e@825c823.

| | lines |
|---|---|
| `designware_ethernet` today | 8,832 in `src/` |
| leaves it | about 750, 8.5 percent: 116 of constants, 44 of trait, 82 of helpers, 121 of helper tests, 45 of `link.rs`, 82 of decode, 37 of `read_link`, 155 of decode tests and about 65 of Kani harness |
| `e1000e` today | 9,911 in `src/` |
| leaves it | about 70, under 1 percent: 31 of register constants, 24 of bits and composites, the link bit and the `LinkSpeed` enum; `from_status` stays |
| the PHY crate | about 900: the 750 that move, an associated error type, the two pause bits `e1000e` holds, README and tests |
| the link crate | about 80: `LinkSpeed` with four variants, `Link`, and `megabits_per_second` |

Each of the five new drivers saves the same clause 22 block that `designware_ethernet` sheds, less
the decode for the three that read speed from the MAC.

## A repository each

The 2026-11-04 rule gives a crate its own repository only if it is publishable on its merits or
shared. Both crates are both. The link crate serves seven drivers, and the PHY crate serves the
five that read clause 22 registers. A generic clause 22 crate with a proved decode is useful
outside partsfoundry, and the demand below shows people look for one.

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
`Mbps1000`, and it carries no Kani proof. Taking it would mean a third-party dependency, an MDIO
read with no timeout, and names the ratified rules refuse.

## Crate text

Neither crate names nife, in source, README or metadata, as every partsfoundry crate does. Wire
literals do not arise here.

## Doors, for later rulings

None is ruled here. Each puts its recommendation first. A PROPOSED decision file is not needed: as
in 1145 and 1195, a crate's one-way doors live in its block until the architect rules them.

One-way, since a caller outside the repository acts on each once a release is out:

- A. The stack interface. Recommended: no trait crate and no third-party stack dependency in version
  0.1. Each driver keeps the inherent data-plane shape both already share, and the consumer adapts
  it, as nife does today. Alternatives: `embassy-net-driver` 0.2 behind a feature (wide uptake,
  frozen upstream, MIT or Apache-2.0, no required dependencies); `xarxa-driver` behind a feature
  (the successor, still changing); a partsfoundry trait crate (one consumer today). A feature adds
  later without breaking anyone, and the second adapter feature also triggers 1129's feature-name
  rule. Third-party dependency approval stays the architect's.
- B. Own the PHY crate rather than take `ieee802_3_miim`. Recommended: own it, for the reasons under
  Measured demand.
- C. The PHY crate's trait. Recommended: `ManagementDataIo` as `designware_ethernet` built it, with
  `read(bus_address, register) -> Result<u16, Self::Error>` and `write` to match, but with an
  associated error type so that `e1000e`'s MDIC errors fit. Alternative: the concrete `Error` it
  has today, which every implementer would have to map into.
- D. Clause 45. Recommended: out of version 0.1, added later as a module.
- E. Where the link vocabulary lives. Recommended: its own crate, as in all three systems read.
  Alternatives: inside the PHY crate, which would make virtio-net depend on PHY registers it never
  reads; or inside an interface crate, which door A declines.
- F. Duplex as `full_duplex: bool`, as both crates hold it today. Recommended: keep it; Linux's
  third value, `DUPLEX_UNKNOWN`, maps to no `Link` at all. Alternative: a `Duplex { Half, Full }`
  enum.
- G. Names, all provisional: the PHY crate `ethernet_physical_layer_device`, the link crate
  `ethernet_link` (both free on crates.io on 2026-12-01), and the variant
  `TwoAndAHalfGigabitsPerSecond`. Alternatives for the crate: `media_independent_interface`, after
  the IEEE term for the clause 22 register set.
- H. The DMA region and the register-and-time trait. Recommended: rule both under 1129 before
  the first of the five new drivers starts, with the evidence above. This block does not own either.

Two-way:

- Whether `designware_ethernet` keeps `read_link` as a thin wrapper or callers use the PHY crate's
  directly. Recommended: the PHY crate's, and the wrapper goes.
- Whether `e1000e` starts using the shared decode for diagnostics. Recommended: no; the MAC's
  `STATUS` register stays its source.

## Done when

1. Doors A to H carry rulings.
2. Both crates exist in partsfoundry with the template's gates green, and the decode's Kani harness
   runs in the PHY crate.
3. `designware_ethernet` and `e1000e` hold no clause 22 constant and no `LinkSpeed` of their own,
   each at a pre-release tag, and nife pins both tags.
4. Milestones 1196 to 1200 cite these crates in their Reuse lines.

## BUGS

- The line counts for what leaves each crate come from reading the files, not from a built branch.
  The first move measures them again.
- The demand table counts crates.io dependents only. Git dependents such as `embassy-net`'s are
  invisible to it.

## Index row

Two Ethernet drivers carry their own copies of the clause 22 registers, the link decode and
`LinkSpeed`, and five more are coming. Two shared partsfoundry crates, one for the physical layer
device and one for the link vocabulary, take those copies once, with the decode's Kani proof. The
existing drivers move onto them before any new driver starts. Eight doors wait for rulings,
among them whether to take a network-stack trait at all.
