---
crate: page_frames
repository: partsfoundry/page_frames
review: met
names: met
combine: open
soak: open
next: Run a stranger test and fix the weekly run, then tag the first pre-release and settle the combine review
hold_dependency: ../0200-address-kinds-are-types/first-publish.md
---
# First publish

An appendix to [the milestone](../1103-page-frames-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1103-page-frames-outside-review.md) reads BUILT.
2. The names stand ratified: met. The architect ruled on 2026-11-20 (UTC) that the package's names are the names that ship, under Rulings in [the milestone](../1103-page-frames-outside-review.md#rulings).
3. The crate stays standalone, or its combine question has settled: open. `page_frames` has waited for a release review under milestone 1129 (the combine review: each crate's interface against the best in its space) since its move, and [the block](../1129-crate-interfaces-best-in-class.md) has no verdict for it.
4. The pre-release tag has soaked: open. The crate has no tag, and its manifest reads `0.1.0`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met. No manifest names the crate by path, and nife's CI passes.
   - 2, the weekly workflow green: open. The weekly run of 2026-12-21 failed at `main`, and [partsfoundry/page_frames#2](https://github.com/partsfoundry/page_frames/issues/2) tracks the repair.
   - 3, a green dry run: open. The crate has no release run.
   - 4, the stranger test dated: open. `docs/stranger-test.md` records `Last run: none`.
   - 5a, nife pinned at the tag: open. nife pins an untagged commit at version `0.1.0`.
   - 5b, the semver check against the tag: open. No tag exists to measure from.
   - 5c, no proposed break: open. No release review under milestone 1129 has read the interface of `page_frames` yet.

## What holds the publish

`page_frames` takes `memory_address_kinds`, which has no crates.io release. [That crate's appendix](../0200-address-kinds-are-types/first-publish.md) says what it waits for.
