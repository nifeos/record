---
status: PARTIAL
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
clause 22 registers and of the link decode, and a different link report from every driver. Before
this milestone two partsfoundry drivers carried those copies, and each new driver would have added
another.

Reuse: the clause 22 constants, `ManagementDataIo`, the link decode and its Kani proof in
`designware_ethernet`. The trait moves with typed arguments (door H); the constants become one typed
value per register (door G5a); the decode and its proof change to report the shared `Link` (piece
3). Considered and weighed below:
`embassy-net-driver`, its successor `xarxa-driver`, smoltcp's `phy::Device`, `ieee802_3_miim` and
`mdio`. The [prior-art appendix](1201-shared-network-driver-pieces/prior-art.md) records what this
lane read at source, at which commit. The [names appendix](1201-shared-network-driver-pieces/names.md)
lists every public name the two crates add. The
[link appendix](1201-shared-network-driver-pieces/link-vocabulary.md) holds door E's cases, and the
[doors appendix](1201-shared-network-driver-pieces/doors.md) every ruling.

§333 (how the Ethernet driver crates are named) renames `designware_ethernet` to
`designware_ethernet_quality_of_service` and `e1000e` to `e1000e_ethernet`. This block uses the new
names, except in commit citations.

Terms, at first use. The MAC (media access controller) sends and receives frames. The PHY (physical
layer device) drives the cable. MDIO (management data input/output) is the two-wire bus over which a
MAC reads and writes a PHY's 16-bit registers. Clause 22 of IEEE 802.3 defines 32 such registers.
Clause 45 defines a larger space in MMDs (MDIO manageable devices); 7.32 means MMD 7, register 32.
Autonegotiation is the exchange in which both ends advertise abilities and settle on the best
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
from main on 2026-08-29. There `embassy-net` drives `xarxa-driver`, whose trait has
changed three times since its 0.1.0 release and which lends the driver buffers it owns. The
[prior-art appendix](1201-shared-network-driver-pieces/prior-art.md#the-interface-a-stack-drives)
holds the dates and commits.

Released `embassy-net` 0.9.1 still drives `embassy-net-driver`. Version 0.1 leaves both out (call
A below), because one trait is frozen and the other still moves.

### Piece 2: The clause 22 registers, the clause 45 reach and the link decode

Copies in the tree before the moves:

| | `designware_ethernet_quality_of_service` | `e1000e_ethernet` |
|---|---|---|
| clause 22 registers | 8: control, status, both identifier words, advertisement, partner abilities, 1000BASE-T control and status | 6: the same less partner abilities and 1000BASE-T status |
| clause 22 bits | 18 | 11, plus 2 composites |
| registers in both | 6 | 6 |
| bits in both | 5: autonegotiation enable and restart, link status, 1000BASE-T full and half duplex advertisement | 5 |
| link decode | `link_from_registers`, after OpenBSD's `ukphy_status`, with a Kani harness | none; speed comes from the MAC's `STATUS` register |

The decode and its Kani harness come from `designware_ethernet_quality_of_service`, with call D's
gigabit gate built. The shared crate holds both, with the shared `Link` as the decode's result.
`e1000e_ethernet` has no PHY decode to share: it reads speed and duplex from the MAC's `STATUS`
register. It gains the named registers and bits it lacks, and keeps its MDIC access.

`e1000e_ethernet`'s PHY register numbers are `u32` values that carry Intel's page encoding. The shared
crate's register type cannot be that encoding, since a clause 22 register is a five-bit number on
every PHY. So the shared crate takes door H's checked `ClauseTwentyTwoRegister`, and Intel's paged
registers stay in `e1000e_ethernet`.

Advertising 2.5GBASE-T takes clause 45; learning the speed does not. Milestone 1200 (a driver
crate for the Intel I225 and I226) sets bit 0x0080 of 7.32 through clause 22 registers 13 and 14,
as OpenBSD's `igc_phy.c` does. Milestone 1198 (a driver
crate for the Realtek RTL8125 2.5-gigabit family) writes the same bits into a vendor copy of 7.32,
which stays in its crate. Both read the speed from a register of their own. Version 0.1 carries
the reach through registers 13 and 14 as provided methods of `ManagementDataIo` and two public
helpers (door G5b group 1), as `ieee802_3_miim`'s `mmd.rs` does. 7.32 ships with its 2.5G, 5G and
10G bits; 7.33 is held (group 5b).

