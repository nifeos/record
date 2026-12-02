# First publish

An appendix to [the milestone](../1058-non-volatile-memory-express-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1058-non-volatile-memory-express-outside-review.md) reads PARTIAL.
2. The names stand ratified: open. The builders and constants that [partsfoundry/non_volatile_memory_express#52](https://github.com/partsfoundry/non_volatile_memory_express/pull/52) added still wait for a names round. The names that [partsfoundry/non_volatile_memory_express#55](https://github.com/partsfoundry/non_volatile_memory_express/pull/55) and [partsfoundry/non_volatile_memory_express#56](https://github.com/partsfoundry/non_volatile_memory_express/pull/56) added for [1149](../1149-non-volatile-memory-express-release-review.md#names) carry the maintainer's provisional ratification, and their names round waits until work on the first publish starts.
3. The crate stays standalone, or its combine question has settled: open. [1149](../1149-non-volatile-memory-express-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), is PARTIAL.
4. The pre-release tag has soaked: open. In partsfoundry/non_volatile_memory_express, the latest tag is `v0.1.0-pre.6`, at `db8bca69`, from release run [46824431031](https://github.com/partsfoundry/non_volatile_memory_express/actions/runs/46824431031). The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. The latest run, [46497060799](https://github.com/partsfoundry/non_volatile_memory_express/actions/runs/46497060799), passed.
   - 3, a green dry run: met. Release run [46824199648](https://github.com/partsfoundry/non_volatile_memory_express/actions/runs/46824199648), for `0.1.0-pre.6` on `db8bca69`, passed its gate and made no tag.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-11-18`.
   - 5a, nife pinned at the tag: open. [nifeos/nife#4344](https://github.com/nifeos/nife/pull/4344) pins `0.1.0-pre.6` at `db8bca69`, the tag commit; it has not merged.
   - 5b, the semver check against the tag: open. The check runs against `v0.1.0-pre.6`, which carries the doors of [1149](../1149-non-volatile-memory-express-release-review.md), and has not run.
   - 5c, no proposed break: met. Pull requests #55 and #56 built the breaking findings of [1149](../1149-non-volatile-memory-express-release-review.md), and its two open findings, P2-3 and P2-6, are additions. No open issue names the crate.
