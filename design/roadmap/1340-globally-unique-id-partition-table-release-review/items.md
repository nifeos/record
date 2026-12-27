# The P0 and P1 items

An appendix to [the milestone](../1340-globally-unique-id-partition-table-release-review.md). Effort
is XS (under half a day), S (half a day), M (a day or two) or L (longer). P0 changes a public item
0.1.0 would freeze. P1 lands before the first release.

## P0: the 0.1.0 interface

### P0-1. `Header` and `Entry` expose decoded fields

Verified in source.
`header::Header` has nine public fields and `entry::Entry` has six, with no accessors.
`Header::decode`, `Entry::decode` and `PartitionTable::get` read bytes into both types. The
documentation standard's rule "Decoded input has accessors, not public fields" (D5 of
[1211](../1211-pci-configuration-space-release-review.md) and D3 of
[1210](../1210-static-elf-release-review.md)) requires private fields with one accessor for each
value. A decoded format grows and reinterprets its values, and a public field cannot become private
after 0.1.0. `gptman`'s `GPTHeader` and `GPTPartitionEntry` expose public fields too;
`gpt_disk_types` exposes its raw `GptHeader` and `GptPartitionEntry` fields; `hadris-part` keeps
`GptEntry`'s fields private behind accessors. Change: make every field of `Header` and `Entry`
private and add const accessors named for the fields. On `Header` they are
`my_logical_block_address()`, `alternate_logical_block_address()`,
`first_usable_logical_block_address()`, `last_usable_logical_block_address()`, `disk_guid()`,
`entry_array_logical_block_address()`, `entry_count()`, `entry_size_bytes()` and
`entry_array_crc()`. On `Entry` they are `type_guid()`, `unique_guid()`,
`first_logical_block_address()`, `last_logical_block_address()`, `attributes()` and `name()`.
`Entry` is also what a caller builds for `create`, so add
`Entry::with_attributes(self, attributes: u64) -> Entry`. A caller-built `Header` has no
constructor after this change; `decode` or a `PartitionTable` produces one. Door: settled by the
documentation standard (recorded as D1). Effort: S.

### P0-2. `Span` exposes public fields

Verified in source.
`span::Span` has public `first_block`, `blocks` and `offset` fields. A caller can build a span
whose `offset` lies past the buffer or whose `blocks` is zero, and a later field breaks every
literal. It is a computed value rather than decoded input, so the decoded-input rule does not
settle it. `gpt_disk_types` keeps `GptPartitionEntryArray`'s layout and storage private behind
accessors. Change: make the fields private with const accessors `first_block()`, `blocks()` and
`offset()`, or another choice of D2. Door: one-way (D2). Recommend private fields with const
accessors. Effort: XS.

### P0-3. Fallible value queries answer `Option`

Verified in source.
`Span::covering` returns `Option<Span>` and answers `None` for a zero transfer size, a zero
length, a last-byte addition or block-count addition that overflows a `u64`, and an offset past
`usize::MAX` on a 32-bit host. `Span::buffer_size_bytes` returns `Option<usize>` for a
multiplication that overflows a `u64`, for an answer that does not fit a `usize`, and, without
refusing it, answers `Some(0)` for a transfer size of zero. `Entry::blocks`
returns `Option<u64>` for a last LBA below the first and for a count that overflows a `u64`. Rule 1
of §329 (one error convention for the library crates) reserves `Option` for an absence with one
cause and makes an input that decides a refusal a `Result`. `gptman` 3.1.1 returns `Result<u64>`
from `GPTPartitionEntry::size` for the reversed range; `gpt_disk_types` answers `Option` from its
layout arithmetic, which is its weaker side. Change: `Span::covering` returns
`Result<Span, SpanError>` and `Span::buffer_size_bytes` returns `Result<usize, SpanError>`.
`Span::buffer_size_bytes` also refuses a `transfer_size_bytes` of zero with `ZeroTransferSize`,
which `Span::covering` already refuses and which closes the gap. The two functions therefore share
`ZeroTransferSize`, so one `SpanError` covers both under rule 8 of §329. Make
`SpanError` a `#[non_exhaustive]` enum that derives `Clone`, `Copy`, `PartialEq`, `Eq` and `Debug`
and implements `Display` and `core::error::Error`. Give it one unit variant per cause:
`ZeroTransferSize`, `ZeroLength`, `RangeOverflow`, `BlockOverflow`, `OffsetPastUsize`,
`BufferOverflow` and `BufferTooLarge`. `Entry::blocks` returns `Result<u64, EntryRangeError>`, with
a `#[non_exhaustive]` `EntryRangeError` enum of `EndsBeforeStart` and `SizeOverflow`. Give that
enum the same traits and add an `# Errors` section to each function. Door: settled by §329 rule 1
(recorded as D3). Effort: S.

