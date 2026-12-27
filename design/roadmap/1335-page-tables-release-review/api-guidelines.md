# The API Guidelines checklist

An appendix to [the milestone](../1335-page-tables-release-review.md), giving a verdict on each
of the 54 items of the
[Rust API Guidelines checklist](https://rust-lang.github.io/api-guidelines/checklist.html) for
`partsfoundry/page_tables` at `9c73395`. A finding named in a row is the block's.

| code | verdict | why |
|---|---|---|
| C-CASE | met | `PageFormat`, `TranslationLookasideBufferFlush`, `DirectMemoryAccessRegion` and `LOW_HALF_MAPPING_END` follow the case rules |
| C-CONV | met | `largest_fitting` and `flags` return their own types, and no function claims a cheap `as_`, `to_` or `into_` conversion |
| C-GETTER | met | `root`, `half`, `address`, `bits` and `size_bytes` carry no `get_` prefix |
| C-ITER | not applicable | no collection type; `Walk::steps` is a slice and `ALL` constants are arrays |
| C-ITER-TY | not applicable | no public iterator type; `next_mapped` is a resumable cursor |
| C-FEATURE | not applicable | no features |
| C-WORD-ORDER | met | `MapError`, `DirectMemoryAccessRegion` and `UnsupportedSize` follow the word order; P0-2 recommends the crate's one error family be named `Error` |
| C-COMMON-TRAITS | not met | value types lack `Hash`, the six format marker types derive no trait, and `PageTable` derives only `Clone` (P1-1) |
| C-CONV-TRAITS | not applicable | no conversion between the crate's own types |
| C-COLLECT | not applicable | no collection type is built |
| C-SERDE | not applicable | page table words and flags have no serialized form here |
| C-SEND-SYNC | met | every public type without a caller closure is plain data; `Mapper` is `Send` and `Sync` when its closures are |
| C-GOOD-ERR | not met | `MapError` is exhaustive (P0-1), is named against rule 10 (P0-2), folds three causes in `WrongHalf` (P0-5), and two device-table constructors answer `Option` for a refusal (P0-7) |
| C-NUM-FMT | not applicable | no numeric type of its own |
| C-RW-VALUE | not applicable | no reader or writer over a caller buffer |
| C-EVOCATIVE | not applicable | no macro |
| C-MACRO-ATTR | not applicable | no macro |
| C-ANYWHERE | not applicable | no macro |
| C-MACRO-VIS | not applicable | no macro |
| C-MACRO-TY | not applicable | no macro |
| C-CRATE-DOC | not met | the crate page gives no example (P1-2) |
| C-EXAMPLE | not met | most public items carry no example (P1-2) |
| C-QUESTION-MARK | not met | the README example calls `unwrap` and no example returns a `Result` with `?` (P1-2) |
| C-FAILURE | not met | eight fallible functions have no `# Errors` section (P1-3); `PageFormat::index` and `AmdVi::table_entry` panic in a debug build for a `level` at or above `LEVELS`, with no `# Panics` section |
| C-LINK | met | items link to each other, to the format types and to the design documents |
| C-METADATA | not met | description, license, repository, readme, keywords and categories are set; `documentation` and an `include` list are not (P1-4) |
| C-RELNOTES | met | `CHANGELOG.md` has a `0.1.0-pre.1` section |
| C-HIDDEN | not met | seven compile-time check constants are public and not hidden (P0-3) |
| C-SMART-PTR | not applicable | no smart pointer |
| C-CONV-SPECIFIC | not applicable | no conversion between own types |
| C-METHOD | met | `MapError` methods and `DirectMemoryAccessRegion::flags` take the receiver; the free functions answer a format, an allocator or a region |
| C-NO-OUT | met | no out-parameter; allocators and invalidators are caller collaborators |
| C-OVERLOAD | not applicable | no operator |
| C-DEREF | not applicable | no `Deref` |
| C-CTOR | not met | `DirectMemoryAccessRegion` has no constructor and is built by literal (P0-4) |
| C-INTERMEDIATE | met | `Walk`, `WalkStep`, `NextMapped` and `TranslationLookasideBufferFlush` expose the intermediate values a caller reports |
| C-CALLER-CONTROL | met | the caller owns the frames, the allocator, the pointer transform and the half; the crate allocates nothing and emits no instruction |
| C-GENERIC | met | the walk is generic over `PageFormat`, the allocator closure, the pointer transform and the address kind |
| C-OBJECT | met | `PageFormat` and `VirtualAddressKind` are compile-time bounds; `VirtualAddressKind` is sealed and no caller needs a trait object |
| C-NEWTYPE | met | `Flags`, `Half`, `PageSize` and the six format types are distinct types; addresses come typed |
| C-CUSTOM-TYPE | met | `Flags` is a capability newtype, `PageSize` and `WalkEnd` are enums, and `NextMapped` is a structured result |
| C-BITFLAG | met | `Flags` is a word of capability bits with named constructors and predicates and no invalid public combination |
| C-BUILDER | not applicable | no type with many optional parts |
| C-VALIDATE | not met | `DirectMemoryAccessRegion` accepts invalid fields by literal (P0-4), and a physical address outside the format's field is masked rather than refused (P0-6) |
| C-DTOR-FAIL | not met | `TranslationLookasideBufferFlush` panics on drop to enforce its obligation; the type's documentation explains the deliberate trade |
| C-DTOR-BLOCK | not applicable | no destructor blocks |
| C-DEBUG | not met | the six format marker types and `PageTable` derive no `Debug` (P1-1) |
| C-DEBUG-NONEMPTY | met | each derived output names its type and fields |
| C-SEALED | not met | `VirtualAddressKind` is sealed; `PageFormat` is open and safe, and the safe `Mapper` methods trust its answers (P0-8) |
| C-STRUCT-PRIVATE | not met | `DirectMemoryAccessRegion`, `WalkStep` and `PageTable` have public fields and cannot grow (P0-4) |
| C-NEWTYPE-HIDE | met | `Flags` keeps its word private behind constructors and predicates; `Mapper`, `Walk` and the flush token keep their fields private |
| C-STRUCT-BOUNDS | met | the bounds on `Mapper` are on the allocator, pointer transform, format and address kind its fields use |
| C-STABLE | not met | the interface names types from `memory_address_kinds` 0.1.0-pre.1 (P2-1) |
| C-PERMISSIVE | met | MIT OR Apache-2.0, with both texts at the crate root |

Totals: 20 met, 15 not met, 19 not applicable.
