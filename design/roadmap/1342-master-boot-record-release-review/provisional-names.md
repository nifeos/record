# 1342 appendix: the names

An appendix to [the milestone](../1342-master-boot-record-release-review.md). It lists the names
this review adds or changes, all provisional for the names round of D6.

The names that the ruling of 2026-12-18 (UTC) on
[nifeos/nife#5056](https://github.com/nifeos/nife/pull/5056#issuecomment-7826426917) ratified stand.
The ruling of 2026-12-26 (UTC) on
[partsfoundry/master_boot_record#24](https://github.com/partsfoundry/master_boot_record/issues/24#issuecomment-8081082186)
renames `Problem` to `ValidateError`, and the ruling of 2026-12-26 (UTC) on
[partsfoundry/master_boot_record#26](https://github.com/partsfoundry/master_boot_record/issues/26#issuecomment-8100517379)
renames `ExtraRecord` to `DuplicateRecord`.

The review adds these provisional names:

- `MasterBootRecord::entries`, `PartitionEntry::kind`,
  `PartitionEntry::first_logical_block_address` and `PartitionEntry::logical_block_count`: the
  const accessors of P0-1. The four spellings are ratified as field names; their use as accessors is
  new.
- `SignatureError` and its `found` field and `found()` accessor: the refusal of P0-2.
- `ScratchRange` and its `first_logical_block_address` and `logical_block_count` accessors: the
  range type of P0-4 under D4's recommended A.
- `ScratchRangeError` and its variants `ProtectiveRecord`, `NoPartitions`,
  `NoGapBeforeFirstPartition` and `ZeroLogicalBlocks`, with the `first_logical_block_address` field of
  `NoGapBeforeFirstPartition`: the refusals of P0-3.
- The `found` fields of `ValidateError::Signature`, `ValidateError::StartLogicalBlockAddress` and
  `ValidateError::SizeBlocks`: the data fields of P0-5. `DuplicateRecord` keeps `index`.
- `maximum_logical_blocks`: the renamed parameter of P1-4.

The P2 additions carry provisional names for the same round: constructors on `PartitionEntry` and
`MasterBootRecord` (P2-1), an iterator over used entries (P2-2), and byte encoders on
`PartitionEntry` and `MasterBootRecord` (P2-3).
