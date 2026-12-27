---
status: BUILT
raised: 2026-12-26
built: 2026-12-27
delivered_by: partsfoundry/ethernet_link_state#34, partsfoundry/ethernet_link_state#35, partsfoundry/ethernet_link_state#36, partsfoundry/ethernet_link_state#37, partsfoundry/ethernet_link_state#38
milestone_dependencies: 1201
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1337. `ethernet_link_state`: what an outside maintainer would fix before its first release

Raised by the outside review of `partsfoundry/ethernet_link_state` at `9b994ac`, the head of its
`main` on 2026-12-22, under
[partsfoundry/ethernet_link_state#25](https://github.com/partsfoundry/ethernet_link_state/issues/25),
as step 11a of [the crate move](../../notes/crate-move.md) (run the outside review). The review
stayed read-only on the crate repository and left it as it found it. Later lanes built items 1 to 5
in the crate repository, and [Finding status](#finding-status) says where each stands. At `9b994ac`,
`check` (run
[51005949249](https://github.com/partsfoundry/ethernet_link_state/actions/runs/51005949249)) and
`proofs` (run
[51005949320](https://github.com/partsfoundry/ethernet_link_state/actions/runs/51005949320)) are
green. `src/lib.rs` and `Cargo.toml` are identical to the tag `v0.1.0-pre.1` at `d608c86`. Since the
tag, `src/tests.rs` only renames loop variables, and the other changes are to repository files: the
template pins, the workflows, the git hooks and the contributor documents.

The baseline is the independent interface review and doors appendix of milestone
[1201](1201-shared-network-driver-pieces.md) (the shared network-driver pieces), not its verdict.
The review reopens none of what that appendix settles. Those are the crate and its names (doors G1
and G2, ruled 2026-12-08 UTC), and `Up`'s private fields and accessors (door E1). They also include
the speed as `Option<MegabitsPerSecond>` over a `u32` with `None` unknown (door E2), and the link
crate standing alone (door R). Under door E2 a virtio driver maps 0x80000000 through 0xffffffff to
`None`. The README contradicted door E2, which was item 1 below.

Reuse: the template `partsfoundry/crate-workflows` at v35 (`17ebcb54a2e5`), its `standalone.py`,
Kani, cargo-mutants, and the crate's own two harnesses and host tests. No new tool.

## Goal

A stranger who finds `ethernet_link_state` can trust every sentence its README states about the
types, the tests and a device's speed mapping, and can build, test and prove the crate from the
README. The repository matches the template scaffold it pins, and its falsification records and
manifest state what the crate claims.

## What was checked, and how

- The review read the crate at `9b994ac`, the head of `main` on 2026-12-22. `check` and `proofs`
  are green there, as is weekly run
  [51016465997](https://github.com/partsfoundry/ethernet_link_state/actions/runs/51016465997).
  Fuzz run [51084795228](https://github.com/partsfoundry/ethernet_link_state/actions/runs/51084795228)
  is green and fuzzed nothing, because the repository has not opted in and has no target. At the tag `v0.1.0-pre.1`, `d608c86`, release dry run
  [48275025356](https://github.com/partsfoundry/ethernet_link_state/actions/runs/48275025356) and
  tag run [48275254311](https://github.com/partsfoundry/ethernet_link_state/actions/runs/48275254311)
  passed, and mutation run
  [48273915602](https://github.com/partsfoundry/ethernet_link_state/actions/runs/48273915602)
  tested 6 mutants: 4 caught, 2 unviable and 0 missed. The later mutation run
  [51964367840](https://github.com/partsfoundry/ethernet_link_state/actions/runs/51964367840) at
  `9b994ac` tested no mutant. It started at 14:55 UTC, and the template defers a scheduled run that
  starts outside 08:00 to 13:00 UTC.
- Clippy with `-D warnings`, `cargo fmt --check` and `cargo doc --no-deps` with `-D warnings` run
  clean. It also builds for `x86_64-unknown-none`, `aarch64-unknown-none-softfloat` and
  `riscv64imac-unknown-none-elf`, the three bare-metal targets in its CI. 8 unit tests and 6
  doctests pass, and `cargo +1.85 test` and `cargo +1.85 build --lib --target x86_64-unknown-none`
  pass.
- Both Kani harnesses pass. The CI proofs run reports `Complete - 2 successfully verified
  harnesses, 0 failures, 2 total` on Kani 0.68.0, and Kani 0.69.0 verifies both on one review
  machine. Both falsification patches apply at their exact lines, and each patch turns its own
  harness red at the assertion its opening names.
- With `publish = false` kept, the template's `standalone.py --manifest-dir . --allow-unpublished`
  passes, and `compared_crates.py check` passes. The template pin is v35
  (`17ebcb54a2e5753b2d88722a54f73d792afe1f85`), the newest release at `9b994ac`; the later releases
  v36 to v38 fall inside the template's 7-day lag grace. The repository's settings match the
  template's `unpublished-crate` profile, and the repository enables GitHub's private
  vulnerability reporting.
- The review read prior art on crates.io on 2026-12-26 (UTC). The crate name `ethernet_link_state`
  is free. `ieee802_3_miim` 0.10.0, `embassy-net-driver` 0.2.0 and `smoltcp` 0.14.0 are still the
  newest versions, the versions the README names. `xarxa-driver` 0.2.0 and `eth-mdio-phy` 0.3.0
  exist, and the prior-art appendix of milestone 1201 (the shared network-driver pieces) already
  weighed them.
- `docs/stranger-test.md` reads `Last run: 2026-12-09`. That belongs to step 12, so it is no
  finding here.

Not run: anything on a board. The crate holds no register access, no pointer and no driver, so no
hardware check applies to it; the review compared the README's virtio speed mapping against the
virtio specification and FreeBSD's `virtio_net.h`, not against a device. Not verified: a driver's
own decode; the proofs say only that the report keeps what the driver put in it.

## Prior art

| where | shape | what a reader coming from it will miss here |
|---|---|---|
| `ieee802_3_miim` 0.10.0 | a PHY register decoder over a `Mdio` trait: `LinkState { speed, duplex }` with public fields and a closed `LinkSpeed` of 10, 100 and 1000 megabits per second | no speed above a gigabit, no unknown speed, no report without a PHY, and no proofs |
| `embassy-net-driver` 0.2.0 | the driver trait of the Embassy network stack: `link_state` answers `Down` or `Up` with no speed and no duplex | no speed, no duplex, no unknown and no proof |
| `smoltcp` 0.14.0 | a network stack whose device interface has no link state type; its physical layer names the medium | no link state report, no speed or duplex of the link, and no proof |

The verdict: the crate is the report alone, with no register decoding and no stack. It carries any
rate a `u32` holds, lets a driver say it does not know the speed or the duplex, keeps `Up`'s fields
private, and proves the round trip and the ordering in two Kani harnesses. `ieee802_3_miim` is the
closest comparable, and it answers a PHY decoder; a decoder could report in these types.
[The measured demand](1201-shared-network-driver-pieces/prior-art.md#measured-demand) in the 1201
appendix is a reading of 2026-12-08. Milestone
[1129](1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against
the best in its space) read this crate in [release review
1344](1344-ethernet-link-state-release-review.md). That review finds that the crate stays
standalone and lists open P1 and P2 findings, and condition 3 of its first-publish appendix stays
open with that block as its source.

## The items

Each item follows [the form of 1321's items](1321-jh7110-audio-output-outside-review.md#the-items),
its effort scale and its doors. The review raised no P0 item. Items 1 to 5 close before 0.1.0,
item 1 first, and item 6 is the release commit's own. They are in
[the appendix](1337-ethernet-link-state-outside-review/before-the-release.md).

## Finding status

- Item 1 (P1), the README's virtio speed mapping: Done, [partsfoundry/ethernet_link_state#38](https://github.com/partsfoundry/ethernet_link_state/pull/38).
- Item 2 (P2), the falsification regions and the `proofs` caller: Done, [partsfoundry/ethernet_link_state#35](https://github.com/partsfoundry/ethernet_link_state/pull/35).
- Item 3 (P2), the template scaffold drift: Done, [partsfoundry/ethernet_link_state#36](https://github.com/partsfoundry/ethernet_link_state/pull/36).
- Item 4 (P2), the category, the `unsafe` lint and a fuzz target: Done, [partsfoundry/ethernet_link_state#37](https://github.com/partsfoundry/ethernet_link_state/pull/37).
- Item 5 (P2), the README's derived-trait test claim: Done, [partsfoundry/ethernet_link_state#34](https://github.com/partsfoundry/ethernet_link_state/pull/34).
- Item 6 (P2), the release commit's own changes: At the release, in the release commit of step 16
  of [the crate move](../../notes/crate-move.md#publication-and-consumption-by-version). It removes
  `publish = false`, adds the `cargo add` line and collapses the pre-release changelog section; the
  crates.io and docs.rs badges belong to step 20.

## Done when

- The review ran at a named commit of `partsfoundry/ethernet_link_state`, and its findings replaced
  the brief in this block, in the sibling form.
- Items 1 to 5 close, or read Will not fix, before 0.1.0, because condition 1 of the first-publish
  appendix holds only when this milestone reads BUILT. Item 6 stands at the release.
- Every finding reads Done, At the move, At the release or Will not fix.
- Condition 1 of the first-publish appendix reads met: items 1 to 5 closed or ruled, and item 6 at
  the release.

## BUGS

- Two driver crates build `Up` from their own registers: `e1000e_ethernet` and
  `designware_ethernet_quality_of_service`. The review ran neither. It compared the virtio mapping
  in the README against the virtio specification and FreeBSD's `virtio_net.h`, not against a device.
- The proofs say only that the report keeps what a driver puts in it; a driver's own decode stays
  outside the crate.
- The crates.io figures in the prior-art appendix are a point reading and will drift.

## Follow-on

- **Done.** Items 1 to 5 are Done in the pull requests the Finding status names; the review raised
  them against the crate at `9b994ac` on 2026-12-26 (UTC). Item 6 is At the release, in the release
  commit of step 16 of [the crate move](../../notes/crate-move.md#publication-and-consumption-by-version).
- **Recorded.** The limit in BUGS above: the review checked no driver's report on a device.

## First publish

Each condition of [the publishing rule](../../notes/first-publish.md), met or open, with its source:
[the first-publish appendix](1201-shared-network-driver-pieces/ethernet-link-state-first-publish.md).

- The release review is [1344](1344-ethernet-link-state-release-review.md), under [milestone 1129
  (the combine review: each crate's interface against the best in its space)](1129-crate-interfaces-best-in-class.md).
  It reads PARTIAL, and its P1 and P2 findings stay open. Condition 3 of the appendix stays open
  with the block as its source.

## Index row

An outside review of `ethernet_link_state` before its first release, with no P0 item. One P1 item:
the README told a virtio driver to map every speed except 0xffffffff to `Some`, where the
specification and door E2 make every value above 0x7fffffff unknown. Four P2 items followed. The
falsification patches carried no `Region:` line, and the repository had drifted from the v35
template scaffold. The manifest lacked the `no-std::no-alloc` category and `unsafe_code = "forbid"`,
and the README said the unit tests cover derived traits beyond what they assert. Item 6 waits for
the release commit. The review changed nothing in the crate repository; milestone 1201's interface
review and doors appendix stay the baseline, and the names stay ratified. Condition 1 reads met,
with items 1 to 5 Done and item 6 at the release.
