---
status: BUILT
raised: 2026-12-27
built: 2027-01-02
delivered_by: partsfoundry/ethernet_link_state#41
milestone_dependencies: 1129, 1337
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1344. `ethernet_link_state`: the release review's findings

*(The number and the slug are provisional.)*

The release review of `partsfoundry/ethernet_link_state` at commit
`af1b09302ffd86e2f900746cea89743d9ae29cf0`, version `0.1.0-pre.1`, under milestone 1129 (the
combine review: each crate's interface against the best in its space), whose
[block](1129-crate-interfaces-best-in-class.md) sets its form. The crate moved to partsfoundry
after 1129 measured its scope and joins at its move. The baseline is milestone 1337
(`ethernet_link_state`: what an outside maintainer would fix before its first release),
[its block](1337-ethernet-link-state-outside-review.md) and
[its before-the-release appendix](1337-ethernet-link-state-outside-review/before-the-release.md).
Items 1 to 5 of that review closed in `partsfoundry/ethernet_link_state` on 2026-12-27 (UTC), and
item 6 is the release commit's own. The crate's four types, their private fields, their
`#[non_exhaustive]` enums, the speed as `Option<MegabitsPerSecond>` over a `u32`, the two Kani
harnesses and the names ratified on 2026-12-08 (UTC) stay closed. This review reopens none of them.

Reuse: the prior-art table below and the outside review's reading of the comparators it names. The
review did not reread the OpenBSD, FreeBSD or RFC sources.

## The combine question

[Door R](1201-shared-network-driver-pieces/doors.md) (ruled A, 2026-12-08 UTC) ships the link
vocabulary and the PHY pieces as two crates, each in its own repository. That ruling chose two
crates over one crate and over no shared link crate, and names `ieee802_3_miim` only as prior
art. It did not compare this crate with the crates.io comparators below, so it does not settle
the combine question. The verdict of the combine question is that the crate stays
standalone. No comparator is the report alone with `no_std`, no allocator, no dependency, no
register decoding and no stack, carrying any rate a `u32` holds and letting a driver report an
unknown speed or duplex. `embassy-net-driver` and `xarxa-driver` define driver traits whose link
state has no speed or duplex. `ieee802_3_miim` and `eth-mdio-phy` are PHY register crates whose
link state exposes public fields and an enum of named speeds, closed in `ieee802_3_miim` and
non-exhaustive in `eth-mdio-phy`. `smoltcp` has no link state type. None replaces this crate.
[The prior art](#prior-art) gives each difference.

## Finding status

- P1-1, the package ships repository files: Done, [partsfoundry/ethernet_link_state#41](https://github.com/partsfoundry/ethernet_link_state/pull/41), merged at `partsfoundry/ethernet_link_state@474933c97c12efde1e8e87c6fe37567a4e77ca52`.
- P1-2, the public items lack examples: Done, [partsfoundry/ethernet_link_state#41](https://github.com/partsfoundry/ethernet_link_state/pull/41), merged at `partsfoundry/ethernet_link_state@474933c97c12efde1e8e87c6fe37567a4e77ca52`.
- P2-1, `MegabitsPerSecond` has no conversion to or from `u32`: Will not fix: ruled 2027-01-01 ([provisional](https://github.com/nifeos/record/pull/1115#issuecomment-8282345776)); it may follow 0.1.0 as a two-way addition.
- P2-2, `MegabitsPerSecond` has no `Display`: Will not fix: ruled 2027-01-01 ([provisional](https://github.com/nifeos/record/pull/1115#issuecomment-8282345776)); it may follow 0.1.0 as a two-way addition.
- P2-3, the README comparison omits two comparators: Will not fix: ruled 2027-01-01 ([provisional](https://github.com/nifeos/record/pull/1115#issuecomment-8282345776)); it may follow 0.1.0 as a two-way documentation change.
- P2-4, the crate has no optional `defmt` formatting: Will not fix: ruled 2027-01-01 ([provisional](https://github.com/nifeos/record/pull/1115#issuecomment-8282345776)); it may follow 0.1.0 as a two-way addition. Its `defmt` feature name waits for the shared ruling of 2026-11-29 (UTC).

## Open decisions

None for 0.1.0. The names stand ratified, and no later naming rule contradicts one. The feature
name in P2-4 is provisional and waits for the shared ruling of 2026-11-29 (UTC). This review opens
no one-way door: each P1 change is two-way, and each P2 change is a two-way addition or
documentation change that may follow 0.1.0.

## Goal

A stranger who needs to report an Ethernet link state picks this crate over
`embassy-net-driver`, `xarxa-driver`, `ieee802_3_miim`, `eth-mdio-phy` and `smoltcp`. The crate
is the report alone, with no dependency, no register decoding, no stack and no `unsafe` code. It
carries any rate a `u32` can hold, lets a driver leave speed or duplex unknown, keeps `Up`'s
fields private, and proves the round trip and the ordering with two Kani harnesses.

## What the review read and ran

[The appendix](1344-ethernet-link-state-release-review/what-was-checked.md) lists the files,
commands, comparators and the comparison on each axis.
[The guidelines table](1344-ethernet-link-state-release-review/api-guidelines.md) marks all 54
items.

## Prior art

Measured from the crates.io API on 2026-12-27 (UTC). A stranger wants the report an Ethernet driver
gives: whether the link is up, and, when it is up, its speed and duplex. Two Rust driver traits and
one PHY crate answer that report and rank by 90-day downloads; `eth-mdio-phy` sits below 10,000 in
90 days and is measured and read, not ranked. `mdio` implements the management data input/output
bus and is measured and not read. `smoltcp` is a neighbor, since its device interface has no link
state type. No integration crate applies: the crate takes and returns its own value types, owns no
I/O and reads no stream, so `embedded-io` and `embedded-hal` have no intersection with it.

| crate | role | version read | total | 90 days | reverse dependencies | updated |
|---|---|---|---|---|---|---|
| `embassy-net-driver` | ranked 1: driver trait whose `link_state` answers `Down` or `Up` | 0.2.0 | 3,004,481 | 1,134,910 | 19 | 2023-10-18 |
| `xarxa-driver` | ranked 2: driver trait whose `LinkState` is `Down` or `Up` | 0.2.0 | 229,752 | 222,739 | 3 | 2026-12-03 |
| `ieee802_3_miim` | ranked 3: PHY register decoder with `LinkState` speed and duplex | 0.10.0 | 88,177 | 31,077 | 2 | 2026-08-25 |
| `eth-mdio-phy` | measured and read, not ranked: PHY traits with `LinkState` up, speed and duplex | 0.3.0 | 788 | 512 | 3 | 2026-06-09 |
| `mdio` | measured and not read, not ranked: management data input/output bus | 0.1.2 | 32,268 | 1,477 | 2 | 2022-10-01 |
| `smoltcp` | neighbor: TCP/IP stack with no link state type | 0.14.0 | 13,401,117 | 5,010,099 | 163 | 2026-08-17 |

`updated` is the publish date of the version read.

### What `ethernet_link_state` does better

- Than `embassy-net-driver`: this crate is the report alone, with no driver trait, packet token,
  waker or capability list. `embassy-net-driver`'s `LinkState` has `Down` and `Up` alone. This
  crate carries any rate a `u32` holds, reports an unknown speed or duplex as `None`, keeps `Up`'s
  fields private, derives `Debug` and `Hash`, and proves its round trip and ordering with two Kani
  harnesses and falsification patches.
- Than `xarxa-driver`: this crate is the report alone, with no driver trait, buffer type or
  feature. `xarxa-driver`'s `LinkState` has `Down` and `Up` alone. This crate carries any rate,
  reports unknown speed or duplex as `None`, derives `Hash`, and proves its round trip and
  ordering.
- Than `ieee802_3_miim`: this crate is the report alone, with no register decoding, management
  data input/output trait or state machine. It carries any rate, lets the driver report an unknown
  speed or duplex, keeps `Up`'s fields private, has no dependency, and proves its round trip and
  ordering with two Kani harnesses. `ieee802_3_miim`'s `LinkState` holds public fields and its
  `LinkSpeed` is a closed enum of three rates.
- Than `eth-mdio-phy`: this crate is the report alone, with no PHY driver trait or management data
  input/output bus. `eth-mdio-phy`'s `LinkState` holds public `up`, `speed` and `duplex` fields,
  and its `Speed` offers 10 and 100 megabits per second. This crate lets `Link::Down` carry no
  speed or duplex, keeps `Up`'s fields private, carries any rate, and proves its round trip and
  ordering.
- Than `mdio`: `mdio` implements the management data input/output bus, and this crate is the link
  state report with no bus or register access.
- Than `smoltcp`: `smoltcp` is a TCP/IP stack whose device interface has no link state type, and
  this crate is the small report a stack or driver can share.

## The items

Effort is XS (under half a day), S (half a day), M (a day or two) or L (longer). P0 changes a
public item that 0.1.0 would freeze. P1 lands before the first release, and P2 may follow.

### P0: the 0.1.0 interface

None.

### P1: before the first release

#### P1-1. The package ships repository files

Verified by a run (C-METADATA).
The manifest has no `include` list and no `documentation` key. `cargo package --list --allow-dirty`
names 48 files, including `.github/`, `.githooks/`, `.gitignore`, `CODEOWNERS`, `CONTRIBUTING.md`,
`SECURITY.md`, `_typos.toml`, `deny.toml`, `docs/`, `rustfmt.toml` and `Cargo.toml.orig`.
Change: add an `include` list naming `/src/**`, `/falsifications/**`, `/README.md`, `/CHANGELOG.md`,
`/LICENSE-APACHE` and `/LICENSE-MIT`, and add
`documentation = "https://docs.rs/ethernet_link_state"`. Cargo still adds `Cargo.toml.orig`,
`Cargo.lock` and `.cargo_vcs_info.json` to the package. Door: two-way. Effort: XS.

#### P1-2. The public items lack examples

Verified in source (C-EXAMPLE).
The crate page carries two worked examples, and `Up` and `MegabitsPerSecond` carry one each.
`Link`, `Duplex`, `Up::new`, `Up::speed`, `Up::duplex`, `MegabitsPerSecond::new` and
`MegabitsPerSecond::get` have none. `eth-mdio-phy` 0.3.0 gives a quick-start example on its crate
page; `embassy-net-driver` 0.2.0, `xarxa-driver` 0.2.0 and `ieee802_3_miim` 0.10.0 give none on
their link state types. Change: add an `# Examples` section to `Link`, `Duplex` and each of the
five methods, showing construction, matching, unknown speed and duplex, and ordering. Door:
two-way. Effort: S.

### P2: may follow

The P2 items are in [the appendix](1344-ethernet-link-state-release-review/later-items.md). Each is a
two-way addition or documentation change.

## Measured performance

Not run. The interface does not shape performance: each type moves by copy, the constructors and
accessors are `const fn` over a `u32` or two `Option` fields, and no operation allocates, loops,
locks or performs I/O. A driver's register decode lies outside the crate, so there is no operation
on the crate's types to benchmark against the comparators.

## One-way doors

None open. No finding changes a public item of 0.1.0 or renames a public name. P2-1 to P2-4 are
additive changes that may follow 0.1.0.

## Names

The crate, package and repository name `ethernet_link_state` stands ratified on 2026-12-08 (UTC).
`Link` with `Down` and `Up`, `Up` with `new`, `speed` and `duplex`, `MegabitsPerSecond` with `new`
and `get`, and `Duplex` with `Half` and `Full` stand ratified on 2026-12-08 (UTC).
[The names appendix](1201-shared-network-driver-pieces/names.md) lists them, and doors G1 and G2
of [milestone 1201 (the shared network-driver pieces)](1201-shared-network-driver-pieces.md) rule
them. No later naming rule contradicts any of them, and `MegabitsPerSecond` spells its unit out as
[the naming rules](../naming.md#units) require. This review reopens none and adds no public name.

## Evidence for the shared decisions

[The appendix](1344-ethernet-link-state-release-review/shared-decisions.md) gives this crate's
evidence for each shared decision.

## Follow-on

- **Done.** P1-1 and P1-2 in [partsfoundry/ethernet_link_state#41](https://github.com/partsfoundry/ethernet_link_state/pull/41), merged at `partsfoundry/ethernet_link_state@474933c97c12efde1e8e87c6fe37567a4e77ca52`.
- **Recorded.** P2-1 to P2-4 read Will not fix for 0.1.0 provisionally and may follow 0.1.0 as two-way additions and documentation changes.
- **Recorded.** P1-1, P1-2 and P2-1 to P2-4 are two-way; no break needs an architect under
  [the documentation standard](../tenets/documentation-standard.md#a-break-needs-an-architect).
- **Recorded.** [The first-publish appendix](1201-shared-network-driver-pieces/ethernet-link-state-first-publish.md)
  records condition 3 met with this block as its source, and condition 4 met.

## Done when

The review closes when every finding reads Done or Will not fix and `script/review-status`
reports BUILT.

## BUGS

- The review ran no Kani, mutation, fuzz, bare-metal build or hardware check; the crate's `check`
  and `proofs` workflows passed at `af1b093` on 2026-12-27 (UTC).
- The proofs cover only that the report preserves what a driver passes in; decoding stays in the
  driver.
- The review did not reread the OpenBSD, FreeBSD or RFC sources in the crate's prior-art section;
  those rows rest on the crate's docs and milestone 1201's prior-art appendix.
- The crates.io figures move after the measurement date.

## Index row

The release review of `ethernet_link_state` against `embassy-net-driver` 0.2.0, `xarxa-driver`
0.2.0 and `ieee802_3_miim` 0.10.0, with `eth-mdio-phy` 0.3.0, `mdio` 0.1.2 and `smoltcp` 0.14.0
in the table. It finds that the crate stays standalone: the report alone, `no_std` with no
allocator or dependency, any rate a `u32` holds, unknown speed and duplex as `None`, private `Up`
fields, and two Kani harnesses. Two P1 items come before the first release, and four P2 items may
follow; the review opens no one-way door.
