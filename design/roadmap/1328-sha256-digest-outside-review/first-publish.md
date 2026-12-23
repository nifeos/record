---
crate: sha256_digest
repository: partsfoundry/sha256_digest
review: open
names: met
combine: open
soak: open
next: Turn milestone 1328 BUILT, land the two open pull requests, and tag the first pre-release
---
# First publish

An appendix to [the milestone](../1328-sha256-digest-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1328-sha256-digest-outside-review.md) reads PARTIAL, and the follow-up that closes its waiting items has not happened.
2. The names stand ratified: met. The ruling of 2026-12-18 (UTC) chose option A, renaming the two length constants and the private field and ratifying the other public names as built, as The public names in [the milestone](../1328-sha256-digest-outside-review.md#the-public-names) records.
3. The crate stays standalone, or its combine question has settled: open. No release review under milestone 1129 (the combine review: each crate's interface against the best in its space) exists for `sha256_digest` yet; [the block](../1129-crate-interfaces-best-in-class.md) has no verdict for it.
4. The pre-release tag has soaked: open. The crate has no tag, and its manifest reads `0.1.0`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met. No manifest names the crate by path, and nife's CI passes.
   - 2, the weekly workflow green: open. The weekly run of 2026-12-21 failed at `main`, and [partsfoundry/sha256_digest#4](https://github.com/partsfoundry/sha256_digest/issues/4) tracks the repair.
   - 3, a green dry run: open. The crate has no release run.
   - 4, the stranger test dated: open. `docs/stranger-test.md` records `Last run: none`.
   - 5a, nife pinned at the tag: open. nife takes the crate through `nifeos/measured_boot`, which pins an untagged commit at version `0.1.0`; that pin moves first, then nife's pin of `measured_boot`.
   - 5b, the semver check against the tag: open. No tag exists to measure from.
   - 5c, no proposed break: open. No release review under milestone 1129 has read the interface of `sha256_digest` yet.

## The open pull requests

Two draft pull requests stay open: [partsfoundry/sha256_digest#5](https://github.com/partsfoundry/sha256_digest/pull/5) moves the crate to crate-workflows v35 and records its stranger run, and [partsfoundry/sha256_digest#29](https://github.com/partsfoundry/sha256_digest/pull/29) clears the small findings of [partsfoundry/sha256_digest#28](https://github.com/partsfoundry/sha256_digest/issues/28). Both land before the first tag.