The PHY crate's `lib.rs` and README carry the NetBSD Foundation's BSD-2-Clause notice, because the
decode follows `ukphy_status`.

### Piece 3: The link vocabulary

A network stack needs only to know whether the link is up. Speed and duplex go to whoever inspects
the interface, as `ifconfig` shows them, and to the driver, which programs its MAC with
them. Both drivers hold a three-rate `LinkSpeed` and a `full_duplex: bool`, which cannot describe
virtio-net, whose speed is any number up to `INT_MAX` or unknown. The [link appendix](1201-shared-network-driver-pieces/link-vocabulary.md)
lists every case, from 10 Mbit/s to virtio's open number.

The shape that fits every case, as doors E and G2 rule it:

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

pub struct MegabitsPerSecond(u32);

#[non_exhaustive]
pub enum Duplex { Half, Full }
```

`MegabitsPerSecond` keeps its field private, with `const fn new(u32)` and `const fn get(self)`.
`None` is an unknown speed, so virtio's speed 0 stays a real 0, and virtio's values above
0x7fffffff map to `None`. An unknown duplex is `None` too. IEEE 802.3 defines only half and full,
yet `Duplex` stays `#[non_exhaustive]`, the maintainer's provisional call F: dropping the attribute
later breaks no caller, and adding it would.

`Up` means frames can flow. Incomplete autonegotiation, or no common ability, maps to `Down`; an
unknown rate, such as a stray Realtek speed code, maps to `Up` with no speed. Loopback is a mode,
not a link state, and no variant means "not checked". The shared `Link` is what a driver reports.
Each driver keeps a private closed speed type to program its MAC, because its MAC code matches the
rates exhaustively; under G4, `designware_ethernet_quality_of_service` takes the shared `Up` and
refuses a link its MAC cannot run with `link::UnsupportedLinkError`. The link appendix gives both rules with their sources.

OpenBSD and FreeBSD keep this vocabulary in `net/if_media.h`, apart from their PHY layer in
`dev/mii`. virtio-net has no PHY yet reports speed and duplex. The vocabulary gets its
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

1. The architect rules the doors. Done: the architect has ruled every door, and the per-register
   names are the maintainer's provisional names.
2. §333's renames have landed: both repositories, their packages and tags, and nife's pins carry
   the new names, so each nife pin bump below changes one thing.
3. The link crate has its repository, `partsfoundry/ethernet_link_state`, made from the crate
   template, and both drivers report its `Link`:
   partsfoundry/designware_ethernet_quality_of_service#43 and partsfoundry/e1000e_ethernet#73.
4. The PHY crate has its repository, `partsfoundry/ethernet_physical_layer_device`. Its
   template, settings and license files are partsfoundry/ethernet_physical_layer_device#1.
5. The crate itself, with the clause 22 registers, the clause 45 reach, the decode and its Kani
   harness, is partsfoundry/ethernet_physical_layer_device#2.
6. `designware_ethernet_quality_of_service`, which supplied most of the code, has deleted its
   copies and takes the shared crate, in partsfoundry/designware_ethernet_quality_of_service#76
   and partsfoundry/designware_ethernet_quality_of_service#90. Its tag is `v0.1.0-pre.8`, and
   nifeos/nife#5403 pins nife at that tag and not its commit.
7. `e1000e_ethernet` has moved, in partsfoundry/e1000e_ethernet#107. Its tag is `v0.1.0-pre.9`,
   and nifeos/nife#5258 pins nife at the tag's commit.
8. nife's `nic_device.rs` reads link state from each transport through the shared vocabulary.
9. Milestones 1196 to 1200 build on the shared crates.

## Measured cost

Counted at partsfoundry/designware_ethernet_quality_of_service@1495f95 and partsfoundry/e1000e_ethernet@825c823.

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

