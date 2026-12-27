---
crate: sha256_digest
repository: partsfoundry/sha256_digest
review: met
names: met
combine: open
soak: open
next: Cut the first pre-release tag and pin measured_boot and nife to it (partsfoundry/sha256_digest#34), and settle the combine review (partsfoundry/sha256_digest#35)
---
# First publish

An appendix to [the milestone](../1328-sha256-digest-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1328-sha256-digest-outside-review.md) reads BUILT.
2. The names stand ratified: met. The ruling of 2026-12-18 (UTC) chose option A, renaming the two length constants and the private field and ratifying the other public names as built, as The public names in [the milestone](../1328-sha256-digest-outside-review.md#the-public-names) records.
3. The crate stays standalone, or its combine question has settled: open. No release review under milestone 1129 (the combine review: each crate's interface against the best in its space) exists for `sha256_digest` yet; [the block](../1129-crate-interfaces-best-in-class.md) has no verdict for it. [partsfoundry/sha256_digest#35](https://github.com/partsfoundry/sha256_digest/issues/35) asks for the review.
4. The pre-release tag has soaked: open. The crate has no tag, and its manifest reads `0.1.0-pre.1`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met. No manifest names the crate by path, and nife's CI passes.
   - 2, the weekly workflow green: met. Weekly run [51318817765](https://github.com/partsfoundry/sha256_digest/actions/runs/51318817765) passed on `main` at `1db30f9` on 2026-12-23 (UTC), and [partsfoundry/sha256_digest#4](https://github.com/partsfoundry/sha256_digest/issues/4) has closed.
   - 3, a green dry run: open. The crate has no release run.
   - 4, the stranger test dated: met. The crate's `docs/stranger-test.md` reads `Last run: 2026-12-23`.
   - 5a, nife pinned at the tag: open. nife takes the crate through `nifeos/measured_boot`, which pins an untagged commit at version `0.1.0`; that pin moves first, then nife's pin of `measured_boot`.
   - 5b, the semver check against the tag: open. No tag exists to measure from.
   - 5c, no proposed break: open. No release review under milestone 1129 has read the interface of `sha256_digest` yet.
