---
crate: page_frames
repository: partsfoundry/page_frames
review: met
names: open
combine: open
soak: open
next: Build the release review's P0 and P1 findings, rule its one-way doors and names, and cut the first pre-release tag and pin nife to it (partsfoundry/page_frames#17)
hold_dependency: ../0200-address-kinds-are-types/first-publish.md
---
# First publish

An appendix to [the milestone](../1103-page-frames-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1103-page-frames-outside-review.md) reads BUILT.
2. The names stand ratified: open. The architect ruled on 2026-11-20 (UTC) that the package's names as built then are the names that ship, under Rulings in [the milestone](../1103-page-frames-outside-review.md#rulings). Three public names built later are provisional: `bitmap_size_bytes`, `alloc_contiguous_aligned` and `free_contiguous`. [The review package](../../../notes/crate-reviews/page-frames.md#names) records them, and D4 of [1336](../1336-page-frames-release-review.md#one-way-doors) holds the names round.
3. The crate stays standalone, or its combine question has settled: open. The release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space) is [1336](../1336-page-frames-release-review.md). It reads PARTIAL, has open P0 and P1 findings and unruled one-way doors D1 and D4, and recommends that the crate stays standalone. Its borrowed bitmap, typed physical frames, absence of `unsafe` and Kani proofs separate it from the buddy, segment-tree and free-list comparators.
4. The pre-release tag has soaked: open. The crate has no tag, and its manifest reads `0.1.0-pre.1`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met. No manifest names the crate by path, and nife's CI passes.
   - 2, the weekly workflow green: open. The latest weekly run [50840850628](https://github.com/partsfoundry/page_frames/actions/runs/50840850628) failed on `main` at `1554790` on 2026-12-21 (UTC). [partsfoundry/page_frames#2](https://github.com/partsfoundry/page_frames/issues/2) has closed, and [partsfoundry/page_frames#17](https://github.com/partsfoundry/page_frames/issues/17) asks for the new run.
   - 3, a green dry run: open. The crate has no release run.
   - 4, the stranger test dated: met. The crate's `docs/stranger-test.md` reads `Last run: 2026-12-23`.
   - 5a, nife pinned at the tag: open. nife pins an untagged commit at version `0.1.0`.
   - 5b, the semver check against the tag: open. No tag exists to measure from.
   - 5c, no proposed break: open. The open interface findings and D1 of [1336](../1336-page-frames-release-review.md) propose breaks.

## What holds the publish

`page_frames` takes `memory_address_kinds`, which has no crates.io release. [That crate's appendix](../0200-address-kinds-are-types/first-publish.md) says what it waits for.
