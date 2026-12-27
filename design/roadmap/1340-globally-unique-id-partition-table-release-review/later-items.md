# The P2 items

An appendix to [the milestone](../1340-globally-unique-id-partition-table-release-review.md). Each
item is a two-way change or a door the block names.

## P2-1. No public item is `#[must_use]`

Verified in source.
`grep must_use src` finds nothing. A caller can drop the answer of `is_used`, `overlaps`, `blocks`,
`is_block_size_ok`, `Span::covering`, `Span::buffer_size_bytes`, `Header::decode`, `Entry::decode`
or `Entry::encode` without a warning. `gpt_disk_types` marks its constructors and accessors
`#[must_use]`, and `hadris-part` marks `GptEntry` and its methods. Change: add `#[must_use]` to the
pure value-returning functions and the value types that are answers. Door: two-way, an addition.
Effort: XS.

## P2-2. Block addresses and block sizes are bare values

Verified in source.
`Header` and `Entry` hold bare `u64` logical block addresses. `Entry::new` takes two adjacent `u64`
addresses, `PartitionTable::create` takes a bare `usize` block size, and `Span::covering` takes
three adjacent `u64` values for a byte offset, a length and a transfer size. A caller can swap two
arguments of one type and still compile. `gpt_disk_types` wraps block addresses in `Lba` and
`LbaLe` and block sizes in `BlockSize`, and `hadris-part` takes `hadris_storage::BlockSize`.
`gpt` and `gptman`, the two leading comparators, use bare `u64` sector numbers. Change: door D6
settles it. A keeps the bare values for 0.1.0, records the comparator advantage in the crate's
`BUGS` section, and revisits the shape at 1.0. B adds `LogicalBlockAddress`, `BlockSize` and
byte-offset types before 0.1.0. B changes every field, constructor and table method that takes
one. Door: one-way (D6). Effort: M for B, XS for A.

## P2-3. Four named GUID types have no public constant

Verified in source.
`guid::types::name` recognizes `BIOS_BOOT`, `LINUX_SWAP`, `LINUX_ROOT_ARM64` and `LINUX_LUKS`.
Their constants are `pub(crate)`, so a caller cannot name them or build a partition of those types
from the constants. The module publishes six other constants. `gpt_disk_types` exposes five type
constants and `hadris-part` exposes about fifty. Change: make the four constants public, with their
existing spellings. D8 lists them for the names round. Door: two-way, an addition. Effort: XS.

## P2-4. A type of another 0.x crate appears in the interface

Verified in source and the manifest.
`Error::MasterBootRecord` carries `MasterBootRecordError`, a re-export of
`master_boot_record::protective::ValidateError` from version 0.1.0-pre.1, a 0.x crate. `uuid`
1.30.0 is a 1.x type. A 0.1.0 publish would freeze a link to another pre-1.0 crate's type; the
crate's first-publish appendix already records that it publishes after `master_boot_record`.
Change: keep the re-export for 0.1.0, and let the two sister crates restate it at 1.0, or wrap the
variants in a type this crate owns before 0.1.0. Door: two-way for 0.1.0, because 0.x semver
allows a break before the first stable release. Effort: S.