### P0-4. `Error` folds distinct causes into one variant

Verified in source.
Rule 5 of §329 gives each cause its own variant with its data in named fields. `BlockSize(usize)`
answers for a block under 512 bytes, one over 4096 and one that is not a power of two.
`HeaderSize(u32)` answers for a size under 92 and one past the block. `EntryBytes(u32)` answers
for an entry size under 128 and one that is not a multiple of 8. `EntryCount(u32)` answers for a
zero count and for an array whose byte size overflows. `EntryArrayShape { have }` answers for a
buffer under one entry, one that is not a whole number of 128-byte entries and one holding more
than `u32::MAX` entries. `TableOverlapsUsable` answers for several causes. A zero block count
reaches it in `parse_backup`. Address arithmetic that overflows reaches it in `parse_backup` and
`checked`. So do a primary entry array at or below LBA 1, a primary table that intrudes on the
usable range, a usable range that reaches the backup array, and a backup array that runs into the
backup header. The usable range reaches the backup array where `checked` refuses
`last_usable_logical_block_address >= block_count - backup_reserved`, and where `parse_backup`
refuses `entry_array_logical_block_address <= last_usable_logical_block_address`; both name one
cause. `parse_backup` refuses the backup array that runs into the backup header where
`array_end > backup.my_logical_block_address`. A disk with fewer blocks than the backup array and
header need reaches it too. `NameTooLong` answers for an input name over 36 UTF-16 units in
`with_name` and for an output buffer too small in `name_utf8`. `gpt_disk_types` and `gptman`
each give a distinct error variant or error type to a distinct cause. Change: split each cause
onto its own variant, with named fields holding its values. Split block size into too small, too
large and not a power of two. Split header size into too small and past the block. Split entry
bytes into too small and not a multiple of 8. Split entry count into zero and overflow. Split
entry-array shape into too short, not a whole entry and too many entries. Split the table causes
into zero block count, address overflow, entry array at or below LBA 1, primary table overlap,
usable range reaching the backup array, and disk shorter than the backup. A backup array that
runs into the backup header gets its own variant. Rule 8 of §329 splits an enum when its entry
points share no variant. `Entry::with_name` and `Entry::name_utf8` share no variant with the
table's entry points or with each other: `with_name` refuses an input name over 36 UTF-16 units
and `name_utf8` refuses an output buffer too small. Give each function its own `#[non_exhaustive]`
error type with the same traits as `Error`, `Display` and `core::error::Error`: `EntryNameError`,
with the one unit variant `NameTooLong`, for `with_name`; and `EntryNameBufferError`, with the one
unit variant `NameBufferTooSmall`, for `name_utf8`, in place of `Error::NameTooLong`.
`PartitionTable::check_disk_size` returns only `DiskSize`, which no other entry point returns.
Give it a new `#[non_exhaustive]` struct `DiskSizeError` with `header_blocks: u64` and
`device_blocks: u64` fields, the same traits, `Display` and `core::error::Error`, in place of
`Error::DiskSize`. Rule 6
of §329 asks a refusal with a position for its byte offset, so `PartitionRange`,
`PartitionOutsideUsable` and `PartitionsOverlap` each gain a named `offset` field beside the entry
index. For an overlap it is the offset of the second entry. `Revision(u32)` has one cause and
holds a raw value in a tuple variant, so it becomes `Revision { found: u32 }`. [The names
appendix](provisional-names.md) gives the field names of the new variants.
Door: settled by
§329 rules 5, 6 and 8 (recorded as D4). Effort: S.

### P0-5. Named-field variants of `Error` are exhaustive

Verified in source.
`Error` is `#[non_exhaustive]`, but none of its named-field variants is: `HeaderCrc`,
`EntryArrayLen`, `EntryArrayShape`, `EntryArrayCrc`, `NotPrimary`, `NotBackup`, `UsableRange`,
`PartitionRange`, `PartitionOutsideUsable`, `PartitionsOverlap`, `DiskTooSmall` and
`TooManyPartitions`. Rule 4 of §329 makes each variant with named fields `#[non_exhaustive]` too,
so a later field does not break a caller that matches or builds it. The same applies to every named
field variant P0-4 adds. `DiskSize` also has named fields; P0-4 covers it with `DiskSizeError`.
Change: add `#[non_exhaustive]` to each named-field variant. Door: settled
by §329 rule 4 (recorded as D4). Effort: XS.

