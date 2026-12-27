---
crate: master_boot_record
repository: partsfoundry/master_boot_record
review: met
names: met
combine: open
soak: open
next: Build the release review's P0 and P1 findings, rule its one-way doors and names, cut the first pre-release tag and pin nife to it (partsfoundry/master_boot_record#27), and settle the combine review (partsfoundry/master_boot_record#28)
---
# First publish

An appendix to [the milestone](../1326-master-boot-record-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1326-master-boot-record-outside-review.md) reads BUILT.
2. The names stand ratified: met. The architect ruled on 2026-12-18 (UTC) for option B, ratifying the renamed API (`PartitionEntry::first_logical_block_address`, `PartitionEntry::logical_block_count` and `MasterBootRecord::scratch_logical_block_range`), the other public names as built, and the Unit sentence, as [nifeos/nife#5056](https://github.com/nifeos/nife/pull/5056#issuecomment-7826426917) records, and [partsfoundry/master_boot_record#1](https://github.com/partsfoundry/master_boot_record/pull/1) applies the ruling. The ruling of 2026-12-26 (UTC) on [partsfoundry/master_boot_record#24](https://github.com/partsfoundry/master_boot_record/issues/24#issuecomment-8081082186) renamed `Problem` to `ValidateError` and ratified that name, and [partsfoundry/master_boot_record#25](https://github.com/partsfoundry/master_boot_record/pull/25) applies that ruling. The Finding status records these rulings and the merged fixes. The ruling of 2026-12-26 (UTC) on [partsfoundry/master_boot_record#26](https://github.com/partsfoundry/master_boot_record/issues/26#issuecomment-8100517379) renames `ExtraRecord` to `DuplicateRecord` before the first publish, and [partsfoundry/master_boot_record#29](https://github.com/partsfoundry/master_boot_record/pull/29) applies that ruling. The names the review's findings add are provisional and wait on the names round of D6 of [1342](../1342-master-boot-record-release-review.md).
3. The crate stays standalone, or its combine question has settled: open. The release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space) is [1342](../1342-master-boot-record-release-review.md). It reads PARTIAL, has open P0 and P1 findings and unruled one-way doors D4 and D6, and recommends that the crate stays standalone. No comparator combines the `no_std`, allocation-free, dependency-free parse, scratch range and protective MBR write and validate with three Kani proofs. [partsfoundry/master_boot_record#28](https://github.com/partsfoundry/master_boot_record/issues/28) asks for the fixes under that review.
4. The pre-release tag has soaked: open. The crate has no tag, and its manifest reads `0.1.0-pre.1`. The [end conditions](../../../notes/crate-move.md#the-soaks-end-conditions):
   - 2, the weekly workflow green: met. Weekly run [51493544031](https://github.com/partsfoundry/master_boot_record/actions/runs/51493544031) passed on `main` at `8f2118d` on 2026-12-24 (UTC), and [partsfoundry/master_boot_record#4](https://github.com/partsfoundry/master_boot_record/issues/4) has closed.
   - 3, a green dry run: open. The crate has no release run.
   - 4, the stranger test dated: met. The crate's `docs/stranger-test.md` reads `Last run: 2026-12-23`.
   - 5b, the semver check against the tag: open. No tag exists to measure from.
   - 5c, no proposed break: open. The open interface findings and D4 of [1342](../1342-master-boot-record-release-review.md) propose breaks.

## The mutation run

The last full mutation run is green: run [51440809270](https://github.com/partsfoundry/master_boot_record/actions/runs/51440809270) passed on `main` at `888aba5` on 2026-12-23 (UTC), and [partsfoundry/master_boot_record#3](https://github.com/partsfoundry/master_boot_record/issues/3) has closed. No soak end condition asks for that run.
