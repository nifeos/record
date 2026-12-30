# The names

An appendix to [the milestone](../1340-globally-unique-id-partition-table-release-review.md). It
lists the names the review replaces and adds.

[The block](../1340-globally-unique-id-partition-table-release-review.md#names) says which names
stand. The names round of 2026-12-27 (UTC) ratified the names D8 replaces and adds. The
rulings of 2026-12-28 (UTC) ratified the four D6 newtype names `LogicalBlockAddress`,
`BlockSize`, `ByteOffset` and `ByteLength`, their `new` constructors and the four accessors
`LogicalBlockAddress::get()`, `BlockSize::size_bytes()`, `ByteOffset::offset_bytes()` and
`ByteLength::length_bytes()`. The ruling of 2026-12-28 (UTC) at comment 8137597422 dropped
`SpanError::OffsetPastUsize` before the first release, replacing its earlier ratification. The
names of the P2-3 addition below remain provisional for that later addition.

D8 keeps `Span::buffer_size_bytes`, `Header::entry_size_bytes`, `Span::offset()` and the
`transfer_size_bytes` parameter of `Span::covering` and `Span::buffer_size_bytes`. It renames
`PartitionTable::block_size_bytes` and `create`'s parameter to `logical_block_size_bytes`. The
accessor `Span::offset()` keeps its spelling under rule 6 of §329 (one error convention for the
library crates).

The names D8 replaces are:

- `EntryArrayTruncated` and its fields `needed_bytes` and `supplied_length_bytes`, in place of
  `Error::EntryArrayLen { need, have }`.
- `supplied_length_bytes`, in place of the `have` field of `Error::EntryArrayShape`.
- `needed_blocks`, in place of the `need` field of `Error::DiskTooSmall`.
- `offset_bytes`, in place of the `byte_offset` parameter of `Span::covering`.
- `length_bytes`, in place of the `len` parameter of `Span::covering`.
- `logical_block_size_bytes`, in place of the `len` parameter of `is_block_size_ok`.
- `header_blocks` and `device_blocks`, in place of the `header` and `device` fields of
  `Error::DiskSize`.
- `supplied_partitions` and `maximum_entries`, in place of the `given` and `room` fields of
  `Error::TooManyPartitions`.
- `BackupMismatchError::EntrySize`, in place of `BackupMismatch::EntryBytes`.

The accessors P0-1 and P0-2 add take the field spellings, and only their use as accessors is new.
`entry_size_bytes()` is the replacement spelling of P0-7; the rest reuse ratified spellings.

- `Header`: `my_logical_block_address()`, `alternate_logical_block_address()`,
  `first_usable_logical_block_address()`, `last_usable_logical_block_address()`, `disk_guid()`,
  `entry_array_logical_block_address()`, `entry_count()`, `entry_size_bytes()` and
  `entry_array_crc()`.
- `Entry`: `type_guid()`, `unique_guid()`, `first_logical_block_address()`,
  `last_logical_block_address()`, `attributes()` and `name()`.
- `Span`: `first_block()`, `blocks()` and `offset()`.

P0-1 adds one builder method for a caller-built entry:

- `Entry::with_attributes(self, attributes: u64) -> Entry`.

The refusals P0-3 move to errors add two error types and their variants:

- `SpanError`: `ZeroTransferSize`, `ZeroLength`, `RangeOverflow`, `BlockOverflow`,
  `BufferOverflow` and `BufferTooLarge`.
- `EntryRangeError`: `EndsBeforeStart` and `SizeOverflow`.

The splits of P0-4 and the refusal of P0-6 add these error types and variants:

- `EntryNameError`, with `NameTooLong`, in place of `Error::NameTooLong`, for `Entry::with_name`.
- `EntryNameBufferError`, with `NameBufferTooSmall`, for `Entry::name_utf8`.
- `DiskSizeError`, a `#[non_exhaustive]` struct with `header_blocks: u64` and `device_blocks: u64`,
  in place of `Error::DiskSize`.
- In place of `Error::BlockSize`: `BlockSizeTooSmall`, `BlockSizeTooLarge` and
  `BlockSizeNotPowerOfTwo`.
- In place of `Error::Revision(u32)`: `Revision { found: u32 }`.
- In place of `Error::HeaderSize`: `HeaderSizeTooSmall` and `HeaderSizePastBlock`.
- In place of `Error::EntryBytes`: `EntrySizeTooSmall` and `EntrySizeNotMultipleOfEight`.
- In place of `Error::EntryCount`: `ZeroEntryCount` and `EntryCountOverflow`.
- In place of `Error::EntryArrayShape`: `EntryArrayTooShort`, `EntryArrayNotWholeEntry` and
  `EntryArrayTooManyEntries`.
- In place of `Error::TableOverlapsUsable`: `ZeroBlockCount`, `AddressOverflow`,
  `EntryArrayAtOrBelowHeader`, `PrimaryTableOverlapsUsable`, `UsableRangeReachesBackup`,
  `DiskShorterThanBackup` and `BackupArrayOverlapsHeader`.
- From P0-6: `BlockSizeMismatch`.
- From P0-4: the `offset` field on `PartitionRange`, `PartitionOutsideUsable` and `PartitionsOverlap`.

The named fields of the new variants are:

- `size_bytes` in `BlockSizeTooSmall`, `BlockSizeTooLarge`, `BlockSizeNotPowerOfTwo`,
  `HeaderSizeTooSmall`, `HeaderSizePastBlock`, `EntrySizeTooSmall` and
  `EntrySizeNotMultipleOfEight`.
- `entry_count` in `EntryCountOverflow`. `ZeroEntryCount` holds no field.
- `supplied_length_bytes` in `EntryArrayTooShort`, `EntryArrayNotWholeEntry` and
  `EntryArrayTooManyEntries`.
- `table_logical_block_size_bytes` and `block_length_bytes` in `BlockSizeMismatch`.

The rename P1-4 makes carries this error type name:

- `BackupMismatchError`, in place of `BackupMismatch`.

The D6 option B addition carries these names, ratified 2026-12-28 (UTC):

- `LogicalBlockAddress`, `BlockSize`, `ByteOffset` and `ByteLength`, with their `new`
  constructors and the accessors `LogicalBlockAddress::get()`, `BlockSize::size_bytes()`,
  `ByteOffset::offset_bytes()` and `ByteLength::length_bytes()`.

The P2-3 later addition carries these names, still provisional:

- `guid::types::BIOS_BOOT`, `guid::types::LINUX_SWAP`, `guid::types::LINUX_ROOT_ARM64` and
  `guid::types::LINUX_LUKS`.
