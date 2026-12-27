# The API Guidelines checklist

An appendix to [the milestone](../1342-master-boot-record-release-review.md), giving a verdict on
each of the 54 items of the [Rust API Guidelines
checklist](https://rust-lang.github.io/api-guidelines/checklist.html) for
`partsfoundry/master_boot_record` at `1ceaeeb`. A finding named in a row is the block's.

| code | verdict | why |
|---|---|---|
| C-CASE | met | `MasterBootRecord`, `PartitionEntry`, `PROTECTIVE_OPERATING_SYSTEM_TYPE`, `ValidateError`, `scratch_logical_block_range` and `first_logical_block_address` follow the case rules |
| C-CONV | not applicable | no `as_`, `to_` or `into_` conversion; `parse` is a constructor and `ValidateError` implements `Display` |
| C-GETTER | met | no `get_` prefix; `PartitionEntry::kind` is a public field and the rule of 2026-12-07 gives it an accessor (P0-1) |
| C-ITER | not applicable | no collection type; the four entries are a fixed array |
| C-ITER-TY | not applicable | no public iterator type; P2-2 asks for one |
| C-FEATURE | not applicable | no features |
| C-WORD-ORDER | met | `PROTECTIVE_OPERATING_SYSTEM_TYPE`, `first_logical_block_address`, `logical_block_count`, `scratch_logical_block_range`, `SizeBlocks` and `ValidateError` put the subject, modifier and kind in order |
| C-COMMON-TRAITS | not met | `MasterBootRecord` and `PartitionEntry` derive `Debug`, `Clone`, `Copy`, `PartialEq` and `Eq` and no `Hash` (P1-1) |
| C-CONV-TRAITS | not applicable | no conversion between the crate's own types; `parse` is a named constructor and the crate owns no I/O |
| C-COLLECT | not applicable | no collection |
| C-SERDE | not applicable | no serialized form as a crate type; the format is raw bytes and the crate owns no I/O |
| C-SEND-SYNC | met | `MasterBootRecord`, `PartitionEntry` and `ValidateError` are plain data, so all are `Send` and `Sync` |
| C-GOOD-ERR | not met | `parse` and `scratch_logical_block_range` answer `Option` for refusals, and `ValidateError` puts data in tuple variants and carries no value on `Signature` (P0-2, P0-3, P0-5) |
| C-NUM-FMT | not applicable | no numeric type of its own; `u32` and `u64` values print with the standard formatters |
| C-RW-VALUE | not applicable | no generic reader or writer over `Read` and `Write`; `write` fills the caller's fixed sector buffer |
| C-EVOCATIVE | not applicable | no macro |
| C-MACRO-ATTR | not applicable | no macro |
| C-ANYWHERE | not applicable | no macro |
| C-MACRO-VIS | not applicable | no macro |
| C-MACRO-TY | not applicable | no macro |
| C-CRATE-DOC | not met | the crate page gives no example (P1-2) |
| C-EXAMPLE | not met | only `parse`, `scratch_logical_block_range` and `write` carry an example among the public items (P1-2) |
| C-QUESTION-MARK | not met | the examples call `unwrap`, and none uses `?` (P1-2) |
| C-FAILURE | not met | `validate`'s `# Errors` section names the order and not its variants, and P0-2 and P0-3 add `Result` entry points that need `# Errors` sections (P1-3) |
| C-LINK | met | items link to each other, to `ValidateError` and to `protective` |
| C-METADATA | not met | the manifest has no `documentation` key and its `include` list omits `CHANGELOG.md` (P1-5) |
| C-RELNOTES | met | `CHANGELOG.md` has a `0.1.0-pre.1` section with a line for each change |
| C-HIDDEN | met | the proof module is private under `cfg(kani)` and nothing is `doc(hidden)` |
| C-SMART-PTR | not applicable | no smart pointer |
| C-CONV-SPECIFIC | not applicable | no conversion between types |
| C-METHOD | met | `MasterBootRecord::parse` and `scratch_logical_block_range`, and the `PartitionEntry` methods, have the natural receiver; `write` and `validate` act on the sector slice they take |
| C-NO-OUT | met | `protective::write` fills the caller's 512-byte sector buffer in place, the guideline's allowed caller-owned buffer reuse |
| C-OVERLOAD | not applicable | no operator |
| C-DEREF | not applicable | no `Deref` |
| C-CTOR | met | `MasterBootRecord::parse` is an associated constructor, and `PartitionEntry` uses `Default` |
| C-INTERMEDIATE | met | `MasterBootRecord` and `PartitionEntry` give the decoded values, and `scratch_logical_block_range` gives the range a caller uses |
| C-CALLER-CONTROL | met | the caller owns the sector buffers, chooses the partition bytes to parse, and decides the scratch range and the write |
| C-GENERIC | not applicable | no generic type parameter |
| C-OBJECT | not applicable | no trait |
| C-NEWTYPE | not met | the scratch range is a bare `(u32, u32)` pair (P0-4) |
| C-CUSTOM-TYPE | met | the parser takes `&[u8; 512]` and the writers take typed sector and block arguments |
| C-BITFLAG | not applicable | no set of flags; `PROTECTIVE_OPERATING_SYSTEM_TYPE` is a single byte constant |
| C-BUILDER | not applicable | no type with many optional parts |
| C-VALIDATE | met | `validate` checks the record, `scratch_logical_block_range` refuses a zero request and no constructor admits an invalid value |
| C-DTOR-FAIL | not applicable | no destructor |
| C-DTOR-BLOCK | not applicable | no destructor |
| C-DEBUG | met | every public type derives `Debug` |
| C-DEBUG-NONEMPTY | met | the derived output names every field, and `ValidateError` and the new error types write a lower-case sentence |
| C-SEALED | not applicable | no trait |
| C-STRUCT-PRIVATE | not met | `MasterBootRecord` and `PartitionEntry` have public fields (P0-1) |
| C-NEWTYPE-HIDE | not met | `MasterBootRecord` and `PartitionEntry` expose their fields instead of hiding them (P0-1) |
| C-STRUCT-BOUNDS | not applicable | no generic struct with bounds |
| C-STABLE | met | no dependencies |
| C-PERMISSIVE | met | MIT OR Apache-2.0, with both texts at the crate root |

Totals: 18 met, 10 not met, 26 not applicable.
