---
crate: globally_unique_id_partition_table
repository: partsfoundry/globally_unique_id_partition_table
review: met
names: open
combine: open
soak: open
next: Build the P0 and P1 findings of release review 1340, rule D2, D6 and D8, hold the names round, and settle the combine review (partsfoundry/globally_unique_id_partition_table#30), then publish
hold_dependency: ../1326-master-boot-record-outside-review/first-publish.md
---
# First publish

An appendix to [the milestone](../1093-globally-unique-id-partition-table-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1093-globally-unique-id-partition-table-outside-review.md) reads BUILT.
2. The names stand ratified: open. The architect ratified the public names and cleared the package on 2026-11-20 (UTC), and Decision 6 with the finding status in [the milestone](../1093-globally-unique-id-partition-table-outside-review.md#finding-status) records it. Public names await the names round. Three are names the crate changed on 2026-12-09 (UTC): `Span::buffer_size_bytes` and `Header::entry_size_bytes` are provisional, and `PartitionTable::block_size_bytes` breaks the units rule. Other names the package ratified on 2026-11-20 (UTC) predate the units rule or follow the renamed entry size. [1340](../1340-globally-unique-id-partition-table-release-review.md) P0-7 holds them and the names its findings add for the names round, listed in [the appendix](../1340-globally-unique-id-partition-table-release-review/provisional-names.md).
3. The crate stays standalone, or its combine question has settled: open. The release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space) is [1340](../1340-globally-unique-id-partition-table-release-review.md). It reads PARTIAL, has open P0 and P1 findings and unruled one-way doors D2, D6 and D8, and recommends that the crate stays standalone. Its pure-computation `no_std` interface, borrowed entry array, seventeen Kani proofs and backup parser separate it from the I/O, allocation and unproved comparators.
4. The pre-release tag has soaked: open. Judged against `v0.1.0-pre.1`, at `dcf6916`, read on 2026-12-27 (UTC). The [end conditions](../../../notes/crate-move.md#the-soaks-end-conditions):
   - 2, the weekly workflow green: met. Weekly run [52137599852](https://github.com/partsfoundry/globally_unique_id_partition_table/actions/runs/52137599852) passed on `main` at `dcf6916` on 2026-12-27 (UTC); [partsfoundry/globally_unique_id_partition_table#8](https://github.com/partsfoundry/globally_unique_id_partition_table/issues/8) has closed.
   - 3, a green dry run: met. Release run [52138725834](https://github.com/partsfoundry/globally_unique_id_partition_table/actions/runs/52138725834) (`version=0.1.0-pre.1`, `dry-run=true`, `publish=false`) concluded `success`: its `gate` and `rehearse` jobs succeeded, it skipped its `tag` and `publish` jobs, and it made no tag. Tag-only run [52138978201](https://github.com/partsfoundry/globally_unique_id_partition_table/actions/runs/52138978201) concluded `success`: its `gate` and `tag` jobs succeeded, it skipped its `rehearse` and `publish` jobs, and `v0.1.0-pre.1` resolves to `dcf6916`.
   - 4, the stranger test dated: met. The crate's `docs/stranger-test.md` reads `Last run: 2026-12-23`.
   - 5b, the semver check against the tag: met. On `main` at `dcf6916`, `cargo semver-checks --baseline-rev v0.1.0-pre.1 --release-type minor` (cargo-semver-checks 0.51.0) exited 0: `202 checks: 202 pass, 58 skip`, and no check fails.
   - 5c, no proposed break: open. The open P0 findings of [1340](../1340-globally-unique-id-partition-table-release-review.md) and doors D2 and D6 propose breaks of the interface, tracked by [partsfoundry/globally_unique_id_partition_table#30](https://github.com/partsfoundry/globally_unique_id_partition_table/issues/30). The crate's other open issues are cleanup ([partsfoundry/globally_unique_id_partition_table#33](https://github.com/partsfoundry/globally_unique_id_partition_table/issues/33)), this soak ([partsfoundry/globally_unique_id_partition_table#37](https://github.com/partsfoundry/globally_unique_id_partition_table/issues/37)), the umbrella release ([partsfoundry/globally_unique_id_partition_table#29](https://github.com/partsfoundry/globally_unique_id_partition_table/issues/29)) and the repository ledger ([partsfoundry/globally_unique_id_partition_table#6](https://github.com/partsfoundry/globally_unique_id_partition_table/issues/6)), and none proposes a break. The `BUGS` entries of `README.md` and `CHANGELOG.md` state limits and propose no break. Release review [1342](../1342-master-boot-record-release-review.md) also names the crate: its open finding P0-5 changes `ValidateError` of `master_boot_record`, which the crate exports as `MasterBootRecordError`.

## The mutation run

The last full mutation run is green: run [52137603109](https://github.com/partsfoundry/globally_unique_id_partition_table/actions/runs/52137603109) recorded `full 9f747547fefcfb372d9046393070c00acd32de163b69797c59a9e9ef742a5699` on `main` at `dcf6916` on 2026-12-27 (UTC). Earlier runs [50247972075](https://github.com/partsfoundry/globally_unique_id_partition_table/actions/runs/50247972075) at `740a775` on 2026-12-18 (UTC) and [51405779480](https://github.com/partsfoundry/globally_unique_id_partition_table/actions/runs/51405779480) at `bcb08d0` on 2026-12-23 (UTC) were green, and [partsfoundry/globally_unique_id_partition_table#7](https://github.com/partsfoundry/globally_unique_id_partition_table/issues/7) has closed. The mutation run is no soak end condition.

## What holds the publish

`globally_unique_id_partition_table` takes `master_boot_record` by git revision, so it publishes after that crate does.
