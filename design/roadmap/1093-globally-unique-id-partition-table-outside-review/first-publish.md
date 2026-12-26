---
crate: globally_unique_id_partition_table
repository: partsfoundry/globally_unique_id_partition_table
review: met
names: met
combine: open
soak: open
next: Cut the first pre-release tag and pin nife to it (partsfoundry/globally_unique_id_partition_table#29), and settle the combine review (partsfoundry/globally_unique_id_partition_table#30)
hold_dependency: ../1326-master-boot-record-outside-review/first-publish.md
---
# First publish

An appendix to [the milestone](../1093-globally-unique-id-partition-table-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1093-globally-unique-id-partition-table-outside-review.md) reads BUILT.
2. The names stand ratified: met. The architect ratified the public names and cleared the package on 2026-11-20 (UTC), and Decision 6 with the finding status in [the milestone](../1093-globally-unique-id-partition-table-outside-review.md#finding-status) records it.
3. The crate stays standalone, or its combine question has settled: open. `globally_unique_id_partition_table` still waits for its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), and [the block](../1129-crate-interfaces-best-in-class.md) holds no verdict for it yet. [partsfoundry/globally_unique_id_partition_table#30](https://github.com/partsfoundry/globally_unique_id_partition_table/issues/30) asks for the review.
4. The pre-release tag has soaked: open. The crate has no tag, and its manifest reads `0.1.0-pre.1`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met. No manifest names the crate by path, and nife's CI passes.
   - 2, the weekly workflow green: met. Weekly run [51519054780](https://github.com/partsfoundry/globally_unique_id_partition_table/actions/runs/51519054780) passed on `main` at `7b6c64f` on 2026-12-24 (UTC), and [partsfoundry/globally_unique_id_partition_table#8](https://github.com/partsfoundry/globally_unique_id_partition_table/issues/8) has closed.
   - 3, a green dry run: open. The crate has no release run.
   - 4, the stranger test dated: met. The crate's `docs/stranger-test.md` reads `Last run: 2026-12-23`.
   - 5a, nife pinned at the tag: open. nife pins an untagged commit at version `0.1.0`.
   - 5b, the semver check against the tag: open. No tag exists to measure from.
   - 5c, no proposed break: open. No release review under milestone 1129 has read the interface of `globally_unique_id_partition_table` yet.

## The mutation run

The last full mutation run is green: run [50247972075](https://github.com/partsfoundry/globally_unique_id_partition_table/actions/runs/50247972075) passed on `main` at `740a775` on 2026-12-18 (UTC), run [51405779480](https://github.com/partsfoundry/globally_unique_id_partition_table/actions/runs/51405779480) found nothing to test again at `bcb08d0` on 2026-12-23 (UTC), and [partsfoundry/globally_unique_id_partition_table#7](https://github.com/partsfoundry/globally_unique_id_partition_table/issues/7) has closed. That run is no soak end condition.

## What holds the publish

`globally_unique_id_partition_table` takes `master_boot_record` by git revision, so it publishes after that crate does.
