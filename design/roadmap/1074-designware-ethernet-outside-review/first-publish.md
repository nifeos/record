# First publish

An appendix to [the milestone](../1074-designware-ethernet-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1074-designware-ethernet-outside-review.md) reads PARTIAL.
2. The names stand ratified: open. The names [partsfoundry/designware_ethernet#17](https://github.com/partsfoundry/designware_ethernet/pull/17) and [partsfoundry/designware_ethernet#22](https://github.com/partsfoundry/designware_ethernet/pull/22) minted are provisional, among them `bus_address` and `stop` (door D6 of [1147](../1147-designware-ethernet-release-review.md)).
3. The crate stays standalone, or its combine question has settled: open. [1147](../1147-designware-ethernet-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), is PARTIAL.
4. The pre-release tag has soaked: open. In partsfoundry/designware_ethernet, the latest tag is `v0.1.0-pre.2`, at `1bbbef4e`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: open. The latest run, [45239498291](https://github.com/partsfoundry/designware_ethernet/actions/runs/45239498291), ended cancelled.
   - 3, a green dry run: met. Release run [46206725426](https://github.com/partsfoundry/designware_ethernet/actions/runs/46206725426) passed its gate and made no tag.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-11-19`.
   - 5a, nife pinned at the tag: open. The nifeos/nife manifests pin `v0.1.0-pre.1` at `b2b72ce0`.
   - 5b, the semver check against the tag: open. `cargo semver-checks` 0.51.0 against `v0.1.0-pre.2` at `main` `cb03d5e0` fails 7 major checks, so the next tag needs a new version.
   - 5c, no proposed break: open. The open interface findings of [1147](../1147-designware-ethernet-release-review.md) propose breaks.
