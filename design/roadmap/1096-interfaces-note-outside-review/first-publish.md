# First publish

An appendix to [the milestone](../1096-interfaces-note-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1096-interfaces-note-outside-review.md) reads BUILT.
2. The names stand ratified: open. The names [partsfoundry/interfaces_note#9](https://github.com/partsfoundry/interfaces_note/pull/9) minted are provisional.
3. The crate stays standalone, or its combine question has settled: open. [1152](../1152-interfaces-note-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), is PARTIAL.
4. The pre-release tag has soaked: open. In partsfoundry/interfaces_note, the repository has no tag. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: open. The latest run, [45240649549](https://github.com/partsfoundry/interfaces_note/actions/runs/45240649549), failed on settings drift and stranger cadence.
   - 3, a green dry run: open. The repository has no release run.
   - 4, the stranger test dated: open. `docs/stranger-test.md` prints no date.
   - 5a, nife pinned at the tag: open. The nifeos/nife manifests pin an untagged `rev`.
   - 5b, the semver check against the tag: open. No tag to check against.
   - 5c, no proposed break: open. The open interface findings of [1152](../1152-interfaces-note-release-review.md) propose breaks.
