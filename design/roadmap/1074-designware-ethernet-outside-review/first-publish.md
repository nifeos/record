---
crate: designware_ethernet_quality_of_service
repository: partsfoundry/designware_ethernet_quality_of_service
review: open
names: met
combine: open
soak: open
next: Land the move onto the PHY crate of milestone 1201 (the shared network-driver pieces)
hold_dependency: ../0200-address-kinds-are-types/first-publish.md
---
# First publish

An appendix to [the milestone](../1074-designware-ethernet-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1074-designware-ethernet-outside-review.md) reads PARTIAL.
2. The names stand ratified: met. The names shared with `e1000e_ethernet` follow its names round, built in [partsfoundry/designware_ethernet_quality_of_service#23](https://github.com/partsfoundry/designware_ethernet_quality_of_service/pull/23), and the package takes the name `designware_ethernet_quality_of_service` (decision 0333). The names of [#27](https://github.com/partsfoundry/designware_ethernet_quality_of_service/pull/27) and [#29](https://github.com/partsfoundry/designware_ethernet_quality_of_service/pull/29) have rulings ([1147](../1147-designware-ethernet-release-review.md), D3 and D8). All stand as built except two, which [#37](https://github.com/partsfoundry/designware_ethernet_quality_of_service/pull/37) renames: `layout::RegionLayout` to `layout::DirectMemoryAccessRegionLayout`, and the trait `DirectMemoryAccessRegionBytes` to `SizedDirectMemoryAccessRegion`, with `REGION_BYTES` unchanged.
3. The crate stays standalone, or its combine question has settled: open. [1147](../1147-designware-ethernet-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), is PARTIAL.
4. The pre-release tag has soaked: open, on 5c. Judged against `v0.1.0-pre.4`, at `d45568e3` ([release run 47144824592](https://github.com/partsfoundry/designware_ethernet_quality_of_service/actions/runs/47144824592), which tagged and did not publish). The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. The latest run, [47150448939](https://github.com/partsfoundry/designware_ethernet_quality_of_service/actions/runs/47150448939), passed at `d45568e3`.
   - 3, a green dry run: met. Release run [47144606743](https://github.com/partsfoundry/designware_ethernet_quality_of_service/actions/runs/47144606743) at `d45568e3` passed its gate and its rehearsal, and made no tag. The gate needs a green full `mutation` run at the commit, which [47142857638](https://github.com/partsfoundry/designware_ethernet_quality_of_service/actions/runs/47142857638) is. The rehearsal builds with `memory_address_kinds` from its git commit; that crate has no crates.io release, and the publish waits for one.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-11-19`.
   - 5a, nife pinned at the tag: met. [nifeos/nife#4484](https://github.com/nifeos/nife/pull/4484) (merge `5408f634`) pins every nifeos/nife manifest at the tag's commit.
   - 5b, the semver check against the tag: met. `cargo semver-checks` 0.51.0 with `--baseline-rev v0.1.0-pre.4` and `--release-type minor`, run at `d45568e3`, the tag's commit, passes 202 checks, no semver update required.
   - 5c, no proposed break: open. [1201](../1201-shared-network-driver-pieces.md) (the shared network-driver pieces), whose doors the architect has ruled, has the crate delete its own `ManagementDataIo`, clause 22 registers and link decode, and take them from shared crates. `mac_configuration` and `start` take the shared `Up` and refuse a link the MAC cannot run with `UnsupportedLink`, and the crate's own `Link` and `LinkSpeed` leave its interface. The shared link crate is `partsfoundry/ethernet_link_state`. The move onto the link crate landed on 2026-12-09 (UTC) in [partsfoundry/designware_ethernet_quality_of_service#43](https://github.com/partsfoundry/designware_ethernet_quality_of_service/pull/43). The PHY crate of 1201 is partsfoundry/ethernet_physical_layer_device, whose crate is partsfoundry/ethernet_physical_layer_device#2 and whose move is partsfoundry/designware_ethernet_quality_of_service#66. Nothing else proposes a break: every one-way door of [1147](../1147-designware-ethernet-release-review.md) has its ruling and its build. P2-2 and P2-5 carry provisional rulings: P2-2 waits past 0.1.0 as an addition, and P2-5 keeps the simulator private for 0.1.0. The commits after the tag also change the interface: the move onto the link crate removes `Link` and `LinkSpeed`, so partsfoundry/designware_ethernet_quality_of_service#58 judges the soak again at a new tag. They change the link decode too, which reads the gigabit registers only on a device that reports them ([#42](https://github.com/partsfoundry/designware_ethernet_quality_of_service/pull/42)).

## What holds the publish

The rehearsal builds with `memory_address_kinds` from its git commit, and that crate has no crates.io release, so the publish waits for one; [its appendix](../0200-address-kinds-are-types/first-publish.md) says what that waits for.
