---
crate: master_boot_record
repository: partsfoundry/master_boot_record
review: open
names: met
combine: open
soak: open
next: Turn milestone 1326 BUILT, fix the weekly and mutation runs, tag the first pre-release, and settle the combine review
---
# First publish

An appendix to [the milestone](../1326-master-boot-record-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1326-master-boot-record-outside-review.md) still reads PARTIAL, and its close-out waits.
2. The names stand ratified: met. The architect ruled on 2026-12-18 (UTC) for option B, ratifying the renamed API (`PartitionEntry::first_logical_block_address`, `PartitionEntry::logical_block_count` and `MasterBootRecord::scratch_logical_block_range`), the other public names as built, and the Unit sentence, as [nifeos/nife#5056](https://github.com/nifeos/nife/pull/5056#issuecomment-7826426917) records, and [partsfoundry/master_boot_record#1](https://github.com/partsfoundry/master_boot_record/pull/1) applies the ruling. The ruling of 2026-12-26 (UTC) on [partsfoundry/master_boot_record#24](https://github.com/partsfoundry/master_boot_record/issues/24#issuecomment-8081082186) renamed `Problem` to `ValidateError` and ratified that name, and [partsfoundry/master_boot_record#25](https://github.com/partsfoundry/master_boot_record/pull/25) applies that ruling. The Finding status of 1326 records the ruling of 2026-12-18 (UTC). It does not yet record the ruling of 2026-12-26 (UTC) or close the findings that the merged fixes answer, and its close-out will.
3. The crate stays standalone, or its combine question has settled: open. No release review under milestone 1129 (the combine review: each crate's interface against the best in its space) exists for `master_boot_record` yet; [the block](../1129-crate-interfaces-best-in-class.md) has no verdict for it.
4. The pre-release tag has soaked: open. The crate has no tag, and its manifest reads `0.1.0`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met. No manifest names the crate by path, and nife's CI passes.
   - 2, the weekly workflow green: open. The weekly run of 2026-12-21 failed at `main`, and [partsfoundry/master_boot_record#4](https://github.com/partsfoundry/master_boot_record/issues/4) tracks the repair.
   - 3, a green dry run: open. The crate has no release run.
   - 4, the stranger test dated: open. `docs/stranger-test.md` records `Last run: none`.
   - 5a, nife pinned at the tag: open. nife pins an untagged commit at version `0.1.0`.
   - 5b, the semver check against the tag: open. No tag exists to measure from.
   - 5c, no proposed break: open. No release review under milestone 1129 has read the interface of `master_boot_record` yet.

## The mutation run

The full mutation run reads red too, and [partsfoundry/master_boot_record#3](https://github.com/partsfoundry/master_boot_record/issues/3) tracks it. No soak end condition asks for that run, so the weekly failure holds condition 2.
