---
status: BUILT
raised: 2026-12-27
built: 2026-12-27
delivered_by: partsfoundry/ethernet_physical_layer_device#26
milestone_dependencies: 1129, 1201
decision_dependencies: 329
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1346. `ethernet_physical_layer_device`: the release review's findings

*(The number and the slug are provisional.)*

The release review of `partsfoundry/ethernet_physical_layer_device` at commit `61760cbdb412eda42d570668ab53b6d81e4ba0ac`, version `0.1.0-pre.1`, sits under milestone 1129 (the combine review: each crate's interface against the best in its space). [The block](1129-crate-interfaces-best-in-class.md) sets its form. The crate moved to partsfoundry after 1129 measured its scope and joins at its move. The baseline is milestone 1201 (the shared network-driver pieces), its independent interface review and [doors appendix](1201-shared-network-driver-pieces/doors.md), not its verdict.

The package stays closed. So do the crate and link crate names (door G1), the link vocabulary (doors E and G2), the checked address and register types (door H and G5b group 2), and the typed register interface (door G5a). The interface shape and build requirements of door G5b and the interface review also stay closed, as do the nine functions, the 14 register constants, and the Kani harness with its falsification patch. The review reopens no ratified name and sends the maintainer's provisional register names to the names round.

Reuse: the prior-art table, the baseline 1201's [prior-art appendix](1201-shared-network-driver-pieces/prior-art.md), the crate's own Kani harness and falsification patch, and `docs/stranger-test-runs/2026-12-26.md`.

## The combine question

The verdict of the combine question is that the crate stays standalone. Only this crate ships the sealed `RegisterValue` trait and the `WritableRegisterValue` marker, and its `ManagementDataIo` bus is fallible with a clause 45 access window and a reentrancy contract. Its OpenBSD `ukphy_status` decode returns `ethernet_link_state::Link` with an unknown speed and duplex, tests isolation, gates gigabit on register 15, and follows the 1000BASE-X-only rule. It never panics on the reserved speed bits, and its clause 45 window writes 0 to register 13 at the end. It has one dependency, against `ieee802_3_miim`'s two, and one Kani proof with a falsification patch.

`ieee802_3_miim` 0.10.0 depends on `bitbybit` and `arbitrary-int`, gives infallible bus reads returning a bare `u16` and writes returning nothing, and lets a caller write any register. Its three-rate `LinkSpeed` has no unknown, and `get_link_config` panics when autonegotiation is off and both speed bits are set. It reads status once, ignores isolation and register 15, gates gigabit on the partner next-page bit, and ends MMD access at the data read. It has no 1000BASE-X-only rule and no Kani proof. Its `PhyIdent::oui` combines its halves with `&` where it needs `|`, so `PhyIdent::new(0x4f51, 0xe91b).oui()` prints `0x0`. Its `non_gigabit_link_state` sets `local_10_hd` from `_10base_t_fd()`. `mdio` 0.1.2 has only raw MDIO and MIIM traits over `u8` addresses masked to five bits, and a `bitbang` adapter over `embedded-hal` 0.2. `eth-mdio-phy` 0.3.0 has a driver trait with raw `u8` addresses, flat bit constants, public `LinkState` fields, a `PhyError<E>` with `Debug` only, and 10 and 100 Mbit/s speeds. `ethernet_link_state` 0.1.0-pre.1 is this crate's companion vocabulary and is not on crates.io. `xarxa-driver` 0.2.0, `embassy-net-driver` 0.2.0 and `smoltcp` 0.14.0 are stack neighbors. None replaces this crate; [the prior art](#prior-art) gives each difference.

## Finding status

- P1-1, the package ships repository files and the manifest lacks its documentation link: Done, partsfoundry/ethernet_physical_layer_device#26.
- P1-2, the crate page and public items lack examples: Done, partsfoundry/ethernet_physical_layer_device#26.
- P2-1, the crate does not re-export `ethernet_link_state`: Will not fix (ruled 2026-12-27), provisional: an addition after 0.1.0.
- P2-2, the decode cannot be called on registers a caller already read: Will not fix (ruled 2026-12-27), provisional: an addition after 0.1.0.
- P2-3, no soft reset, PHY probe or autonegotiation advertisement helper: Will not fix (ruled 2026-12-27), provisional: an addition after 0.1.0.
- P2-4, a 0.x dependency appears in the public interface: Will not fix (ruled 2026-12-27), provisional: the 1.0 rule holds it until 1.0.
- P2-5, the crate has no optional `defmt` formatting: Will not fix (ruled 2026-12-27), provisional: an addition after 0.1.0.
- P2-6, the register values and `PhysicalLayerDeviceId` have no integer conversion: Will not fix (ruled 2026-12-27), provisional: an addition after 0.1.0.

## Open decisions

None; the review opens no one-way door. The `defmt` feature name in P2-5 is provisional and waits for the shared ruling of 2026-11-29 (UTC).

## Goal

A stranger with a clause 22 PHY picks this crate over `ieee802_3_miim`, `mdio` and `eth-mdio-phy`. It types every address and register value, keeps register fields private behind const accessors, and reads and writes through a fallible bus trait with a clause 45 access window. It decodes a link from the registers with a Kani proof and ships no `unsafe`, no allocator and no third-party dependency.

## What the review read and ran

[The appendix](1346-ethernet-physical-layer-device-release-review/what-was-checked.md) points to the files, commands, comparators and the comparison on each axis. [The guidelines table](1346-ethernet-physical-layer-device-release-review/api-guidelines.md) gives the 54 items.

## Prior art

Measured from the crates.io API on 2026-12-27 (UTC). A stranger wants the registers and link decode of an Ethernet PHY on a bare-metal target. One Rust comparator draws 10,000 downloads in 90 days; the review measured and read `mdio` and `eth-mdio-phy`, and they do not rank. `ethernet_link_state` is not on crates.io, where the API answers 404, and the review read it at its git tag.

| crate | role | version read | total | 90 days | reverse dependencies | updated |
|---|---|---|---|---|---|---|
| `ieee802_3_miim` | ranked 1: clause 22 register bitfields and MIIM and MDIO traits | 0.10.0 | 88,177 | 31,077 | 2 | 2026-08-25 |
| `mdio` | measured and read, not ranked: raw MDIO and MIIM traits | 0.1.2 | 32,268 | 1,477 | 2 | 2022-10-01 |
| `eth-mdio-phy` | measured and read, not ranked: MDIO bus and PHY driver traits with clause 22 helpers | 0.3.0 | 788 | 512 | 3 | 2026-06-09 |
| `xarxa-driver` | neighbor: a network device trait for a stack | 0.2.0 | 229,752 | 222,739 | 3 | 2026-12-03 |
| `embassy-net-driver` | neighbor: the device trait for `embassy-net` | 0.2.0 | 3,004,481 | 1,134,910 | 19 | 2023-10-18 |
| `smoltcp` | neighbor: a TCP/IP stack with its own device traits | 0.14.0 | 13,401,117 | 5,010,099 | 163 | 2026-08-17 |
| `ethernet_link_state` | companion: the link vocabulary the decode returns, this crate's dependency | 0.1.0-pre.1 (tag `v0.1.0-pre.1`) | not on crates.io | | | |

`updated` is the publish date of the version read.

### What `ethernet_physical_layer_device` does better

- Than `ieee802_3_miim`: a fallible bus trait that returns the error of a failed access, and the `WritableRegisterValue` split that keeps writes off read-only registers. It knows an unknown speed and duplex. Its decode keeps the second status read, tests isolation, gates gigabit on register 15, returns 1000 Mbit/s with no duplex for a 1000BASE-X-only device, and never panics on reserved speed bits. Its clause 45 window writes 0 to register 13 at the end. It has no `bitbybit` or `arbitrary-int`, and it adds a Kani proof with a falsification patch. `ieee802_3_miim` combines the two halves of `PhyIdent::oui` with `&` where it needs `|`, so `PhyIdent::new(0x4f51, 0xe91b).oui()` prints `0x0`, and its `non_gigabit_link_state` sets `local_10_hd` from `_10base_t_fd()`.
- Than `mdio`: it has typed registers and addresses, a clause 45 access window and a link decode, where `mdio` stops at raw control bits and five-bit masking.
- Than `eth-mdio-phy`: it uses an MIT or Apache-2.0 license with a BSD-2-Clause notice, where `eth-mdio-phy` uses `GPL-2.0-or-later OR Apache-2.0`. It types register values and addresses where `eth-mdio-phy` uses flat bit constants and raw `u8` addresses. It has no per-chip `PhyDriver` trait and adds a link decode with a Kani proof. `eth-mdio-phy` has public `LinkState` fields, 10 and 100 Mbit/s only, and a `PhyError` with `Debug` only.
- Than all three: it adds one Kani proof with a falsification patch over the decode.

## The items

Effort is XS (under half a day), S (half a day), M (a day or two) or L (longer). P1 lands before the first release, and P2 may follow.

### P1: before the first release

#### P1-1. The package ships repository files and the manifest lacks its documentation link

Verified by a run (C-METADATA).
`cargo package --list --allow-dirty` names 54 files, including `.cargo/`, `.githooks/`, `.github/`, `.gitignore`, `Cargo.toml.orig`, `CODEOWNERS`, `CONTRIBUTING.md`, `SECURITY.md`, `_typos.toml`, `deny.toml`, `docs/`, `rustfmt.toml` and `Cargo.lock`. `Cargo.toml` has no `include` list and no `documentation` key. Commit `d36cb0d` removed the key, because docs.rs has no page before the first publish, as the stranger run's finding 5 records. The `documentation` key goes with [step 16 of the crate-move runbook](../../notes/crate-move.md#publication-and-consumption-by-version). Cargo still adds `Cargo.toml.orig`, `Cargo.lock` and `.cargo_vcs_info.json`. Other partsfoundry crates name `documentation = "https://docs.rs/<name>"` and an `include` list. Change: add an `include` list naming `/src/**`, `/falsifications/**`, `/README.md`, `/CHANGELOG.md`, `/LICENSE-APACHE` and `/LICENSE-MIT`. The `include` list closes the finding. Door: two-way. Effort: XS.

#### P1-2. The crate page and public items lack examples

Verified in source (C-CRATE-DOC, C-EXAMPLE, C-QUESTION-MARK, C-LINK).
The crate page in `src/lib.rs` carries only the intro and the BSD notice. The README's three Rust examples run as doctests through `ReadmeExamples` under `#[cfg(doctest)]` and do not appear on the crate page. No public item carries an `# Examples` section. The README examples call `unwrap` on `PhysicalLayerDeviceBusAddress::new(0)`. No doc comment links a register constant or the README, and `read_link` names `Link::Down` twice without a link. `eth-mdio-phy` 0.3.0 puts a quick-start example on its crate page, and `ieee802_3_miim` 0.10.0 includes its README on its crate page. Change: put a worked example and the README's BUGS on the crate page, for example include the README as `ieee802_3_miim` does. Add `# Examples` to `ManagementDataIo` and its four methods, `read_through_access_window`, `write_through_access_window`, `read_register`, `write_register`, `modify_register`, `physical_layer_device_id`, `is_link_up`, `restart_autonegotiation` and `read_link`. Add one example to the four address constructors and one to each register type. Link the register constants and `Link::Down` where the docs name them. Use `?` in examples that return `Result` and avoid `unwrap` on the checked constructors. Door: two-way. Effort: S.

### P2: may follow

The P2 items are in [the appendix](1346-ethernet-physical-layer-device-release-review/later-items.md). Each is two-way, and all but P2-4 are additions.

### Measured performance

Not run: the interface does not shape performance. The accessors and the decode are constant arithmetic. The nine functions add only the caller's bus calls, whose time the bus sets. The review marks no measurement and estimates none.

## One-way doors

None open. No finding changes a public item of 0.1.0 or renames a public name. P2-1 to P2-3, P2-5 and P2-6 are additive and may follow 0.1.0; P2-4 is two-way until the 1.0 rule applies. `TestMode` and `SpeedSelection` stay exhaustive because the standard settles each field and a reserved value reads as `None`; `Role` and `PortType` name both values of a one-bit field. The names P2-2 and P2-3 add stay provisional for the names round.

## Names

The crate and package name `ethernet_physical_layer_device` stands ratified on 2026-12-08 (UTC) (door G1). The names ruled in [the 1201 names appendix](1201-shared-network-driver-pieces/names.md) stand, apart from the register names it leaves provisional. Those are the register types and their accessors, four of the five register enums, the aliases and uses of `Role` (whose name and variants door G5b group 3b ruled), `PhysicalLayerDeviceId` and its accessors, and `AUTONEGOTIATION_EXPANSION_REGISTER`. The review finds that no naming rule in force contradicts any of them and recommends keeping every spelling as built. They remain provisional for the names round. [The appendix](1346-ethernet-physical-layer-device-release-review/provisional-names.md) lists them and the names the P2 items add.

## Evidence for the shared decisions

[The appendix](1346-ethernet-physical-layer-device-release-review/shared-decisions.md) gives this crate's evidence for each shared decision.

## Follow-on

- **Done.** P1-1 and P1-2, which land before the first release, in partsfoundry/ethernet_physical_layer_device#26.
- **Recorded.** The P2 items wait past 0.1.0: P2-1 to P2-3, P2-5 and P2-6 are additions, and P2-4 is held by the 1.0 rule.
- **Recorded.** The names round rules the provisional register names under condition 2 of [the first-publish appendix](1201-shared-network-driver-pieces/ethernet-physical-layer-device-first-publish.md).
- **Recorded.** The `documentation` key, which the pull request of step 16 adds (`notes/crate-move.md`), since docs.rs has no page before the first publish.
- **Recorded.** P1-1, P1-2 and P2-1 to P2-6 are two-way changes. No break needs an architect under [the documentation standard](../tenets/documentation-standard.md#a-break-needs-an-architect).
- **Recorded.** [The first-publish appendix](1201-shared-network-driver-pieces/ethernet-physical-layer-device-first-publish.md) records condition 3 met with this block as its source, and 5c met.

## Done when

P1-1 and P1-2 read Done or Will not fix, and `script/review-status` lists BUILT. The names round rules the provisional register names under condition 2 of [the first-publish appendix](1201-shared-network-driver-pieces/ethernet-physical-layer-device-first-publish.md).

## BUGS

- The review ran no mutation testing, fuzzing or hardware run. CI mutates the changed lines of each pull request, and CI deferred the one scheduled whole-crate run at this commit. The crate has no fuzz target, and the 2026-12-26 stranger run used no hardware.
- The review ran no benchmark, because the interface does not shape performance.
- The crates.io figures move after the measurement date.
- The comparison with OpenBSD's `ukphy_status` and the BSD drivers rests on the crate README and baseline 1201, and this review did not re-read them.

## Index row

The release review of `ethernet_physical_layer_device` against `ieee802_3_miim` 0.10.0, with `mdio` 0.1.2, `eth-mdio-phy` 0.3.0, `xarxa-driver` 0.2.0, `embassy-net-driver` 0.2.0, `smoltcp` 0.14.0 and `ethernet_link_state` in the table. It finds that the crate stays standalone for the combination above. Two P1 items come before the first release, and six P2 items may follow. The review opens no one-way door.
