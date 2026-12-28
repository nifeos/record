---
status: BUILT
raised: 2026-12-27
built: 2026-12-27
delivered_by: partsfoundry/ethernet_physical_layer_device#25, partsfoundry/ethernet_physical_layer_device#26, partsfoundry/ethernet_physical_layer_device#29
milestone_dependencies: 1201
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1347. `ethernet_physical_layer_device`: what an outside maintainer would fix before its first release

Raised by the outside review of `partsfoundry/ethernet_physical_layer_device` at `2925135`, the
head of its `main` on 2026-12-27, under
[partsfoundry/ethernet_physical_layer_device#20](https://github.com/partsfoundry/ethernet_physical_layer_device/issues/20),
as step 11a of [the crate move](../../notes/crate-move.md) (run the outside review). The review
stayed read-only on the crate repository and left it as it found it. Later lanes built items 1 to 5
in the crate repository, and [Finding status](#finding-status) says where each stands. At `2925135`,
`check` (run
[52106065231](https://github.com/partsfoundry/ethernet_physical_layer_device/actions/runs/52106065231))
and `proofs` (run
[52106065224](https://github.com/partsfoundry/ethernet_physical_layer_device/actions/runs/52106065224))
are green. The source and `Cargo.toml` match `61760cb`, the previous head of `main`; the only change
at `2925135` is `.github/repository-settings.toml`, added by
partsfoundry/ethernet_physical_layer_device#23.

The baseline for this review is milestone [1201](1201-shared-network-driver-pieces.md) (the shared
network-driver pieces) with its independent interface review and doors appendix, not its verdict.
The review reopens none of what that appendix settles. Those are the crate and link crate names
(door G1, ruled 2026-12-08 UTC), the two-crate split (door R), and the link vocabulary (doors E
and G2). They also include the address and register types (door H and door G5b group 2), and the
typed register interface (door G5a), with the interface shape and build requirements (door G5b
group 1 and the interface review). The nine functions, the 14 register constants, and the Kani
harness with its falsification patch also stay. The register names left provisional in
[the names appendix](1201-shared-network-driver-pieces/names.md) stay provisional for the names
round, and the review proposes no rename.

Reuse: the template `partsfoundry/crate-workflows` at v35 (`17ebcb54a2e5`) and v39
(`f57aa19f78f2`), its `standalone.py` and `shared_copies.py`, its `script/check-settings` and
`script/apply-settings`, Kani, cargo-mutants, and the crate's own harness and host tests. No new
tool.

## Goal

A stranger who finds `ethernet_physical_layer_device` can build, test and prove the crate from its
README, read its API through `cargo doc` or docs.rs, and trust what its pages, files and workflows
say about the package and its template pin. The repository matches the template scaffold it pins,
the weekly settings drift is green, and the manifest states what the crate is and what it ships.

## What was checked, and how

- The review read the crate at `2925135`, the head of `main` on 2026-12-27. `check` run
  [52106065231](https://github.com/partsfoundry/ethernet_physical_layer_device/actions/runs/52106065231)
  and `proofs` run
  [52106065224](https://github.com/partsfoundry/ethernet_physical_layer_device/actions/runs/52106065224)
  are green there; `check` run
  [51963023978](https://github.com/partsfoundry/ethernet_physical_layer_device/actions/runs/51963023978)
  and `proofs` run
  [51963023965](https://github.com/partsfoundry/ethernet_physical_layer_device/actions/runs/51963023965)
  are green at `61760cb`. Weekly run
  [52105712427](https://github.com/partsfoundry/ethernet_physical_layer_device/actions/runs/52105712427)
  at `61760cb` failed `settings-drift` with `unclassified` and opened
  [partsfoundry/ethernet_physical_layer_device#24](https://github.com/partsfoundry/ethernet_physical_layer_device/issues/24),
  which has since closed; no weekly run had run at `2925135` when the review read it. The
  repository has no fuzz target and no `fuzz` workflow run.
- Mutation run
  [52105716279](https://github.com/partsfoundry/ethernet_physical_layer_device/actions/runs/52105716279),
  dispatched at `61760cb`, tested 599 mutants: 526 caught, 73 unviable and 0 missed. The scheduled
  mutation run
  [51967421131](https://github.com/partsfoundry/ethernet_physical_layer_device/actions/runs/51967421131)
  at `61760cb` on 2026-12-26 recorded `deferred` and tested no mutant. It started at 15:21 UTC, and
  the template defers a scheduled run that starts outside 08:00 to 13:00 UTC.
- Release dry run
  [51951060764](https://github.com/partsfoundry/ethernet_physical_layer_device/actions/runs/51951060764)
  failed at `12386cc` on 2026-12-26 because `docs/stranger-test.md` then read `Last run: none`.
  The stranger run recorded on `main` now reads `Last run: 2026-12-26`, and no release dry run has
  run since; that belongs to the soak, so it is no finding here.
- On the source and manifest that are identical at `61760cb` and `2925135`, clippy with
  `-D warnings`, `cargo fmt --check` and `cargo doc --no-deps` with `-D warnings` run clean.
  `cargo deny`, `cargo machete` and `typos` are clean. 46 unit tests and 3 doctests pass, and
  `cargo +1.88 test` and `cargo +1.88 build --lib --target x86_64-unknown-none` pass. The three
  bare-metal targets in CI, `aarch64-unknown-none-softfloat`, `riscv64imac-unknown-none-elf` and
  `x86_64-unknown-none`, build.
- The one Kani harness passes: `Complete - 1 successfully verified harnesses, 0 failures, 1 total`.
  The falsification patch applies at its exact lines, its `Region:` digest matches
  `51ddfb3e8cd42009e7f94e5ea4fb59970956468b5d70abc1d763172e9faa4703`, and the patched harness
  fails `1 of 91` at `an up link is not isolated`.
- With `publish = false` kept, `standalone.py --manifest-dir . --allow-unpublished` passes, and
  `compared_crates.py check` passes. The template pin is v35 (`17ebcb54a2e5`), and v36 to v39 fall
  inside the template's 7-day lag grace. The repository's settings do not match the template's
  `unpublished-crate` profile, the pin cannot read `.github/repository-settings.toml`, and the
  scaffold files do not match one template release; those are items 3 and 4 below. The repository
  enables GitHub's private vulnerability reporting, and the review found no possible vulnerability.
- The review read prior art on crates.io on 2026-12-27 (UTC). The crate name
  `ethernet_physical_layer_device` is free, and so is `ethernet_link_state`.
  `ieee802_3_miim` 0.10.0, `mdio` 0.1.2, `eth-mdio-phy` 0.3.0, `xarxa-driver` 0.2.0,
  `embassy-net-driver` 0.2.0 and `smoltcp` 0.14.0 are the newest versions, and the README names
  `ieee802_3_miim` 0.10.0 in its comparison.

Not run: anything on a board. The crate holds no register access, no pointer and no driver, so no
hardware check applies to it; the review compared the register bit definitions against BSD `mii.h`
and the OUI formula against NetBSD's `mii_oui`, not against a device. The clause 45 access window
and the bus contract are tested on a memory bus alone. Not verified: the order and number of the
bus reads in `read_link`, the access window sequence, and the accessors the decode does not call;
the Kani proof covers the decode only. Performance: not measured, for the reason [the release
review](1346-ethernet-physical-layer-device-release-review.md#measured-performance) gives.

## Prior art

| where | shape | what a reader coming from it will miss here |
|---|---|---|
| `ieee802_3_miim` 0.10.0, 88,177 downloads and 31,077 in 90 days, updated 2026-08-25 | clause 22 register bitfields and an infallible MIIM/MDIO trait returning a bare `u16`, with a three-rate `LinkSpeed` and two dependencies | no fallible bus, no unknown speed or duplex, no isolation or register 15 rules and no 1000BASE-X-only rule, no clause 45 window that clears register 13, and no Kani proof; its `PhyIdent::oui` combines its halves with `&` where it needs `\|` |
| `mdio` 0.1.2, 32,268 downloads and 1,477 in 90 days, updated 2022-10-01 | raw MDIO and MIIM traits over `u8` addresses masked to five bits, and a `bitbang` adapter over `embedded-hal` 0.2 | no typed register or address values, no clause 45 access window, no link decode and no proof |
| `eth-mdio-phy` 0.3.0, 788 downloads and 512 in 90 days, updated 2026-06-09 | a PHY driver trait with raw `u8` addresses, flat bit constants, public `LinkState` fields and 10 or 100 Mbit/s speeds | no clause 45 register, no typed values, no unknown speed or duplex, no 1000BASE-X decode and no proof |
| `xarxa-driver` 0.2.0, `embassy-net-driver` 0.2.0 and `smoltcp` 0.14.0 | network device and stack traits that answer a link state or drive frames | no PHY register decode and no proof |

The verdict: the crate is the only one of these that joins a fallible bus, which `mdio` and
`eth-mdio-phy` also have, to typed addresses and register values and a clause 45 access window
through registers 13 and 14. It adds a decode with unknown speed and duplex and a Kani proof with
a falsification patch. `ieee802_3_miim` is the closest
comparable, and its bus cannot report an error and its decode has the gaps named above. The other
two register crates stop before a decode.
[The measured demand](1201-shared-network-driver-pieces/prior-art.md#measured-demand) in the 1201
appendix is a reading of 2026-12-08.

## The items

Each item follows [the form of 1321's items](1321-jh7110-audio-output-outside-review.md#the-items),
its effort scale and its doors. The review raised no P0 item. Items 1 to 5 close before 0.1.0,
item 1 first, and item 6 is the release commit's own. They are in
[the appendix](1347-ethernet-physical-layer-device-outside-review/before-the-release.md).

## Finding status

- Item 1 (P1), the package ships repository files and lacks its documentation link: Done, partsfoundry/ethernet_physical_layer_device#26.
- Item 2 (P1), the crate page and public items lack examples: Done, partsfoundry/ethernet_physical_layer_device#26.
- Item 3 (P2), the template pin cannot read the settings file and the weekly run is red: Done, partsfoundry/ethernet_physical_layer_device#25, partsfoundry/ethernet_physical_layer_device#27 and weekly run [52162515873](https://github.com/partsfoundry/ethernet_physical_layer_device/actions/runs/52162515873) closing partsfoundry/ethernet_physical_layer_device#24.
- Item 4 (P2), the scaffold files do not match one template release: Done, partsfoundry/ethernet_physical_layer_device#25.
- Item 5 (P2), the category, the `unsafe` lint and a fuzz target: Done, partsfoundry/ethernet_physical_layer_device#28.
- Item 6 (P2), the release commit's own changes: At the release. That commit, at step 16 of
  [the crate move](../../notes/crate-move.md#publication-and-consumption-by-version), removes
  `publish = false` and `allow-unpublished: true`, adds the `cargo add` line, collapses the
  pre-release changelog section, and this review places the `documentation` key there too; the
  crates.io and docs.rs badges belong to step 20.

## Done when

Items 1 to 5 read Done, item 6 reads At the release, and `script/review-status` lists BUILT. The provisional register names wait for the names round under condition 2 of [the first-publish appendix](1201-shared-network-driver-pieces/ethernet-physical-layer-device-first-publish.md).

## BUGS

- The review ran no code on hardware. The crate holds no register access, no pointer and no driver,
  so the review compared the register fields with BSD `mii.h` and the OUI formula with NetBSD's
  `mii_oui`, not against a device. The clause 45 window and the bus contract stay on a memory bus.
- The Kani proof covers the decode alone, not the reads in `read_link`, the access window or the
  accessors it does not call.
- The crates.io figures in the prior-art table are a point reading and will drift.

## Follow-on

- **Done.** Items 1 to 5 are Done in the crate pull requests and issues the Finding status names; the
  review raised them against the crate at `2925135` on 2026-12-27 (UTC). Item 6 is At the release, in
  the release commit of step 16 of [the crate move](../../notes/crate-move.md#publication-and-consumption-by-version).
- **Recorded.** The limit in BUGS above: the review checked no device, and the proof covers the
  decode alone.

## First publish

Each condition of [the publishing rule](../../notes/first-publish.md), met or open, with its source:
[the first-publish appendix](1201-shared-network-driver-pieces/ethernet-physical-layer-device-first-publish.md).

## Index row

An outside review of `ethernet_physical_layer_device` before its first release, with no P0 item.
Two P1 items: the package ships repository files and lacks its documentation link, and the crate
page and public items lack examples. Three P2 items follow: the v35 template pin cannot read the
repository settings file and the weekly run is red, the scaffold files do not match one template
release, and the manifest lacks the `no-std::no-alloc` category and `unsafe_code = "forbid"`. The
repository also has no fuzz target. Item 6 waits for the release commit. The review changed
nothing in the crate repository. The interface review and doors appendix of milestone 1201 (the
shared network-driver pieces) stay the baseline, the register names stay provisional, and condition
1 reads met, with items 1 to 5 Done and item 6 at the release.
