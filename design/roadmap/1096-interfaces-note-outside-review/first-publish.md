# First publish

An appendix to [the milestone](../1096-interfaces-note-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1096-interfaces-note-outside-review.md) reads BUILT.
2. The names stand ratified: open. The names interfaces_note#9 minted are provisional.
3. The crate stays standalone, or its combine question has settled: open. [1152](../1152-interfaces-note-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), is PARTIAL.
4. The pre-release tag has soaked: open. In interfaces_note, the repository has no tag. The [end conditions](../../../notes/crate-move.md#the-soaks-end-conditions):
   - 2, the weekly workflow green: open. The latest run, 45240649549, failed on settings drift and stranger cadence.
   - 3, a green dry run: open. The repository has no release run.
   - 4, the stranger test dated: open. `docs/stranger-test.md` prints no date.
   - 5b, the semver check against the tag: open. No tag to check against.
   - 5c, no proposed break: open. The open interface findings of [1152](../1152-interfaces-note-release-review.md) propose breaks.