### P0-6. Table methods accept a block of another size

Verified in source.
`Header::encode_into` checks only that the block is an accepted size.
`PartitionTable::write_primary_header` and `write_backup_header` forward to it without comparing
`block.len()` with `self.block_size_bytes`. `write_protective_master_boot_record`,
`check_protective_master_boot_record` and `check_backup` likewise read or write a block without a
size comparison. `check_backup` decodes a backup block of any accepted size. A table created for
512-byte blocks therefore writes its header into a 4096-byte block without error, and its geometry
stays the geometry for 512-byte blocks. `gpt_disk_io`'s `Disk` clips the buffer to the device's
block size and returns `BufferTooSmall`. `hadris-part` gives a mismatched block size its own
`Detail::BlockSize`. Change: refuse a block whose length differs from `self.block_size_bytes` in
the five table methods, with a new `Error` variant that names the table's size and the block's,
and list it under `# Errors`. Door: settled by the documentation standard, "A close call takes the
stricter option" (recorded as D5). Effort: S.

### P0-7. Public names wait on the names round under the units rule

Verified in source and the package.
`Span::buffer_size_bytes` carries `Name: provisional, minted 2026-12-09 (UTC)` in `src/span.rs`.
The commit `nifeos/nife@f630ab119e` (2026-12-09 UTC, nifeos/nife#4637) renamed `Header::entry_bytes`
to `Header::entry_size_bytes` and `PartitionTable::block_bytes` to `PartitionTable::block_size_bytes`,
with `create`'s `block_bytes` parameter alike. Their `Name:` blocks still read
`ratified 2026-11-20` in `src/header.rs` and `src/table.rs`. The cleared package
[`notes/crate-reviews/globally-unique-id-partition-table.md`](../../../notes/crate-reviews/globally-unique-id-partition-table.md)
ratified the earlier spellings on 2026-11-20 (UTC), in rows 6 and 7 of its name table, and no ruling
names the new spellings. [The naming guide](../../naming.md#units) says a logical block is
`logical_block_size_bytes` everywhere and puts a quantity word before `_bytes`.
`Span::buffer_size_bytes` and `Header::entry_size_bytes` comply. `PartitionTable::block_size_bytes`
breaks the logical-block rule, as the method's own documentation ("the logical block size") shows.
`non_volatile_memory_express` made the same rename.
The units rule also reopens names the package ratified on 2026-11-20 (UTC) before that rule.
Among them are `Error::EntryArrayLen`, the fields `need` and `have` of `EntryArrayLen`, the field `have`
of `EntryArrayShape`, the field `need` of `Error::DiskTooSmall`, the parameters `byte_offset` and
`len` of `Span::covering`, and the parameter `len` of `is_block_size_ok`. `DiskTooSmall::need`
counts blocks, so it takes a block noun and no byte unit. `EntryArrayLen` also breaks the rule for
a length name. P0-4 adds `EntryArrayTooShort` for a `create` buffer under one entry, which a
reader would confuse with `EntryArrayLen` for a `parse` buffer that is too short.
The guide's count rule asks a count of things to name the things, so the same applies to the
fields `header` and `device` of `Error::DiskSize`, which count blocks, and `given` and `room` of
`Error::TooManyPartitions`, which count partitions and entries. The guide also moves names that
follow a renamed thing with it. `Error::EntryBytes` and `BackupMismatch::EntryBytes` kept the old
word when the header field became `entry_size_bytes`, and row 6 of the package's name table
ratified the three together.
[The names appendix](provisional-names.md) gives each of these names and its replacement.
A parameter name is no part of a Rust signature; the variant fields are what 0.1.0 freezes.
The accessor `Span::offset()` of P0-2 keeps its spelling, because §329 rule 6 names a byte offset
`offset`.
Change: hold all these names for the names round of D8, and mark the two stale `Name:` blocks
provisional. Recommend keeping `Span::buffer_size_bytes` and `Header::entry_size_bytes`, and
renaming `PartitionTable::block_size_bytes` to `logical_block_size_bytes`, with `create`'s
parameter renamed alike. Recommend the replacements in
[the names appendix](provisional-names.md), which are provisional for D8. The renames change
public items 0.1.0 would freeze, so this is a P0 item and waits for the ruling of D8 before it
lands. Door: one-way naming (D8). Effort: XS.

## P1: before the first release

### P1-1. The value types derive no `Hash`

Verified in source (C-COMMON-TRAITS).
`Header`, `Entry` and `Span` derive `Debug`, `Clone`, `Copy`, `PartialEq` and `Eq`, and no `Hash`.
Every field they hold is `Hash`: `Uuid`, integers, `[u16; NAME_UNITS]` and `[u8; 16]`.
`gpt_disk_types` derives `Hash`, `Ord` and `PartialOrd` on its value types, and `gptman`'s
`GPTHeader` derives `Clone`, `PartialEq` and `Eq`. A caller cannot key a map by a decoded header
or entry here. Change: derive `Hash` on `Header`, `Entry` and `Span`. Door: two-way, because the
impls are additive. Effort: XS.

### P1-2. The documentation lacks examples and `# Errors` sections

Verified in source (C-CRATE-DOC, C-EXAMPLE, C-QUESTION-MARK, C-FAILURE).
The crate page in `src/lib.rs` has no code example. The crate includes the README only under
`#[cfg(doctest)]`, so docs.rs does not show it. Two public items carry an `# Examples` section,
`PartitionTable::parse` and `PartitionTable::create`. The `span` module's example uses `unwrap`
on an `Option`. Only `master_boot_record::write` and `validate` carry an `# Errors` section. The
other sixteen fallible public functions describe their failures only in prose. They include
`Header::decode`, `Header::encode_into`, `Entry::with_name`, `Entry::name_utf8`,
`PartitionTable::parse_backup`, `check_backup`, `check_disk_size` and the write methods. Rule 8 of
§329 asks each fallible function's `# Errors` section to list the variants it returns. The doc
comment on `is_block_size_ok` says block size is never a parameter in the crate's API, while
`PartitionTable::create` takes `block_size_bytes`. A caller also passes a block slice to parse,
write and check. `gptman` gives `size` and `range` an `# Errors` section and examples, and
`gpt_disk_types` puts examples on its crate page. Change: add a crate-level example, an `# Examples`
section on the public items a caller starts from, and `?` in every example that returns `Result`
or `Option`. Add an `# Errors` section on each fallible function that lists the variants it
returns. Correct the sentence on `is_block_size_ok`. Door: two-way. Effort: S.

### P1-3. The package ships repository files and names no documentation URL

Verified by `cargo package --list` (C-METADATA).
The manifest has no `include` list and no `documentation` key. `cargo package --list` names 78
files. They include `.githooks/` (5), `.github/` (21), `docs/` (3), `falsifications/` (17),
`CODEOWNERS`, `CONTRIBUTING.md`, `SECURITY.md`, `_typos.toml`, `deny.toml`, `rustfmt.toml`,
`Cargo.toml.orig` and `.gitignore`. `gptman` carries an `include` list that keeps the repository's
own files out. Change: keep the source, tests, falsification patches, README, changelog and two
licenses by adding an `include` list with `/src/**`, `/tests/**`, `/falsifications/**`,
`/README.md`, `/CHANGELOG.md`, `/LICENSE-APACHE` and `/LICENSE-MIT`. Add
`documentation = "https://docs.rs/globally_unique_id_partition_table"`. Door: two-way. Effort: XS.

### P1-4. The wrapped errors are not chained

Verified in source (C-GOOD-ERR).
`impl core::error::Error for Error {}` leaves `source` at `None`. `Error::MasterBootRecord` prints
`the protective MBR is wrong: {p}` while it wraps the dependency's `MasterBootRecordError`.
`BackupMismatch` implements `Debug`, `Display`, `Clone`, `Copy`, `PartialEq` and `Eq`, and not
`core::error::Error`. Rule 2 of §329 requires every public error type to implement
`core::error::Error`. Rule 3 requires an error that wraps another to return it from `source` and
leave it out of `Display`. `gpt_disk_types`'s error enums implement `core::error::Error`, and
`uguid`'s does too. Change: implement `core::error::Error` for `BackupMismatch`. Implement `source`
on `Error` for the `Backup` and `MasterBootRecord` variants, returning the wrapped value. Remove
the wrapped text from both `Display` arms. Rule 10 of §329 ends an error type's name in `Error`,
so `BackupMismatch` becomes `BackupMismatchError`, provisional for D8. Each of its messages becomes
a full statement, such as `the backup header has a different FirstUsableLBA`. Door: settled by
§329 rules 2, 3 and 10 (recorded as D7). Effort: XS.
