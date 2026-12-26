---
crate: designware_ethernet_quality_of_service
repository: partsfoundry/designware_ethernet_quality_of_service
review: open
names: open
combine: met
soak: open
next: Settle item 16 of milestone 1074 (what an outside maintainer would fix) on a board (partsfoundry/designware_ethernet_quality_of_service#60), and have the crate carry the two ruled names of partsfoundry/designware_ethernet_quality_of_service#91 and judge the soak again at a new pre-release tag
hold_dependency: ../0200-address-kinds-are-types/first-publish.md
---
# First publish

An appendix to [the milestone](../1074-designware-ethernet-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1074-designware-ethernet-outside-review.md) reads PARTIAL.
2. The names stand ratified: open. The ruling of 2026-12-25 04:42 UTC on
[partsfoundry/designware_ethernet_quality_of_service#91](https://github.com/partsfoundry/designware_ethernet_quality_of_service/issues/91#issuecomment-8056193906)
answers the two names that the move onto the link crate added in
[partsfoundry/designware_ethernet_quality_of_service#43](https://github.com/partsfoundry/designware_ethernet_quality_of_service/pull/43).
`motorcomm_physical_layer_device::ApplySpeedError` stays; `link::UnsupportedLink` becomes
`link::UnsupportedLinkError`. Its `link` method becomes `into_inner`, and a variant named
`UnsupportedLink` keeps its name. The condition reads met once the crate carries both names, which
[partsfoundry/designware_ethernet_quality_of_service#92](https://github.com/partsfoundry/designware_ethernet_quality_of_service/pull/92)
builds. [Door G4](../1201-shared-network-driver-pieces/doors.md#g4-what-the-two-drivers-report-and-take)
of milestone 1201 (the shared network-driver pieces) carries the ruled error type. Every other name
has its ruling. The names shared with `e1000e_ethernet` follow its names round, built in [partsfoundry/designware_ethernet_quality_of_service#23](https://github.com/partsfoundry/designware_ethernet_quality_of_service/pull/23). The package takes the name `designware_ethernet_quality_of_service` (decision 0333). The names of [partsfoundry/designware_ethernet_quality_of_service#27](https://github.com/partsfoundry/designware_ethernet_quality_of_service/pull/27) and [partsfoundry/designware_ethernet_quality_of_service#29](https://github.com/partsfoundry/designware_ethernet_quality_of_service/pull/29) have rulings ([1147](../1147-designware-ethernet-release-review.md), D3 and D8). They stand as built except two, which [partsfoundry/designware_ethernet_quality_of_service#37](https://github.com/partsfoundry/designware_ethernet_quality_of_service/pull/37) renames: `layout::RegionLayout` to `layout::DirectMemoryAccessRegionLayout`, and the trait `DirectMemoryAccessRegionBytes` to `SizedDirectMemoryAccessRegion`, with `REGION_BYTES` unchanged.
3. The crate stays standalone, or its combine question has settled: met. [1147](../1147-designware-ethernet-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), reads BUILT. A ruling covers each of its one-way doors D1 to D8, and the crate built every P0 and P1 finding. P2-2 reads Will not fix (provisional, ruled 2026-12-24), recorded on [the ruling comment](https://github.com/partsfoundry/designware_ethernet_quality_of_service/pull/87#issuecomment-8023459980), and P2-5 reads Will not fix (ruled 2026-12-20).
4. The pre-release tag has soaked: open, on 5a and 5c. Judged against `v0.1.0-pre.7`, at `ad35f4df`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. The latest run, [51696678012](https://github.com/partsfoundry/designware_ethernet_quality_of_service/actions/runs/51696678012), passed at `ad35f4df`.
   - 3, a green dry run: met. Release run [51697763534](https://github.com/partsfoundry/designware_ethernet_quality_of_service/actions/runs/51697763534), for `0.1.0-pre.7` at `ad35f4df`, passed its gate and its rehearsal, and made no tag. Run [51698080978](https://github.com/partsfoundry/designware_ethernet_quality_of_service/actions/runs/51698080978) made the tag there and did not publish. The gate needs a green full `mutation` run at the commit, which [51696486870](https://github.com/partsfoundry/designware_ethernet_quality_of_service/actions/runs/51696486870) is.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-12-23`.
   - 5a, nife pinned at the tag: open. Every manifest in nife that names the crate pins it by `rev` at `ad35f4df18ca`, version `0.1.0-pre.7`, and no `[patch]` names it. Those pins are a `rev`, and [the condition](../../../notes/crate-move.md#the-soaks-five-end-conditions) asks for the release tag.
   - 5b, the semver check against the tag: met. `cargo semver-checks --baseline-rev v0.1.0-pre.7 --release-type minor` passes 202 checks against `main` at `ad35f4df`, the tag's own commit, and no check fails.
   - 5c, no proposed break: open. The breaks of [1201](../1201-shared-network-driver-pieces.md) (the shared network-driver pieces) are in the tag: the move onto the link crate ([partsfoundry/designware_ethernet_quality_of_service#43](https://github.com/partsfoundry/designware_ethernet_quality_of_service/pull/43)) and the move onto the PHY crate ([partsfoundry/designware_ethernet_quality_of_service#76](https://github.com/partsfoundry/designware_ethernet_quality_of_service/pull/76) and [partsfoundry/designware_ethernet_quality_of_service#90](https://github.com/partsfoundry/designware_ethernet_quality_of_service/pull/90)). Every one-way door of [1147](../1147-designware-ethernet-release-review.md) has its ruling and its build. P2-2 waits past 0.1.0 as an addition (provisional, ruled 2026-12-24). P2-5 keeps the simulator behind `#[cfg(test)]` for 0.1.0, and a later export is an additive, off-by-default `simulator` feature (ruled 2026-12-20). The ruling recorded under condition 2 renames two public names after the tag, so the crate needs a new pre-release tag and the soak is judged again there. [partsfoundry/designware_ethernet_quality_of_service#92](https://github.com/partsfoundry/designware_ethernet_quality_of_service/pull/92) builds the renames, and it asks whether the two error types also stop deriving `Copy`, a second break.

## What holds the publish

The publish waits for the first releases of three dependencies, each with its own appendix:

- `memory_address_kinds`: [its appendix](../0200-address-kinds-are-types/first-publish.md).
- `ethernet_link_state`: [its appendix](../1201-shared-network-driver-pieces/ethernet-link-state-first-publish.md).
- `ethernet_physical_layer_device`: [its appendix](../1201-shared-network-driver-pieces/ethernet-physical-layer-device-first-publish.md).
