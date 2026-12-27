# P2: may follow

An appendix to [the milestone](../1342-master-boot-record-release-review.md).

## P2-1. No public constructor builds an entry or a record

Verified in source.
Once P0-1 closes the fields, `PartitionEntry` has only `Default` and `MasterBootRecord` has only
`parse`; a caller cannot build a non-empty entry from its three values or a record from four
entries. `hadris-part` offers `MbrEntry::new`, `mbrman` offers `MBRPartitionEntry::from_bytes` and
`MBRHeader::new`, `mbrs` offers `PartInfo::try_from_lba`, and `mbr-nostd` offers
`PartitionTableEntry::new`. Change: after 0.1.0, add additive constructors with provisional names,
such as `PartitionEntry::new(kind, first_logical_block_address, logical_block_count)` and
`MasterBootRecord::new(entries)`. Door: two-way (an addition). Effort: S.

## P2-2. No iterator over used partitions

Verified in source (C-ITER, C-ITER-TY).
`MasterBootRecord` exposes its four entries, and a caller filters with `is_used`. `hadris-part`
offers `Partitions`, `mbrman` offers `iter` and `iter_mut`, and `mbrs` offers an array of
`Option<PartInfo>`. Change: after 0.1.0, add an additive iterator over the used entries with a
named iterator type and a provisional name. Door: two-way (an addition). Effort: S.

## P2-3. No writer for a partition entry or a record

Verified in source.
The crate writes and validates a protective MBR and cannot encode a `PartitionEntry` to its 16 bytes
or a `MasterBootRecord` to its 512 bytes. `mbrman` has `to_bytes` on both types, `mbr-nostd` has
`serialize`, `mbrs` has `TryFrom` into `[u8; 16]` and `[u8; 512]`, and `hadris-part` writes a table
to a block device. A stranger that edits or creates an ordinary partition table uses a comparator.
Change: after 0.1.0, add additive byte encoders with provisional names and proofs. Door: two-way (an
addition). Effort: L.
