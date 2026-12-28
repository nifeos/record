---
crate: sha256_digest
repository: partsfoundry/sha256_digest
review: met
names: met
combine: met
soak: open
next: Cut a second pre-release tag with the new interface, move measured_boot and nife to it, then judge the soak and ask for the publish go (partsfoundry/sha256_digest#40, partsfoundry/sha256_digest#38)
---
# First publish

An appendix to [the milestone](../1328-sha256-digest-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1328-sha256-digest-outside-review.md) reads BUILT.
2. The names stand ratified: met. The ruling of 2026-12-18 (UTC) chose option A, renaming the two length constants and the private field and ratifying the other public names as built, as The public names in [the milestone](../1328-sha256-digest-outside-review.md#the-public-names) records. The names round of 2026-12-27 (UTC) ratified `WrongLength` and `parse_digest_bytes`.
3. The crate stays standalone, or its combine question has settled: met. Its release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space) is [1339](../1339-sha256-digest-release-review.md). It reads BUILT and recommends that the crate stays standalone, and a ruling of 2026-12-27 (UTC) covers its one-way door D1. Its two Kani proofs, labeled text codec, no dependency, no allocation and no `unsafe` separate it from the sha2, bitcoin_hashes, ring, hmac-sha256 and sha256 comparators.
4. The pre-release tag has soaked: open. The tag `v0.1.0-pre.1` predates the interface changes of [partsfoundry/sha256_digest#39](https://github.com/partsfoundry/sha256_digest/pull/39), so the soak needs a second tag. The [end conditions](../../../notes/crate-move.md#the-soaks-end-conditions):
   - 2, the weekly workflow green: met. Weekly run [52100474906](https://github.com/partsfoundry/sha256_digest/actions/runs/52100474906) passed at the tag's commit; the second tag needs its own.
   - 3, a green dry run: open. Release dry run [52101144662](https://github.com/partsfoundry/sha256_digest/actions/runs/52101144662) passed for `v0.1.0-pre.1`; the second tag needs its own.
   - 4, the stranger test dated: met. The crate's `docs/stranger-test.md` reads `Last run: 2026-12-23`.
   - 5b, the semver check against the tag: open. `cargo-semver-checks` reports a major change from `v0.1.0-pre.1` to `main`.
   - 5c, no proposed break: open. The soak judges it at the second tag.
