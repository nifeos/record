---
crate: globally_unique_id_partition_table
repository: partsfoundry/globally_unique_id_partition_table
review: met
names: open
combine: open
soak: open
next: Build the P0 and P1 findings of release review 1340, rule D2, D6 and D8, hold the names round, and cut the first pre-release tag and pin nife to it (partsfoundry/globally_unique_id_partition_table#29)
hold_dependency: ../1326-master-boot-record-outside-review/first-publish.md
---
# First publish

An appendix to [the milestone](../1093-globally-unique-id-partition-table-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1093-globally-unique-id-partition-table-outside-review.md) reads BUILT.
2. The names stand ratified: open. The architect ratified the public names and cleared the package on 2026-11-20 (UTC), and Decision 6 with the finding status in [the milestone](../1093-globally-unique-id-partition-table-outside-review.md#finding-status) records it. Public names await the names round. Three are names the crate changed on 2026-12-09 (UTC): `Span::buffer_size_bytes` and `Header::entry_size_bytes` are provisional, and `PartitionTable::block_size_bytes` breaks the units rule. Other names the package ratified on 2026-11-20 (UTC) predate the units rule or follow the renamed entry size. [1340](../1340-globally-unique-id-partition-table-release-review.md) P0-7 holds them and the names its findings add for the names round, listed in [the appendix](../1340-globally-unique-id-partition-table-release-review/provisional-names.md).
3. The crate stays standalone, or its combine question has settled: open. The release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space) is [1340](../1340-globally-unique-id-partition-table-release-review.md). It reads PARTIAL, has open P0 and P1 findings and unruled one-way doors D2, D6 and D8, and recommends that the crate stays standalone. Its pure-computation `no_std` interface, borrowed entry array, seventeen Kani proofs and backup parser separate it from the I/O, allocation and unproved comparators.
4. The pre-release tag has soaked: open. The crate has no tag, and its manifest reads `0.1.0-pre.1`. The [end conditions](../../../notes/crate-move.md#the-soaks-end-conditions):
   - 2, the weekly workflow green: met. Weekly run [51519054780](https://github.com/partsfoundry/globally_unique_id_partition_table/actions/runs/51519054780) passed on `main` at `7b6c64f` on 2026-12-24 (UTC), and [partsfoundry/globally_unique_id_partition_table#8](https://github.com/partsfoundry/globally_unique_id_partition_table/issues/8) has closed.
   - 3, a green dry run: open. The crate has no release run.
   - 4, the stranger test dated: met. The crate's `docs/stranger-test.md` reads `Last run: 2026-12-23`.
   - 5b, the semver check against the tag: open. No tag exists to measure from.
   - 5c, no proposed break: open. The open P0 findings of [1340](../1340-globally-unique-id-partition-table-release-review.md) and doors D2 and D6 propose breaks of the interface.

## The mutation run

The last full mutation run is green: run [50247972075](https://github.com/partsfoundry/globally_unique_id_partition_table/actions/runs/50247972075) passed on `main` at `740a775` on 2026-12-18 (UTC), run [51405779480](https://github.com/partsfoundry/globally_unique_id_partition_table/actions/runs/51405779480) found nothing to test again at `bcb08d0` on 2026-12-23 (UTC), and [partsfoundry/globally_unique_id_partition_table#7](https://github.com/partsfoundry/globally_unique_id_partition_table/issues/7) has closed. That run is no soak end condition.

## What holds the publish

`globally_unique_id_partition_table` takes `master_boot_record` by git revision, so it publishes after that crate does.
