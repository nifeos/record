---
status: NOT-STARTED
raised: 2026-12-01
milestone_dependencies: 1129
decision_dependencies: 329
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1201. The shared network-driver pieces

*(The number, title and slug are provisional. The branch that wrote this block is
`lane/1201-rework-link-vocabulary`.)*

What drives it: the architect ruled on 2026-12-01 (UTC) that the pieces network drivers share get
settled before five new driver crates exist. Those five are virtio-net, RTL8111, RTL8125, I210 and
I225/I226, milestones 1196 to 1200 (record PR #197). What it saves: a sixth and seventh copy of the
clause 22 registers, of `LinkSpeed` and of the link decode. Two partsfoundry drivers carry those
copies today, and each new driver would add another.

Reuse: the clause 22 constants, `ManagementDataIo`, the link decode and its Kani proof in
`designware_ethernet`, which move rather than get rewritten. Considered and weighed below:
`embassy-net-driver`, its successor `xarxa-driver`, smoltcp's `phy::Device`, `ieee802_3_miim` and
`mdio`. The [prior-art appendix](1201-shared-network-driver-pieces/prior-art.md) records what this
lane read at source, at which commit. The [names appendix](1201-shared-network-driver-pieces/names.md)
lists every public name the two crates would add.

## Goal

Two new partsfoundry crates hold what every Ethernet driver needs and no chip owns. One holds the
clause 22 registers of a physical layer device, the clause 45 autonegotiation registers reached
through them, and the decode of speed and duplex. The other holds the link vocabulary, which fits
every driver in view with no exception. `designware_ethernet` and `e1000e` move onto both, each
followed by a nife pin bump. The five new drivers then start from the shared crates.

## The pieces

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
  crate from its main branch on 2026-08-29, when embassy-rs/embassy PR #6860 ("net: port to new
  xarxa") merged.
- On that branch, `embassy-net` now drives `xarxa-driver` (0BSD) and pins it by git revision. Its
  changelog says each driver must now implement `xarxa-driver` instead.
- `xarxa-driver` 0.1.0 shipped on 2026-09-03. Its trait has changed at least three times since,
  all unreleased: on 2026-10-02, 2026-10-03 and 2026-11-23. crates.io lists no crate that depends
  on it, because `embassy-net` takes it from git.
- `xarxa-driver` hands the driver buffers it owns through a raw `free` function pointer. That is a
  different ownership model from a data plane that copies into a caller's slice.

Released `embassy-net` 0.9.1 still drives `embassy-net-driver`, and the demand is real. Version 0.1
still leaves both out (call A below), because one trait is frozen and the other still moves.

### Piece 2: The clause 22 registers, the clause 45 reach and the link decode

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
as built. `e1000e` has no PHY decode to share: it reads speed and duplex from the MAC's `STATUS`
register. It gains the named registers and bits it lacks, and keeps its MDIC access.

`e1000e`'s PHY register numbers are `u32` values that carry Intel's page encoding. The shared
crate's register type cannot be that encoding, since a clause 22 register is a five-bit number on
every PHY. So the shared crate takes `u8` registers, and Intel's paged registers stay in `e1000e`.

Clause 45 is needed to advertise 2.5 Gbit/s, though not to learn the speed. Milestone 1200 (a
driver crate for the Intel I225 and I226) needs it. Linux's `igc_phy.c` sets bit 0x0080 of clause
45 register 7.32 to advertise 2.5GBASE-T on those parts. It reaches 7.32 through clause 22
registers 13 and 14, the MMD access pair (`IGC_MMDAC`, `IGC_MMDAAD`). The partner's 2.5G ability is
bit 0x0020 of 7.33. Milestone 1198 (a driver crate for the Realtek RTL8125 2.5-gigabit family)
writes the same bits into a vendor copy of 7.32 (`RTL_MDIO_AN_10GBT_CTRL`, 0xa5d4), which stays in
its crate. Both read the speed itself from a register of their own: the I225's MAC `STATUS`, as
`e1000e` does, and the RTL8125's `RTL_PHYSR` at clause 22 register 0x1a.

So version 0.1 carries the clause 45 reach through registers 13 and 14 as a helper over
`ManagementDataIo`, and names 7.32, 7.33 and their 2.5G, 5G and 10G bits (call D below).
`ieee802_3_miim`'s `mmd.rs` reaches clause 45 the same way. A clause 45 frame on the wire, which the
MDIO bus would have to issue itself, stays out until a chip needs it.

The PHY crate's `lib.rs` and README carry the NetBSD Foundation's BSD-2-Clause notice, because the
decode follows `ukphy_status`. `designware_ethernet` carries that notice today for the same code.

### Piece 3: The link vocabulary

`LinkSpeed` exists twice with the same three variants: `TenMegabitsPerSecond`,
`HundredMegabitsPerSecond` and `OneGigabitPerSecond`, ratified 2026-12-01 (UTC).
`designware_ethernet` adds `Link { speed, full_duplex }`; `e1000e` adds
`LinkReport { NotChecked, Down, Up { speed, full_duplex } }`. Neither can describe virtio-net.

The cases the vocabulary must hold:

| source | speed | duplex |
|---|---|---|
| `designware_ethernet`, `e1000e`, RTL8111, I210 | 10, 100 or 1000 Mbit/s | half or full |
| RTL8125 (1198), I225/I226 (1200) | 2500 Mbit/s as well | full at 2500 |
| RTL8126, RTL8127 (named in 1198) | 5000 and 10000 Mbit/s | full |
| virtio-net with `VIRTIO_NET_F_SPEED_DUPLEX` | any number from 0 to `INT_MAX`; any other value means unknown | half, full or unknown |
| virtio-net without it | unknown | unknown |
| virtio-net without `VIRTIO_NET_F_STATUS` | link assumed up, speed and duplex unknown | unknown |

Only two of the five new drivers run at 2.5 Gbit/s: the RTL8125 and the I225/I226. Linux holds
speed as a plain number with `SPEED_UNKNOWN`, and checks virtio's against `INT_MAX`
(`ethtool_validate_speed`). The BSDs list each rate as a media word (`IFM_1000_T`, `IFM_2500_T`).

The shape that fits every row, provisional in every name:

```rust
#[non_exhaustive]
pub enum Link {
    Down,
    Up { speed: Option<MegabitsPerSecond>, duplex: Duplex },
}

pub struct MegabitsPerSecond(u32);

#[non_exhaustive]
pub enum Duplex { Half, Full, Unknown }
```

`MegabitsPerSecond` keeps its field private, with `const fn new(u32)` and `const fn get(self)`.
`None` is an unknown speed, so virtio's speed 0 stays a real 0. Duplex takes a variant for unknown
because its values are a closed set of two. The speed is open, so the number carries no sentinel
and the `Option` says unknown. `e1000e`'s `NotChecked` stays in `e1000e`, as
`LinkReport { NotChecked, Checked(Link) }`.

All three systems read keep this vocabulary apart from their PHY layer. OpenBSD and FreeBSD hold it
in `net/if_media.h`, apart from `dev/mii`. Linux holds it in `uapi/linux/ethtool.h`, apart from
phylib. virtio-net has no PHY at all and still reports speed and duplex. So the vocabulary gets its
own crate, which every driver takes, and the PHY crate depends on it.

`e1000e`'s `LinkSpeed::from_status` cannot stay a method once the type lives in another crate. It
becomes a private free function in `e1000e`'s `platform_controller_hub/link.rs`,
`speed_from_status(status: u32) -> MegabitsPerSecond`, still after FreeBSD's
`e1000_get_speed_and_duplex_copper_generic`.

### Piece 4: The DMA region and the register-and-time trait

Milestone 1129 (the combine review: each crate's interface against the best in its space) owns
both questions; its [shared-shapes table](1129-crate-interfaces-best-in-class.md#across-crates-what-they-share)
holds the rulings so far. This block adds the network evidence and decides nothing there. It
depends on 1129 for both, and the first of the five new drivers waits for those rulings.

- `DirectMemoryAccessRegion`: all five new drivers run descriptor rings, so the count of ring
  drivers that need the region goes from two to seven. The ruled shape (an `unsafe trait` that
  reports `direct_memory_access_bus_address() -> memory_address_kinds::VirtualDeviceAddress`, owned
  by the data plane) fits each of them. Seven copies of one `unsafe trait` means seven `# Safety`
  sections to keep in step.
- `Hardware` and `RegisterWindowAndClock`: the common core is `read(u32) -> u32`, `write(u32, u32)`
  and a microsecond delay or clock. `e1000e` adds flash status, the PCI vendor and `note`;
  `designware_mobile_storage` keeps a clock read in the same trait (1142 D6, 2026-12-01). The four
  PCI chips among the five new drivers would each declare the same core again.

## What stays per chip

Descriptors and their layouts, rings and tails, bring-up and reset sequences, vendor PHY registers
(Intel's paged registers, Motorcomm's extended ones, Realtek's OCP and its copy of 7.32), MAC address
reads, simulators and offloads. Each `Bus` that implements `ManagementDataIo` over a chip's MDIO
registers stays with that chip, as does `e1000e`'s `LinkReport::NotChecked`.

## The order of work

1. The architect rules doors E and G below.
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
| leaves it | about 70, under 1 percent: 31 of register constants, 24 of bits and composites, the link bit and the `LinkSpeed` enum; `from_status` stays as a free function |
| the PHY crate | about 1,000: the 750 that move, an associated error type, the two pause bits `e1000e` holds, the clause 45 helper and names, README and tests |
| the link crate | about 80: `Link`, `MegabitsPerSecond` and `Duplex` |

Each of the five new drivers saves the same clause 22 block that `designware_ethernet` sheds. The
I225/I226 also saves the clause 45 reach. Those that read speed from the MAC skip the decode.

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
`Mbps1000`, and it carries no Kani proof. Taking it would have meant a third-party dependency, an
MDIO read with no timeout, and names the ratified rules refuse.

## Ruled: partsfoundry writes its own PHY crate

Door B, ruled A on 2026-12-01 (UTC): partsfoundry writes its own PHY crate rather than take
`ieee802_3_miim`. The crate takes from each existing driver:

- From `designware_ethernet`: the register set, the decode from both ends' advertisements, and the
  Kani proof.
- From `e1000e`: the naming and documentation style. Each register and bit has a spelled-out name,
  a doc alias for the standard's name, doc aliases for the OpenBSD and FreeBSD names, and the
  source file it was read from.

## Crate text

Neither crate names nife, in source, README or metadata, as every partsfoundry crate does. Wire
literals do not arise here.

## The maintainer's provisional calls

Each is the maintainer's provisional call of 2026-12-01 (UTC). Each is two-way while nothing is
published, and the release review rechecks it.

- A. No stack trait in version 0.1. Each driver keeps the inherent data-plane shape both already
  share, and the consumer adapts it, as nife does today. A feature for `embassy-net-driver` or
  `xarxa-driver` adds later without breaking anyone. The second adapter feature also triggers
  1129's feature-name rule, and third-party dependency approval stays the architect's.
- C. `ManagementDataIo` as `designware_ethernet` built it, with
  `read(bus_address, register) -> Result<u16, Self::Error>` and `write` to match, but with an
  associated error type so that `e1000e`'s MDIC errors fit.
- D. Clause 45 through clause 22 registers 13 and 14, with 7.32, 7.33 and their speed bits named,
  is in version 0.1. A clause 45 frame on the wire is out until a chip needs it.
- F. Duplex is the enum `Duplex { Half, Full, Unknown }`, not a `bool`.
- Whether `designware_ethernet` keeps `read_link` as a thin wrapper. The call: callers use the PHY
  crate's, and the wrapper goes.
- Whether `e1000e` uses the shared decode for diagnostics. The call: no; the MAC's `STATUS` register
  stays its source.

## Doors for the architect

One-way, since a caller outside the repository acts on each once a release is out. A PROPOSED
decision file is not needed: as in 1145 and 1195, a crate's one-way doors live in its block until
the architect rules them. Each puts its recommendation first.

- E. The link vocabulary, in two parts.
  - E1, its shape and home. Recommended: `Link { Down, Up { speed, duplex } }` with
    `Duplex { Half, Full, Unknown }`, in its own crate, as in all three systems read. It fits every
    row of the table above. Alternatives: inside the PHY crate, which would make virtio-net depend on
    registers it never reads; or `designware_ethernet`'s `Link` with a fourth `LinkSpeed` variant,
    which fails virtio-net and the RTL8126.
  - E2, the speed's representation. Recommended: a number, `Option<MegabitsPerSecond>` over a `u32`,
    as Linux holds it. It takes any rate a device reports, so no new rate is ever a breaking change
    or a naming question. Alternative: an enum of named rates, as the BSDs' media words are, plus an
    `Other(u32)` for virtio. That needs a name for each rate and gives 2500 two spellings. With a
    number, no variant such as `TwoAndAHalfGigabitsPerSecond` exists.
- G. Every new public name. The [names appendix](1201-shared-network-driver-pieces/names.md) lists
  them: two crate names, `ManagementDataIo` and its methods, `Link`, `MegabitsPerSecond`, `Duplex`
  and its variants, and 44 register and bit constants. Recommended: the crate names
  `ethernet_physical_layer_device` and `ethernet_link`, both free on crates.io on 2026-12-01, and
  `designware_ethernet`'s ratified spellings for every register. The crate names wait on the naming
  convention for Ethernet crates that record PR #200 proposes. Two points for the ruling:
  - The two crates name the same register differently today. Register 0 is
    `BASIC_MODE_CONTROL_REGISTER: u8` in `designware_ethernet` and
    `PHYSICAL_LAYER_DEVICE_CONTROL_REGISTER: u32` in `e1000e`, whose `u32` carries Intel's page
    encoding. The shared crate takes the first, and `e1000e` keeps its paged constants beside it.
  - `ethernet_link` can read as the link layer, the MAC's layer, though it means the physical link's
    state. Alternatives: `ethernet_link_state` or `network_link`, the latter also free and not tied
    to Ethernet, which fits virtio-net.

## Done when

1. Doors E and G carry rulings.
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
device and one for a link vocabulary that also fits virtio-net, take those copies once, with the
decode's Kani proof. The existing drivers move onto them before any new driver starts. Owning the PHY
crate is ruled; two doors wait: the link vocabulary with its speed, and the names.
