---
crate: sha256_digest
repository: partsfoundry/sha256_digest
review: met
names: met
combine: open
soak: open
next: Build the release review's P0 and P1 findings, rule its one-way door D1 and provisional names, and cut the first pre-release tag and pin measured_boot and nife to it (partsfoundry/sha256_digest#34, partsfoundry/sha256_digest#35)
---
# First publish

An appendix to [the milestone](../1328-sha256-digest-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1328-sha256-digest-outside-review.md) reads BUILT.
2. The names stand ratified: met. The ruling of 2026-12-18 (UTC) chose option A, renaming the two length constants and the private field and ratifying the other public names as built, as The public names in [the milestone](../1328-sha256-digest-outside-review.md#the-public-names) records.
3. The crate stays standalone, or its combine question has settled: open. Its release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space) is [1339](../1339-sha256-digest-release-review.md). It reads PARTIAL, has open P0 and P1 findings and the unruled one-way door D1, and recommends that the crate stays standalone. Its two Kani proofs, labeled text codec, no dependency, no allocation and no `unsafe` separate it from the sha2, bitcoin_hashes, ring, hmac-sha256 and sha256 comparators.
4. The pre-release tag has soaked: open. The crate has no tag, and its manifest reads `0.1.0-pre.1`. The [end conditions](../../../notes/crate-move.md#the-soaks-end-conditions):
   - 2, the weekly workflow green: met. Weekly run [51318817765](https://github.com/partsfoundry/sha256_digest/actions/runs/51318817765) passed on `main` at `1db30f9` on 2026-12-23 (UTC), and [partsfoundry/sha256_digest#4](https://github.com/partsfoundry/sha256_digest/issues/4) has closed.
   - 3, a green dry run: open. The crate has no release run.
   - 4, the stranger test dated: met. The crate's `docs/stranger-test.md` reads `Last run: 2026-12-23`.
   - 5b, the semver check against the tag: open. No tag exists to measure from.
   - 5c, no proposed break: open. The P0 findings of [1339](../1339-sha256-digest-release-review.md) and its D1 propose interface breaks.
