# First publish

An appendix to [the milestone](../1076-address-space-map-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1076-address-space-map-outside-review.md) reads PARTIAL.
2. The names stand ratified: open. `VERSION` and `INTERFACE_ID` stay provisional ([partsfoundry/address_space_layout#2](https://github.com/partsfoundry/address_space_layout/pull/2)); items P0-6 and P0-7 of [1153](../1153-address-space-layout-release-review.md) stay open.
3. The crate stays standalone, or its combine question has settled: open. [1153](../1153-address-space-layout-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), is PARTIAL.
4. The pre-release tag has soaked: open. In partsfoundry/address_space_layout, the repository has no tag. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. The latest run, [45240251895](https://github.com/partsfoundry/address_space_layout/actions/runs/45240251895), passed.
   - 3, a green dry run: open. The repository has no release run.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-11-22`.
   - 5a, nife pinned at the tag: open. The nifeos/nife manifests pin an untagged `rev`.
   - 5b, the semver check against the tag: open. No tag to check against.
   - 5c, no proposed break: open. The open interface findings of [1153](../1153-address-space-layout-release-review.md) propose breaks.
