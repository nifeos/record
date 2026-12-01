---
status: NOT-STARTED
raised: 2026-12-01
milestone_dependencies: 1129
decision_dependencies: 329, 333
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1201. The shared network-driver pieces

*(The number, title and slug are provisional. The branch that wrote this block is
`lane/1201-link-vocabulary-review`.)*

What drives it: the architect ruled on 2026-12-01 (UTC) that the pieces network drivers share get
settled before five new driver crates exist. Those five are virtio-net, RTL8111, RTL8125, I210 and
I225/I226, milestones 1196 to 1200 (record PR #197). What it saves: a sixth and seventh copy of the
clause 22 registers and of the link decode, and a different link report from every driver. Two
partsfoundry drivers carry those copies today, and each new driver would add another.

Reuse: the clause 22 constants, `ManagementDataIo`, the link decode and its Kani proof in
`designware_ethernet`. The constants and the trait move as built; the decode and its proof change to
report the shared `Link` (piece 3). Considered and weighed below:
`embassy-net-driver`, its successor `xarxa-driver`, smoltcp's `phy::Device`, `ieee802_3_miim` and
`mdio`. The [prior-art appendix](1201-shared-network-driver-pieces/prior-art.md) records what this
lane read at source, at which commit. The [names appendix](1201-shared-network-driver-pieces/names.md)
lists every public name the two crates would add. The
[link appendix](1201-shared-network-driver-pieces/link-vocabulary.md) holds door E's cases.

§333 (how the Ethernet driver crates are named) renames `designware_ethernet` to
`designware_ethernet_quality_of_service` and `e1000e` to `e1000e_ethernet`. This block uses the new
names, except in commit citations.

Terms, at first use. The MAC (media access controller) sends and receives frames. The PHY (physical
layer device) drives the cable. MDIO (management data input/output) is the two-wire bus over which a
MAC reads and writes a PHY's 16-bit registers. Clause 22 of IEEE 802.3 defines 32 such registers.
Clause 45 defines a larger space in MMDs (MDIO manageable devices); 7.32 means MMD 7, register 32.
Autonegotiation is the exchange in which both ends advertise their abilities and settle on the best
they share. MDIC is Intel's MAC register for reaching the PHY. OCP is Realtek's on-chip register bus.

## Goal

Two new partsfoundry crates hold what every Ethernet driver needs and no chip owns. One holds the
clause 22 registers of a physical layer device, the clause 45 autonegotiation registers reached
through them, and the decode of speed and duplex. The other holds the link vocabulary, which fits
every driver in view with no exception. `designware_ethernet_quality_of_service` and
`e1000e_ethernet` move onto both, each
followed by a nife pin bump. The five new drivers then start from the shared crates.

## The pieces

### Piece 1: The interface a network stack drives

Today nife's `components/src/nic_device.rs` (147 lines) wraps each transport into smoltcp's
`phy::Device` by hand. An enum `NicTransport` holds a virtio, an `e1000e` or a `designware_ethernet`
transport, and every method matches over it. It reports no link state.

The two drivers already share one inherent shape on their `DataPlane`:
`receive(&mut self, out: &mut [u8]) -> Option<usize>`,
`transmit(&mut self, frame: &[u8]) -> Result<(), TransmitError>` and `can_transmit(&mut self)`,
the copy-in, copy-out shape of Redox's `NetworkAdapter`.

The brief asked this block to weigh `embassy-net-driver` behind a feature, but Embassy removed it
from its main branch on 2026-08-29. There `embassy-net` drives `xarxa-driver`, whose trait has
changed three times since its 0.1.0 release and which lends the driver buffers it owns. The
[prior-art appendix](1201-shared-network-driver-pieces/prior-art.md#the-interface-a-stack-drives)
holds the dates and commits.

Released `embassy-net` 0.9.1 still drives `embassy-net-driver`. Version 0.1 leaves both out (call
A below), because one trait is frozen and the other still moves.

### Piece 2: The clause 22 registers, the clause 45 reach and the link decode

Copies in the tree today:

| | `designware_ethernet_quality_of_service` | `e1000e_ethernet` |
|---|---|---|
| clause 22 registers | 8: control, status, both identifier words, advertisement, partner abilities, 1000BASE-T control and status | 6: the same less partner abilities and 1000BASE-T status |
| clause 22 bits | 18 | 11, plus 2 composites |
| registers in both | 6 | 6 |
| bits in both | 5: autonegotiation enable and restart, link status, 1000BASE-T full and half duplex advertisement | 5 |
| link decode | `link_from_registers`, after OpenBSD's `ukphy_status`, with a Kani harness | none; speed comes from the MAC's `STATUS` register |

`designware_ethernet_quality_of_service` already reads and proves the decode
(`a_link_is_decoded_only_from_what_the_registers_say` in `src/proofs.rs`). The shared crate takes it,
with the two changes of call D and the shared `Link` as its result, so the proof changes with it.
`e1000e_ethernet` has no PHY decode to share: it reads speed and duplex from the MAC's `STATUS`
register. It gains the named registers and bits it lacks, and keeps its MDIC access.

`e1000e_ethernet`'s PHY register numbers are `u32` values that carry Intel's page encoding. The shared
crate's register type cannot be that encoding, since a clause 22 register is a five-bit number on
every PHY. So the shared crate takes `u8` registers, and Intel's paged registers stay in
`e1000e_ethernet`.

Advertising 2.5GBASE-T takes clause 45; learning the speed does not. Milestone 1200 (a driver
crate for the Intel I225 and I226) sets bit 0x0080 of 7.32 through clause 22 registers 13 and 14,
as Linux's `igc_phy.c` does, and reads the partner's bit 0x0020 of 7.33. Milestone 1198 (a driver
crate for the Realtek RTL8125 2.5-gigabit family) writes the same bits into a vendor copy of 7.32,
which stays in its crate. Both read the speed from a register of their own. So version 0.1 carries
the reach through registers 13 and 14 as a helper over `ManagementDataIo` (call D below), as
`ieee802_3_miim`'s `mmd.rs` does.

The PHY crate's `lib.rs` and README carry the NetBSD Foundation's BSD-2-Clause notice, because the
decode follows `ukphy_status`. `designware_ethernet` carries that notice today for the same code.

### Piece 3: The link vocabulary

A network stack needs only to know whether the link is up. Speed and duplex go to whoever inspects
the interface, as `ethtool` shows them on Linux, and to the driver, which programs its MAC with
them. Both drivers hold a three-rate `LinkSpeed` and a `full_duplex: bool`, which cannot describe
virtio-net, whose speed is any number up to `INT_MAX` or unknown. The [link appendix](1201-shared-network-driver-pieces/link-vocabulary.md)
lists every case, from 10 Mbit/s to virtio's open number.

The shape that fits every case, provisional in every name, with door E1's option A:

```rust
#[non_exhaustive]
pub enum Link {
    Down,
    #[non_exhaustive]
    Up { speed: Option<MegabitsPerSecond>, duplex: Duplex },
}

impl Link {
    pub const fn up(speed: Option<MegabitsPerSecond>, duplex: Duplex) -> Link;
}

pub struct MegabitsPerSecond(u32);

#[non_exhaustive]
pub enum Duplex { Half, Full, Unknown }
```

`MegabitsPerSecond` keeps its field private, with `const fn new(u32)` and `const fn get(self)`.
`None` is an unknown speed, so virtio's speed 0 stays a real 0. A duplex has no number to hold a
sentinel, so unknown is a variant. IEEE 802.3 defines only half and full, yet `Duplex` stays
`#[non_exhaustive]`: dropping the attribute later breaks no caller, and adding it would.

`Up` means frames can flow. Incomplete autonegotiation, or no common ability, maps to `Down`; an
unknown rate, such as a stray Realtek speed code, maps to `Up` with no speed. Loopback is a mode,
not a link state, and no variant means "not checked". The shared `Link` is what a driver reports.
Each driver keeps its own closed speed type to program its MAC, because its MAC code matches the
rates exhaustively. The link appendix gives both rules with their sources.

All three systems read keep this vocabulary apart from their PHY layer. OpenBSD and FreeBSD hold it
in `net/if_media.h`, apart from `dev/mii`. Linux holds it in `uapi/linux/ethtool.h`, apart from
phylib. virtio-net has no PHY at all and still reports speed and duplex. So the vocabulary gets its
own crate, which every driver takes, and the PHY crate depends on it.

### Piece 4: The DMA region and the register-and-time trait

Milestone 1129 (the combine review: each crate's interface against the best in its space) owns
both questions; its [shared-shapes table](1129-crate-interfaces-best-in-class.md#across-crates-what-they-share)
holds the rulings so far. This block adds evidence and decides nothing there, and the first of the
five new drivers waits for those rulings. All five run descriptor rings, so seven drivers would need
`DirectMemoryAccessRegion` and its `# Safety` section, against two today. The four PCI chips among
the five would each declare again the core of `Hardware`: `read(u32) -> u32`, `write(u32, u32)` and
a microsecond delay or clock.

## What stays per chip

Descriptors and their layouts, rings and tails, bring-up and reset sequences, each MAC's own speed
type, vendor PHY registers
(Intel's paged registers, Motorcomm's extended ones, Realtek's OCP and its copy of 7.32), MAC address
reads, simulators and offloads. Each `Bus` that implements `ManagementDataIo` over a chip's MDIO
registers stays with that chip, as does `e1000e_ethernet`'s `LinkReport::NotChecked`.

## The order of work

1. The architect rules doors E and G below.
2. §333's renames land first in both existing crates: the package, the repository with its
   redirect, the tags, the crate-workflows settings key for `e1000e_ethernet`, nife's pins, then
   basalt's pin. No move below starts in a repository before its rename has landed, so each nife
   pin bump changes one thing.
3. The link crate and the PHY crate each get a repository from the crate template after their review
   clears, as every crate repository so far has.
4. `designware_ethernet_quality_of_service` moves first, because it supplies most of the code: it
   deletes its copies and takes both crates. A pre-release tag follows, then a nife pin bump that
   cites the landed commit.
5. `e1000e_ethernet` moves next, with its own tag and its own nife pin bump.
6. nife's `nic_device.rs` reads link state from each transport through the shared vocabulary.
7. Milestones 1196 to 1200 build on the shared crates.

## Measured cost

Counted at partsfoundry/designware_ethernet@1495f95 and partsfoundry/e1000e@825c823.

| | lines |
|---|---|
| `designware_ethernet` today | 8,832 in `src/` |
| leaves it | about 700, 8 percent: 116 of constants, 44 of trait, 82 of helpers, 121 of helper tests, 82 of decode, 37 of `read_link`, 155 of decode tests and about 65 of Kani harness; `link.rs` (45) stays for the MAC |
| `e1000e` today | 9,911 in `src/` |
| leaves it | about 60, under 1 percent: 31 of register constants, 24 of bits and composites and the link bit; `LinkSpeed` stays as a private enum |
| the PHY crate | about 1,050: the 700 that move, an associated error type, the bits the names appendix adds, the clause 45 helper and names, README and tests |
| the link crate | about 90: `Link` with its constructor, `MegabitsPerSecond` and `Duplex` |

Each new driver saves the clause 22 block, and the I225/I226 the clause 45 reach as well.

## A repository each

The 2026-11-04 rule gives a crate its own repository only if it is publishable on its merits or
shared. Both crates are both. The link crate serves seven drivers, and the PHY crate serves the
five that read clause 22 registers. A generic clause 22 crate with a proved decode is useful
outside partsfoundry. The [prior-art appendix](1201-shared-network-driver-pieces/prior-art.md#measured-demand)
measures the demand on crates.io: `ieee802_3_miim`, the one close comparable, had 31,088 downloads
in 90 days. Its MDIO read cannot fail or time out, it takes two third-party dependencies, and it
carries no Kani proof.

## Ruled: partsfoundry writes its own PHY crate

Door B, ruled A on 2026-12-01 (UTC): partsfoundry writes its own PHY crate rather than take
`ieee802_3_miim`. The crate takes from each existing driver:

- From `designware_ethernet_quality_of_service`: the register set, the decode from both ends' advertisements, and the
  Kani proof.
- From `e1000e_ethernet`: the naming and documentation style. Each register and bit has a spelled-out name,
  a doc alias for the standard's name, doc aliases for the OpenBSD and FreeBSD names, and a
  citation of its source file.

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
- C. `ManagementDataIo` as `designware_ethernet_quality_of_service` built it, with
  `read(bus_address, register) -> Result<u16, Self::Error>` and `write` to match, but with an
  associated error type so that `e1000e_ethernet`'s MDIC errors fit.
- D. Clause 45 through clause 22 registers 13 and 14, with 7.32, 7.33 and their speed bits named,
  is in version 0.1. A clause 45 frame on the wire is out until a chip needs it. The helper makes
  four calls: register 13 with the device, register 14 with the address, register 13 with the data
  function, then the data on register 14. It then writes 0 back to register 13, as Linux's
  `__igc_access_xmdio_reg` does. A bus that shares the MDIO lines with firmware behind a semaphore
  holds it across the whole sequence, because another master's write within it redirects register 14.
  igc takes its semaphore once per register access instead, which leaves that window open.
- D, the decode. It follows `ukphy_status` in two places where
  `designware_ethernet_quality_of_service` departs from it today. It ORs two reads of the status
  register, where the crate discards the first. It reads registers 9 and 10 only when the extended
  status register (15) reports 1000BASE-T ability, where the crate always reads them. On a 10/100
  PHY those registers do not exist, and whatever they return could decode as 1000 Mbit/s.
- F. Duplex is the enum `Duplex { Half, Full, Unknown }`, not a `bool`. Door E1 contains this type,
  so a ruling on E1 settles F as well.
- Whether `designware_ethernet_quality_of_service` keeps `read_link` as a thin wrapper. The call: callers use the PHY
  crate's, and the wrapper goes.
- Whether `e1000e_ethernet` uses the shared decode for diagnostics. The call: no; the MAC's `STATUS` register
  stays its source.

## Doors for the architect

One-way, since a caller outside the repository acts on each once a release is out. As in 1145 and
1195, a crate's one-way doors live in its block. Each option list puts its recommendation first.

- E. The link vocabulary, in two parts. The [link appendix](1201-shared-network-driver-pieces/link-vocabulary.md)
  holds the cases and the mapping.
  - E1, whether `Up` can grow. Both options keep `Link` in its own crate; inside the PHY crate,
    virtio-net would depend on registers it never reads. Without an attribute, `Up` is frozen: a
    new field breaks every caller. OpenBSD's `ukphy_status` also reports flow control,
    master or slave, and loopback, and Realtek's `rtlgen_decode_physr` reports master or slave.
    - A (recommended, the stricter). Mark `Up` `#[non_exhaustive]` and build it only through
      `Link::up(speed, duplex)`. Callers match `Up { speed, duplex, .. }`, and a field can join later
      without a break. Dropping the attribute later is compatible; adding it after release is not.
    - B. Leave `Up` open, and record that flow control, master or slave, and loopback stay out of
      `Link` for good. A driver reports them through its own interface.
  - E2, the speed's representation.
    - A (recommended). A number, `Option<MegabitsPerSecond>` over a `u32`, as Linux holds it and as
      OpenBSD's `ifi_baudrate` holds the rate. No new rate is ever a breaking change or a naming
      question. The cost: a driver converts its closed speed to the number to report, and the
      decode's number back to its closed speed to program the MAC, with an arm for rates its MAC
      lacks. The decode's Kani proof changes to check the number.
    - B. An enum of named rates, as the BSDs' media words are, plus an `Other(u32)` for virtio. It
      needs a name for each rate and gives 2500 two spellings. Being `#[non_exhaustive]`, it still
      needs the same fallback arm in every driver, so it saves none of A's cost.
- G. Every new public name. The [names appendix](1201-shared-network-driver-pieces/names.md) lists
  them, the ratified names they change, and the spellings that sit unevenly today.
  - A (recommended). The crate names `ethernet_physical_layer_device` and `ethernet_link_state`,
    and `designware_ethernet_quality_of_service`'s ratified spellings for every register, with the
    additions and the two respellings the appendix gives. `ethernet_link_state` says what the crate
    holds; in Linux's rtnetlink, "link" alone means a whole interface.
  - B. `ethernet_link` for the link crate, shorter but open to that misreading.
  - C. `network_link`, not tied to Ethernet. Whole megabits cannot hold Wi-Fi's fractional rates,
    so the crate is an Ethernet crate in fact.

  G does not wait on §333. §333 names driver crates by the owner's identifier plus a kind word, and
  neither shared crate drives a chip, so §333 leaves both alone. All four crate names were free on
  crates.io on 2026-12-01.

## Done when

1. Doors E and G carry rulings.
2. Both crates exist in partsfoundry with the template's gates green, and the decode's Kani harness
   runs in the PHY crate.
3. `designware_ethernet_quality_of_service` and `e1000e_ethernet` hold no clause 22 constant of
   their own and report the link as the shared `Link`, each at a pre-release tag, and nife pins both
   tags.
4. Milestones 1196 to 1200 cite these crates in their Reuse lines.

## BUGS

- The line counts for what leaves each crate come from reading the files, not from a built branch.
  The first move measures them again.
- The prior-art appendix's demand table counts crates.io dependents only. Git dependents such as `embassy-net`'s are
  invisible to it.

## Index row

Two Ethernet drivers carry their own copies of the clause 22 registers, the link decode and a link
report, and five more are coming. Two shared partsfoundry crates, one for the physical layer
device and one for a link vocabulary that also fits virtio-net, take those copies once, with the
decode's Kani proof. The existing drivers move onto them before any new driver starts. Owning the PHY
crate is ruled; two doors wait: whether the link report can grow and how it holds speed, and the
names.
