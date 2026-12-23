# First publish

An appendix to [the milestone](../1078-boot-ladder-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1078-boot-ladder-outside-review.md) reads BUILT.
2. The names stand ratified: open. Item P0-6 of [1154](../1154-boot-ladder-release-review.md), the provisional names in `verdict` and the head types, is Open.
3. The crate stays standalone, or its combine question has settled: open. [1154](../1154-boot-ladder-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), is PARTIAL.
4. The pre-release tag has soaked: not applicable. `boot_ladder` returned to nife in
   nifeos/nife#4296 (merge bdbdde6) and stays in nife at `crates/boot_ladder` as an unpublished
   workspace member. It has no repository, tag or soak, and nifeos/nife builds it by path.
