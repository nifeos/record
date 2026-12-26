---
crate: designware_ethernet_quality_of_service
repository: partsfoundry/designware_ethernet_quality_of_service
review: open
names: met
combine: met
soak: open
next: Settle item 16 of milestone 1074 (what an outside maintainer would fix) on a board (partsfoundry/designware_ethernet_quality_of_service#60), and judge the soak again at the release tag that partsfoundry/designware_ethernet_quality_of_service#94 makes, once nife pins it
hold_dependency: ../0200-address-kinds-are-types/first-publish.md
---
# First publish

An appendix to [the milestone](../1074-designware-ethernet-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1074-designware-ethernet-outside-review.md) reads PARTIAL.
2. The names stand ratified: met. The ruling of 2026-12-25 04:42 UTC on
[partsfoundry/designware_ethernet_quality_of_service#91](https://github.com/partsfoundry/designware_ethernet_quality_of_service/issues/91#issuecomment-8056193906)
answers the two names that the move onto the link crate added in
[partsfoundry/designware_ethernet_quality_of_service#43](https://github.com/partsfoundry/designware_ethernet_quality_of_service/pull/43).
`motorcomm_physical_layer_device::ApplySpeedError` stays; `link::UnsupportedLink` becomes
`link::UnsupportedLinkError`. Its `link` method becomes `into_inner`, and a variant named
`UnsupportedLink` keeps its name. A [second ruling](https://github.com/partsfoundry/designware_ethernet_quality_of_service/pull/92#issuecomment-8073571069)
has neither error type derive `Copy`. The crate at `v0.1.0-pre.8` carries both names and the
dropped `Copy`, built in
[partsfoundry/designware_ethernet_quality_of_service#92](https://github.com/partsfoundry/designware_ethernet_quality_of_service/pull/92).
[Door G4](../1201-shared-network-driver-pieces/doors.md#g4-what-the-two-drivers-report-and-take)
of milestone 1201 (the shared network-driver pieces) carries the ruled error type. Every other name
has its ruling. The names shared with `e1000e_ethernet` follow its names round, built in [partsfoundry/designware_ethernet_quality_of_service#23](https://github.com/partsfoundry/designware_ethernet_quality_of_service/pull/23). The package takes the name `designware_ethernet_quality_of_service` (decision 0333). The names of [partsfoundry/designware_ethernet_quality_of_service#27](https://github.com/partsfoundry/designware_ethernet_quality_of_service/pull/27) and [partsfoundry/designware_ethernet_quality_of_service#29](https://github.com/partsfoundry/designware_ethernet_quality_of_service/pull/29) have rulings ([1147](../1147-designware-ethernet-release-review.md), D3 and D8). They stand as built except two, which [partsfoundry/designware_ethernet_quality_of_service#37](https://github.com/partsfoundry/designware_ethernet_quality_of_service/pull/37) renames: `layout::RegionLayout` to `layout::DirectMemoryAccessRegionLayout`, and the trait `DirectMemoryAccessRegionBytes` to `SizedDirectMemoryAccessRegion`, with `REGION_BYTES` unchanged.
3. The crate stays standalone, or its combine question has settled: met. [1147](../1147-designware-ethernet-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), reads BUILT. A ruling covers each of its one-way doors D1 to D8, and the crate built every P0 and P1 finding. P2-2 reads Will not fix (provisional, ruled 2026-12-24), recorded on [the ruling comment](https://github.com/partsfoundry/designware_ethernet_quality_of_service/pull/87#issuecomment-8023459980), and P2-5 reads Will not fix (ruled 2026-12-20).
4. The pre-release tag has soaked: open, on 3 and 5c. Judged against `v0.1.0-pre.8`, at `2554e852`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met. Every nifeos/nife manifest that names the crate pins it by release tag with no `path` dependency, and nife's CI run [51913797090](https://github.com/nifeos/nife/actions/runs/51913797090) passed on the pin's merge commit, `b70096c580`.
   - 2, the weekly workflow green: met. The latest run, [51696678012](https://github.com/partsfoundry/designware_ethernet_quality_of_service/actions/runs/51696678012), passed at `ad35f4df`, a commit before the tag.
   - 3, a green dry run: open. None ran for `0.1.0-pre.8`. Release run [51848555380](https://github.com/partsfoundry/designware_ethernet_quality_of_service/actions/runs/51848555380) passed the same gate, made the tag and did not publish; its rehearsal job did not run. The gate's full `mutation` run at the commit is [51847185891](https://github.com/partsfoundry/designware_ethernet_quality_of_service/actions/runs/51847185891), green.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-12-23`.
   - 5a, nife pinned at the tag: met. [nifeos/nife#5403](https://github.com/nifeos/nife/pull/5403) (merge `b70096c580`) pins every nifeos/nife manifest that names the crate at `tag = "v0.1.0-pre.8"` and `version = "0.1.0-pre.8"`, both lock files resolve it at `2554e852`, and no `[patch]` names the crate.
   - 5b, the semver check against the tag: met. `cargo semver-checks --baseline-rev v0.1.0-pre.8 --release-type minor` passes 202 checks against `main` at `27112c1`, and no check fails.
   - 5c, no proposed break: open. The breaks of [1201](../1201-shared-network-driver-pieces.md) (the shared network-driver pieces) are in the tag: the move onto the link crate ([partsfoundry/designware_ethernet_quality_of_service#43](https://github.com/partsfoundry/designware_ethernet_quality_of_service/pull/43)), the move onto the PHY crate ([partsfoundry/designware_ethernet_quality_of_service#76](https://github.com/partsfoundry/designware_ethernet_quality_of_service/pull/76) and [partsfoundry/designware_ethernet_quality_of_service#90](https://github.com/partsfoundry/designware_ethernet_quality_of_service/pull/90)), and the renames and lost `Copy` of [partsfoundry/designware_ethernet_quality_of_service#92](https://github.com/partsfoundry/designware_ethernet_quality_of_service/pull/92). Every one-way door of [1147](../1147-designware-ethernet-release-review.md) has its ruling and its build. P2-2 waits past 0.1.0 as an addition (provisional, ruled 2026-12-24). P2-5 keeps the simulator behind `#[cfg(test)]` for 0.1.0, and a later export is an additive, off-by-default `simulator` feature (ruled 2026-12-20). [partsfoundry/designware_ethernet_quality_of_service#94](https://github.com/partsfoundry/designware_ethernet_quality_of_service/issues/94) moves the pins of `memory_address_kinds` and `ethernet_link_state` from `rev` to `tag` and asks for a new release tag. Both crates' types are in the public interface, and Cargo reads a `rev` and a `tag` as two sources. A consumer that names one of those types through its own `rev` pin then stops compiling, so the soak is judged again at that tag. The other open issues propose no break: [partsfoundry/designware_ethernet_quality_of_service#56](https://github.com/partsfoundry/designware_ethernet_quality_of_service/issues/56), [partsfoundry/designware_ethernet_quality_of_service#59](https://github.com/partsfoundry/designware_ethernet_quality_of_service/issues/59) and [partsfoundry/designware_ethernet_quality_of_service#60](https://github.com/partsfoundry/designware_ethernet_quality_of_service/issues/60) track the ledger, the first publish and the board item. The crate's `BUGS` entries propose none. [1206](../1206-one-direct-memory-access-region-trait-for-the-drivers.md) (one direct-memory-access region trait) adopts a shared trait through a blanket impl that breaks no implementer. No other unbuilt milestone that names the crate proposes a break.

## What holds the publish

The publish waits for the first releases of three dependencies, each with its own appendix:

- `memory_address_kinds`: [its appendix](../0200-address-kinds-are-types/first-publish.md).
- `ethernet_link_state`: [its appendix](../1201-shared-network-driver-pieces/ethernet-link-state-first-publish.md).
- `ethernet_physical_layer_device`: [its appendix](../1201-shared-network-driver-pieces/ethernet-physical-layer-device-first-publish.md).
