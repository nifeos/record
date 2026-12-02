# First publish

An appendix to [the milestone](../1050-designware-mobile-storage-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1050-designware-mobile-storage-outside-review.md) reads PARTIAL, and its decision 5 holds the first release for the board confirmation of its P1-1 (the `CMD12` recovery) and P1-2 (busy durations against the deadline defaults).
2. The names stand ratified: open. The architect ruled the interface shapes of [partsfoundry/designware_mobile_storage#43](https://github.com/partsfoundry/designware_mobile_storage/pull/43) and [#47](https://github.com/partsfoundry/designware_mobile_storage/pull/47) as built on 2026-12-01 (UTC). The architect ratified the error names of 1142's P0-2 on 2026-12-02 (UTC), and [#61](https://github.com/partsfoundry/designware_mobile_storage/pull/61) carries their renames. The names #43 and #47 minted wait on a names round.
3. The crate stays standalone, or its combine question has settled: open. [1142](../1142-designware-mobile-storage-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), is PARTIAL. The architect ruled its doors D1 to D9 on 2026-12-01 (UTC); P0-2, which builds D2, has landed.
4. The pre-release tag has soaked: open. In partsfoundry/designware_mobile_storage, the latest tag is `v0.1.0-pre.5`, at `ec73e897`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. The latest run, [46496750221](https://github.com/partsfoundry/designware_mobile_storage/actions/runs/46496750221), passed on 2026-11-30 (UTC) at `4dce1eee`.
   - 3, a green dry run: met. Release run [46987319764](https://github.com/partsfoundry/designware_mobile_storage/actions/runs/46987319764), at `ec73e897`, passed its gate and made no tag. Run [46987744265](https://github.com/partsfoundry/designware_mobile_storage/actions/runs/46987744265) made the tag there.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-11-11`.
   - 5a, nife pinned at the tag: open. The nifeos/nife manifests pin `v0.1.0-pre.3` at `f52f89ac`.
   - 5b, the semver check against the tag: open. `cargo semver-checks` 0.51.0 with `--baseline-rev v0.1.0-pre.5` and `--release-type minor`, run at `main` `114892a0`, fails 2 of 202 checks, both major: the renames of #61. The tag `v0.1.0-pre.6` would carry them.
   - 5c, no proposed break: open. The open interface findings of [1142](../1142-designware-mobile-storage-release-review.md) propose breaks.
