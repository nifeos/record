---
crate: ethernet_physical_layer_device
repository: partsfoundry/ethernet_physical_layer_device
review: open
names: open
combine: met
soak: open
next: Close the open findings of the outside review, run the names round, run the move check and a release dry run, and cut the first pre-release tag
hold_dependency: ethernet-link-state-first-publish.md
---
# First publish

An appendix to [the milestone](../1201-shared-network-driver-pieces.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. The outside review milestone, [1347](../1347-ethernet-physical-layer-device-outside-review.md), records the review of the crate at `2925135` and reads PARTIAL, with items 1 to 5 Open and item 6 for the release commit. Milestone 1201 (the shared network-driver pieces) built it, records the independent interface review as done, and reads PARTIAL.
2. The names stand ratified: open. Door G1 ruled the crate name on 2026-12-08 (UTC), as [the doors appendix](doors.md) records. The register names in [the names appendix](names.md) are the maintainer's provisional names, stated under 1201. The release review [1346](../1346-ethernet-physical-layer-device-release-review.md#names) recommends keeping the provisional register names and sends them to the names round.
3. The crate stays standalone, or its combine question has settled: met. The release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space) is [1346](../1346-ethernet-physical-layer-device-release-review.md). It reads BUILT, opens no one-way door, and recommends that the crate stays standalone. Its fallible bus trait with a clause 45 access window, its split between readable and writable registers, and its unknown speed and duplex separate it from the comparators. Its decode's isolation and register 15 checks, its 1000BASE-X-only rule and its one Kani proof over the OpenBSD-derived decode also separate it. partsfoundry/ethernet_physical_layer_device#26 builds P1-1 and P1-2, and P2-1 to P2-6 wait past 0.1.0.
4. The pre-release tag has soaked: open. The [end conditions](../../../notes/crate-move.md#the-soaks-end-conditions):
   - 2, the weekly workflow green: open. Weekly run [52105712427](https://github.com/partsfoundry/ethernet_physical_layer_device/actions/runs/52105712427) failed its settings drift job at `61760cb` on 2026-12-27 (UTC).
   - 3, a green dry run: open. Release run [51951060764](https://github.com/partsfoundry/ethernet_physical_layer_device/actions/runs/51951060764) failed at `12386cc` on 2026-12-26 (UTC).
   - 4, the stranger test dated: met. The crate's `docs/stranger-test.md` reads `Last run: 2026-12-26`.
   - 5b, the semver check against the tag: open. No tag exists to measure from.
   - 5c, no proposed break: met. Checked on 2026-12-27 (UTC): no open issue, no BUGS entry and no unbuilt milestone proposes a break to the 0.1.0 interface. The release review [1346](../1346-ethernet-physical-layer-device-release-review.md) has no open finding that proposes a break; its P1 findings were two-way and partsfoundry/ethernet_physical_layer_device#26 built them, and its P2 additions may follow 0.1.0. The register names stay provisional under condition 2, and the review proposes no rename.

## What holds the publish

`ethernet_physical_layer_device` takes `ethernet_link_state` by release tag, which has no crates.io release, so it publishes after that crate does. Its first tag also follows the crate's move check and a release dry run, as [nifeos/record#725](https://github.com/nifeos/record/issues/725#issuecomment-7974517188) records (2026-12-23 UTC).
