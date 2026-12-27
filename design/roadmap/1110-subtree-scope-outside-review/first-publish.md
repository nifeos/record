# First publish

An appendix to [the milestone](../1110-subtree-scope-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1110-subtree-scope-outside-review.md) reads PARTIAL.
2. The names stand ratified: open. The crate name `subtree_scope` is provisional ([1110](../1110-subtree-scope-outside-review.md)).
3. The crate stays standalone, or its combine question has settled: open. `subtree_scope` has no release review yet under milestone 1129 (the combine review: each crate's interface against the best in its space).
4. The pre-release tag has soaked: open. In nifeos/subtree_scope, the repository has no tag. The [end conditions](../../../notes/crate-move.md#the-soaks-end-conditions):
   - 2, the weekly workflow green: open. The repository has no weekly run.
   - 3, a green dry run: open. The repository has no release run.
   - 4, the stranger test dated: open. `docs/stranger-test.md` prints no date.
   - 5b, the semver check against the tag: open. No tag to check against.
   - 5c, no proposed break: open. No release review has read the interface yet.
