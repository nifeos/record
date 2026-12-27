# The names

An appendix to [the milestone](../1340-globally-unique-id-partition-table-release-review.md). It
lists the names the review holds for the names round or adds as provisional.

[The block](../1340-globally-unique-id-partition-table-release-review.md#names) says which names
stand. One public name is not yet ratified:

- `Span::buffer_size_bytes` (P1-5), which carries `Name: provisional, minted 2026-12-09 (UTC)` in
  `src/span.rs`. The spelling follows the 2026-12-09 naming rule, and D8 recommends keeping it.

The accessors P0-1 and P0-2 add reuse the ratified field spellings, and only their use as accessors
is new:

- `Header`: `my_logical_block_address()`, `alternate_logical_block_address()`,
  `first_usable_logical_block_address()`, `last_usable_logical_block_address()`, `disk_guid()`,
  `entry_array_logical_block_address()`, `entry_count()`, `entry_size_bytes()` and
  `entry_array_crc()`.
- `Entry`: `type_guid()`, `unique_guid()`, `first_logical_block_address()`,
  `last_logical_block_address()`, `attributes()` and `name()`.
- `Span`: `first_block()`, `blocks()` and `offset()`.

P0-1 adds one builder method for a caller-built entry:

- `Entry::with_attributes(self, attributes: u64) -> Entry`.

The refusals P0-3 move to errors add two error types and their variants, provisional for D8:

- `SpanError`: `ZeroTransferSize`, `ZeroLength`, `RangeOverflow`, `BlockOverflow`,
  `OffsetPastUsize`, `BufferOverflow` and `BufferTooLarge`.
- `EntryRangeError`: `EndsBeforeStart` and `SizeOverflow`.

The splits of P0-4 and the refusal of P0-6 add these variants, provisional for D8:

- In place of `Error::BlockSize`: `BlockSizeTooSmall`, `BlockSizeTooLarge` and
  `BlockSizeNotPowerOfTwo`.
- In place of `Error::Revision(u32)`: `Revision { found: u32 }`.
- In place of `Error::HeaderSize`: `HeaderSizeTooSmall` and `HeaderSizePastBlock`.
- In place of `Error::EntryBytes`: `EntryBytesTooSmall` and `EntryBytesNotMultipleOfEight`.
- In place of `Error::EntryCount`: `ZeroEntryCount` and `EntryCountOverflow`.
- In place of `Error::EntryArrayShape`: `EntryArrayTooShort`, `EntryArrayNotWholeEntry` and
  `EntryArrayTooManyEntries`.
- In place of `Error::TableOverlapsUsable`: `ZeroBlockCount`, `AddressOverflow`,
  `EntryArrayAtOrBelowHeader`, `PrimaryTableOverlapsUsable`, `UsableRangeReachesBackup`,
  `DiskShorterThanBackup` and `BackupTableOverlapsUsable`.
- Beside `Error::NameTooLong`: `NameBufferTooSmall`.
- From P0-6: `BlockSizeMismatch`.
- From P0-4: the `offset` field on `PartitionRange`, `PartitionOutsideUsable` and `PartitionsOverlap`.

The rename P1-4 makes carries this error type name, provisional for D8:

- `BackupMismatchError`, in place of `BackupMismatch`.

The additions of P2-3 and the alternatives of D6 carry these names as provisional:

- `guid::types::BIOS_BOOT`, `guid::types::LINUX_SWAP`, `guid::types::LINUX_ROOT_ARM64` and
  `guid::types::LINUX_LUKS` (P2-3).
- `LogicalBlockAddress` and `BlockSize` (P2-2 option B only).