Door R rules two repositories. Both crates meet the 2026-11-04 rule: the link crate serves
seven drivers, and the PHY crate serves the five that read clause 22 registers. A generic clause 22
crate with a proved decode is useful outside partsfoundry. The
[prior-art appendix](1201-shared-network-driver-pieces/prior-art.md#measured-demand) measures the
demand on crates.io: `ieee802_3_miim`, the one close comparable, had 31,255 downloads in 90 days on
2026-12-08. Its MDIO read cannot fail or time out, it takes two third-party dependencies, and it
carries no Kani proof.

## Crate text

Neither crate names nife, in source, README or metadata, as every partsfoundry crate does. Wire
literals do not arise here.

## Built

- The decode's gigabit gate, in `designware_ethernet_quality_of_service`
  (partsfoundry/designware_ethernet_quality_of_service#42). `read_link` reads the extended status
  register (15) only when the status register's extended status bit says it exists, and registers 9
  and 10 only when register 15 reports 1000BASE-T at either duplex. The decode applies the same gate.
  Four crate-private constants join the table: `BASIC_MODE_STATUS_EXTENDED_STATUS`,
  `EXTENDED_STATUS_REGISTER`, `EXTENDED_STATUS_1000BASE_T_FULL_DUPLEX` and
  `EXTENDED_STATUS_1000BASE_T_HALF_DUPLEX`, each named as the names appendix gives it. The Kani
  harness takes register 15 as a seventh unconstrained register and checks that a gigabit link needs
  the gate. This is the part of call D that changes behavior inside an existing crate with no
  public name, so it needs no door; it moved with the decode into the PHY crate.

## The maintainer's provisional calls

The [calls appendix](1201-shared-network-driver-pieces/provisional-calls.md) holds each two-way call
with its prior art and the alternative it declined:

- A: no stack trait in version 0.1.
- D: the decode's gigabit gate, and its keeping the second of its two status reads, as NetBSD does.
- F: `Duplex` is `#[non_exhaustive]`.
- No `read_link` wrapper, and `e1000e_ethernet` keeps `STATUS`.
- Flow control, the leader or follower role, and loopback stay out of the 0.1 report.
- `Link` is `#[non_exhaustive]`.
- The names of each register's type, accessors and enums (door G5b group 4).

## The doors, as ruled

The [doors appendix](1201-shared-network-driver-pieces/doors.md) states each rule, its date and its
prior art.

- B (A, 2026-12-01 UTC): partsfoundry writes its own PHY crate.
- R (A, 2026-12-08 UTC; amended A, 2026-12-24 UTC): two crates,
  `ethernet_link_state` with no dependencies and `ethernet_physical_layer_device` on top of it;
  virtio-net takes only the first. `e1000e_ethernet` takes the PHY crate in addition to it and
  moves its clause 22 register and bit constants onto it.
- E2 (A, 2026-12-08 UTC): `Up` holds speed as `Option<MegabitsPerSecond>` over a `u32`.
- H (A, 2026-12-08 UTC): checked `PhysicalLayerDeviceBusAddress` and `ClauseTwentyTwoRegister`.
- G1 and G2 (A, 2026-12-08 UTC): the crate names and the link crate's names, with an unknown duplex
  as `None`.
- G4 (A, 2026-12-08 UTC; amended A, 2026-12-25 UTC): `e1000e_ethernet` reports `LinkReport::Checked(Link)`;
  `designware_ethernet_quality_of_service` takes the shared `Up` and refuses what its MAC cannot run.
- G5a (B, 2026-12-08 UTC): one hand-written typed value per register; no flat bit constants.
- G5b groups 1, 2, 3a, 3b, 5a and 5b (2026-12-08 UTC): the trait and functions, the address types
  and free register constants, the accessor scheme. Then leader and follower after IEEE Std
  802.3-2022 Annex K, the clause 22 registers that ship, and 7.32's three speed bits with 7.33
  waiting.

## Done when

1. Every door carries a ruling. Done.
2. Both crates exist in partsfoundry with the template's gates green, and the decode's Kani harness
   runs in the PHY crate. Done.
3. `designware_ethernet_quality_of_service` and `e1000e_ethernet` hold no clause 22 constant of
   their own and report the link as the shared `Link`, each at a pre-release tag, and nife pins both
   tags. Done.
4. Milestones 1196 to 1200 cite these crates in their Reuse lines.

## BUGS

- The line counts for what leaves each crate come from reading the files before the moves, and the
  moves did not measure them.
- The prior-art appendix's demand table counts crates.io dependents only. Git dependents such as `embassy-net`'s are
  invisible to it.

## Follow-on

- **Done.** The decode's gigabit gate, in partsfoundry/designware_ethernet_quality_of_service#42.
- **Done.** The architect has ruled every door; the per-register names are the maintainer's provisional names.
- **Done.** An independent review of both crates' interfaces. Its findings are build requirements
  in the [doors appendix](1201-shared-network-driver-pieces/doors.md#build-requirements-from-the-interface-review)
  and renames in the names appendix.
- **Done.** The PHY crate's template and build, in partsfoundry/ethernet_physical_layer_device#1
  and partsfoundry/ethernet_physical_layer_device#2.
- **Done.** The move of `e1000e_ethernet` onto the PHY crate, in partsfoundry/e1000e_ethernet#107,
  with its tag `v0.1.0-pre.9` and nife's pin there (nifeos/nife#5258).
- **Done.** The move of `designware_ethernet_quality_of_service` onto the PHY crate, in
  partsfoundry/designware_ethernet_quality_of_service#76 and
  partsfoundry/designware_ethernet_quality_of_service#90, with its tag `v0.1.0-pre.8` and nife's
  pin at that tag (nifeos/nife#5403).
- **Outstanding.** The rest of the order of work: nife's `nic_device.rs`, and the Reuse lines of
  1196 to 1200.
- **Outstanding.** 7.33 and its link partner bits wait for a reading of its table in IEEE Std
  802.3-2022 (door G5b group 5b). 7.32's leader and follower bits, 15 and 14, have their names and
  join later with no break.
- **Outstanding.** Registers 7, 8, 11 and 12, the 1000BASE-X pages of registers 4 and 5, and the
    100BASE-T2 layout of registers 9 and 10 have no type in 0.1 (group 5a); each joins with no break
  when a driver needs it.
- **Outstanding.** The pure decode made public, typed over the register values, so a driver
  reading the registers its own way decodes the same `Link`.
- **Outstanding.** A PHY probe that refuses an identifier of all zeros or all ones, as no PHY
  answers there.
- **Outstanding.** The `ClauseFortyFiveFrames` trait, for a bus that sends native clause 45 frames,
  so a driver chooses per PHY (door G5b group 1, amendment A).
- **Outstanding.** A soft reset through register 0 bit 15 that polls until the bit clears.
- **Outstanding.** A helper that advertises every ability the PHY reports.
- **Outstanding.** The PHY crate re-exports `ethernet_link_state`, so a driver needs one
  dependency.
- **Outstanding.** Documentation of the register 0 bits that clear themselves, register 10
  clearing its counters on read, and address 0 acting as a broadcast on some PHYs.
- **Done.** Documentation that the trailing write of 0 to register 13 follows igc's, in
  partsfoundry/ethernet_physical_layer_device#2.

## First publish

- `ethernet_link_state`: [its first-publish appendix](1201-shared-network-driver-pieces/ethernet-link-state-first-publish.md). Condition 1 met: [milestone 1337 (what an outside maintainer would fix)](1337-ethernet-link-state-outside-review.md) reads BUILT. Condition 3 open: [1344](1344-ethernet-link-state-release-review.md) reads PARTIAL.
- `ethernet_physical_layer_device`: [its first-publish appendix](1201-shared-network-driver-pieces/ethernet-physical-layer-device-first-publish.md). Condition 1 met: [milestone 1347 (what an outside maintainer would fix)](1347-ethernet-physical-layer-device-outside-review.md) reads BUILT.
- [The PHY release review](1346-ethernet-physical-layer-device-release-review.md), under milestone 1129 (the combine review), reads BUILT. Conditions 3 and 4 are met.

## Index row

Two Ethernet drivers carried their own copies of the clause 22 registers, the link decode and a link
report, and five more are coming. Two shared partsfoundry crates, one for the physical layer
device and one for a link vocabulary that also fits virtio-net, now hold those pieces once, with the
decode's Kani proof, and both existing drivers have moved onto them. The architect has
ruled every door, owning the PHY crate among them, and the decode's gigabit gate runs in
`ethernet_physical_layer_device`. The interfaces have had their review, and the PHY crate is
built to its requirements. Each driver has a pre-release tag that holds its move, and nife pins
both. Next: nife's `nic_device.rs`.
