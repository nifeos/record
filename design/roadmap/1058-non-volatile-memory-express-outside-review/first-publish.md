# First publish

An appendix to [the milestone](../1058-non-volatile-memory-express-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1058-non-volatile-memory-express-outside-review.md) reads PARTIAL.
2. The names stand ratified: open. The builders and constants [partsfoundry/non_volatile_memory_express#52](https://github.com/partsfoundry/non_volatile_memory_express/pull/52) added and `metadata_size_bytes` ([partsfoundry/non_volatile_memory_express#45](https://github.com/partsfoundry/non_volatile_memory_express/pull/45)) are provisional.
3. The crate stays standalone, or its combine question has settled: open. [1149](../1149-non-volatile-memory-express-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), is PARTIAL.
4. The pre-release tag has soaked: open. In partsfoundry/non_volatile_memory_express, the latest tag is `v0.1.0-pre.5`, at `36c31800`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: open. The latest run, [45240047700](https://github.com/partsfoundry/non_volatile_memory_express/actions/runs/45240047700), failed on settings drift.
   - 3, a green dry run: met. Release run [46200842055](https://github.com/partsfoundry/non_volatile_memory_express/actions/runs/46200842055) passed its gate and made no tag.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-11-18`.
   - 5a, nife pinned at the tag: open. The nifeos/nife manifests name version `v0.1.0-pre.5` but pin `rev` `51c32b8a`, the `main` commit, not the tag commit.
   - 5b, the semver check against the tag: met. `cargo semver-checks` 0.51.0 against `v0.1.0-pre.5` at `main` `51c32b8a` passes 202 checks, no semver update required.
   - 5c, no proposed break: open. The open interface findings of [1149](../1149-non-volatile-memory-express-release-review.md) propose breaks.
