# The API Guidelines checklist

An appendix to [the milestone](../1340-globally-unique-id-partition-table-release-review.md), giving
a verdict on each of the 54 items of the
[Rust API Guidelines checklist](https://rust-lang.github.io/api-guidelines/checklist.html) for
`partsfoundry/globally_unique_id_partition_table` at `dcf6916`. A finding named in a row is the
block's.

| code | verdict | why |
|---|---|---|
| C-CASE | met | `PartitionTable`, `MINIMUM_BLOCK_BYTES` and `my_logical_block_address` follow the case rules |
| C-CONV | met | `guid::from_disk` and `guid::to_disk`, and `decode` and `encode` on the value types, name each conversion |
| C-GETTER | met | the field accessors carry no `get_` prefix, and `get` is the standard library's checked lookup |
| C-ITER | met | `PartitionTable::partitions` returns an iterator with the standard adapters |
| C-ITER-TY | not applicable | no named iterator type |
| C-FEATURE | not applicable | no features |
| C-WORD-ORDER | met | `MINIMUM_BLOCK_BYTES`, `ENTRY_ARRAY_BYTES` and `NameTooLong` keep the modifier before the noun |
| C-COMMON-TRAITS | not met | `Header`, `Entry` and `Span` derive no `Hash` (P1-1) |
| C-CONV-TRAITS | not applicable | no conversion between the crate's own value types |
| C-COLLECT | not applicable | no collection type; the entry array is a borrowed slice |
| C-SERDE | not applicable | the on-disk bytes are UEFI's format, reached through `decode` and `encode` |
| C-SEND-SYNC | met | every public type is plain data over integers, `Uuid` and slices |
| C-GOOD-ERR | not met | `Error` folds causes, its named-field variants are exhaustive, `BackupMismatch` is no `Error`, `source` is empty, and `Span` and `Entry::blocks` answer `Option` (P0-3, P0-4, P0-5, P1-4) |
| C-NUM-FMT | not applicable | no numeric type of its own |
| C-RW-VALUE | not applicable | no reader or writer type; the caller owns the bytes |
| C-EVOCATIVE | not applicable | no macro |
| C-MACRO-ATTR | not applicable | no macro |
| C-ANYWHERE | not applicable | no macro |
| C-MACRO-VIS | not applicable | no macro |
| C-MACRO-TY | not applicable | no macro |
| C-CRATE-DOC | not met | the crate page has no example (P1-2) |
| C-EXAMPLE | not met | only `PartitionTable::parse` and `PartitionTable::create` carry examples (P1-2) |
| C-QUESTION-MARK | not met | the `span` module example calls `unwrap` on an `Option` (P1-2) |
| C-FAILURE | not met | sixteen fallible functions have no `# Errors` section (P1-2) |
| C-LINK | met | items link to each other and to the UEFI fields through `#[doc(alias)]` |
| C-METADATA | not met | the manifest has no `include` list and no `documentation` key; the package ships 78 files (P1-3) |
| C-RELNOTES | met | `CHANGELOG.md` has a `0.1.0-pre.1` section |
| C-HIDDEN | met | the proofs and tests stay private; nothing is `doc(hidden)` |
| C-SMART-PTR | not applicable | no smart pointer |
| C-CONV-SPECIFIC | not applicable | no conversion between types |
| C-METHOD | met | the operations on the value types are methods; the free functions act on bytes, a GUID or the MBR block |
| C-NO-OUT | met | the caller's buffers are the no-allocator form, and each call returns its count or refusal |
| C-OVERLOAD | not applicable | no operator |
| C-DEREF | not applicable | no `Deref` |
| C-CTOR | met | `Header::decode`, `Entry::decode`, `Entry::new`, `PartitionTable::parse`, `PartitionTable::create` and `Span::covering` construct the values |
| C-INTERMEDIATE | met | `Header`, `Entry`, `Span` and `PartitionTable` expose the decoded values and geometry a caller holds |
| C-CALLER-CONTROL | met | the caller owns every byte slice, the block size, the partition list and the output buffers |
| C-GENERIC | not applicable | no generic type parameter; `PartitionTable` carries a lifetime only |
| C-OBJECT | not applicable | no trait |
| C-NEWTYPE | not met | block addresses, byte offsets and block sizes are bare `u64` and `usize` (P2-2) |
| C-CUSTOM-TYPE | not met | `Entry::new` takes two adjacent `u64` addresses and `Span::covering` three adjacent `u64` values (P2-2) |
| C-BITFLAG | met | `ATTRIBUTE_REQUIRED_PARTITION`, `ATTRIBUTE_NO_BLOCK_IO_PROTOCOL` and `ATTRIBUTE_LEGACY_BIOS_BOOTABLE` are typed `u64` constants for the attribute word |
| C-BUILDER | not applicable | no type with many optional parts |
| C-VALIDATE | not met | the table writes and checks accept a block of another size (P0-6), and fallible value queries fold bad input into `None` (P0-3) |
| C-DTOR-FAIL | not applicable | no destructor |
| C-DTOR-BLOCK | not applicable | no destructor |
| C-DEBUG | met | every public type implements `Debug` |
| C-DEBUG-NONEMPTY | met | each `Debug` output names its type and fields |
| C-SEALED | not applicable | no trait |
| C-STRUCT-PRIVATE | not met | `Header`, `Entry` and `Span` expose public fields (P0-1, P0-2) |
| C-NEWTYPE-HIDE | not applicable | no newtype; P2-2 records the choice to keep bare values |
| C-STRUCT-BOUNDS | not applicable | no generic struct with bounds |
| C-STABLE | not met | `MasterBootRecordError` from `master_boot_record` 0.1.0-pre.1 appears in the public API (P2-4) |
| C-PERMISSIVE | met | MIT OR Apache-2.0, with both texts at the crate root |

Totals: 18 met, 12 not met, 24 not applicable.
