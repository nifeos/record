# First publish

An appendix to [the milestone](../1048-generational-table-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1048-generational-table-outside-review.md) reads PARTIAL.
2. The names stand ratified: met. The eight names [partsfoundry/generational_table#29](https://github.com/partsfoundry/generational_table/pull/29) added and the error names [partsfoundry/generational_table#33](https://github.com/partsfoundry/generational_table/pull/33) added stand ratified (2026-11-29 UTC, [1135](../1135-generational-table-release-review.md)), and no open pull request brings a new one.
3. The crate stays standalone, or its combine question has settled: met. [1135](../1135-generational-table-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), reads BUILT, and rulings cover each one-way door (decision 0329 for door 1, 2026-11-29 UTC for doors 2 to 4).
4. The pre-release tag has soaked: open. In partsfoundry/generational_table, the latest tag is `v0.1.0-pre.5`, at `408d7404`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: open. The latest run, [45240031476](https://github.com/partsfoundry/generational_table/actions/runs/45240031476), failed on template-release lag.
   - 3, a green dry run: met. Release run [46200514025](https://github.com/partsfoundry/generational_table/actions/runs/46200514025) passed its gate and made no tag.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-11-09`.
   - 5a, nife pinned at the tag: open. The nifeos/nife manifests pin `v0.1.0-pre.4` at `b5243332`.
   - 5b, the semver check against the tag: open. [partsfoundry/generational_table#33](https://github.com/partsfoundry/generational_table/pull/33) changed the returns of `insert`, `insert_with_name` and `get_disjoint_mut` after `v0.1.0-pre.5`, so `main` at `bb654f3b` breaks against the tag and the next tag needs a new version.
   - 5c, no proposed break: met. Doors 2 to 4 of [1135](../1135-generational-table-release-review.md) carry rulings, and no open issue names the crate.
