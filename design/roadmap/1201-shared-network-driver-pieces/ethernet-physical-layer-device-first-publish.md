---
crate: ethernet_physical_layer_device
repository: partsfoundry/ethernet_physical_layer_device
review: open
names: open
combine: open
soak: open
next: Run the move check and a release dry run, then cut the first pre-release tag
hold_dependency: ethernet-link-state-first-publish.md
---
# First publish

An appendix to [the milestone](../1201-shared-network-driver-pieces.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. No outside review milestone exists for the crate's own repository. Milestone 1201 reports the independent interface review done and reads PARTIAL.
2. The names stand ratified: open. Door G1 ruled the crate name on 2026-12-08 (UTC), as [the doors appendix](doors.md) records. The register names in [the names appendix](names.md) are the maintainer's provisional names, stated under 1201.
3. The crate stays standalone, or its combine question has settled: open. No release review under milestone 1129 (the combine review: each crate's interface against the best in its space) exists for `ethernet_physical_layer_device` yet; [the block](../1129-crate-interfaces-best-in-class.md) has no verdict for it.
4. The pre-release tag has soaked: open. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every partsfoundry crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records; nife takes this crate only through `designware_ethernet_quality_of_service` and `e1000e_ethernet`, at a git revision.
   - 2, the weekly workflow green: open. No weekly run has run.
   - 3, a green dry run: open. Release run [51951060764](https://github.com/partsfoundry/ethernet_physical_layer_device/actions/runs/51951060764) failed at `12386cc` on 2026-12-26 (UTC).
   - 4, the stranger test dated: met. The crate's `docs/stranger-test.md` reads `Last run: 2026-12-26`.
   - 5a, nife pinned at the tag: open. The crate has no tag, and no nife manifest names it.
   - 5b, the semver check against the tag: open. No tag exists to measure from.
   - 5c, no proposed break: open. No release review under milestone 1129 has read the interface, and the register names stay provisional.

## What holds the publish

`ethernet_physical_layer_device` takes `ethernet_link_state` by release tag, which has no crates.io release, so it publishes after that crate does. Its first tag also follows the crate's move check and a release dry run, as [nifeos/record#725](https://github.com/nifeos/record/issues/725#issuecomment-7974517188) records (2026-12-23 UTC).
