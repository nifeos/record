# First publish

An appendix to [the milestone](../1081-capability-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1081-capability-outside-review.md) reads BUILT.
2. The names stand ratified: open. `Key` and `Error::StaleKey`, from [partsfoundry/capability_table#11](https://github.com/partsfoundry/capability_table/pull/11), stay provisional, and so does `Iter`, from [partsfoundry/capability_table#14](https://github.com/partsfoundry/capability_table/pull/14). Items P0-5 and P0-6 of [1151](../1151-capability-table-release-review.md) read Done.
3. The crate stays standalone, or its combine question has settled: open. [1151](../1151-capability-table-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), is PARTIAL. Its P0 and P1 items read Done; P2-3 stays Open, and P2-4 waits on the feature-name decision of milestone 1129.
4. The pre-release tag has soaked: open. In partsfoundry/capability_table, the repository has no tag. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: open. The latest run, [45240941788](https://github.com/partsfoundry/capability_table/actions/runs/45240941788), failed on stranger cadence.
   - 3, a green dry run: DRYRUN
   - 4, the stranger test dated: met. [partsfoundry/capability_table#15](https://github.com/partsfoundry/capability_table/pull/15) landed on `main` (merge `103a191`, 2026-12-02 UTC). `docs/stranger-test.md` reads `Last run: 2026-12-01`, and `docs/stranger-test-run-2026-12-01.md` records the run: all fourteen proofs, one falsification patch and 108 checks of the stranger's own, one of which found a wrong size in the rustdoc. The pull request fixed fourteen of the sixteen gaps the run found and says why the other two need no change.
   - 5a, nife pinned at the tag: open. The nifeos/nife manifests pin an untagged `rev`.
   - 5b, the semver check against the tag: open. No tag to check against.
   - 5c, no proposed break: open. Of [1151](../1151-capability-table-release-review.md), P2-3 and P2-4 stay open; their doors are two-way additions, but the names `Key`, `StaleKey` and `Iter` await a ruling, and a rename would break.
