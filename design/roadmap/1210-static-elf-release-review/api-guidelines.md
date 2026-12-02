# The API Guidelines checklist

An appendix to [the milestone](../1210-static-elf-release-review.md), giving a verdict on each
of the 54 items of the [Rust API Guidelines checklist](https://rust-lang.github.io/api-guidelines/checklist.html)
for `partsfoundry/static_elf` at `22e5eb79`. A finding named in a row is the block's.

| code | verdict | why |
|---|---|---|
| C-CASE | met | `PageBytes`, `parse_for_machine`, `MACHINE_X86_64` |
| C-CONV | met | `NoteSegments::from_head` is a constructor, and no function claims an `as_`, `to_` or `into_` cost it does not have |
| C-GETTER | met | `Elf::entry` and `PageBytes::get`, as `NonZero::get`, with no `get_` prefix on a field |
| C-ITER | not applicable | no collection type; `segments` is named for what it yields |
| C-ITER-TY | not met | `segments` returns an unnamed `impl Iterator` (P2-1); `NoteSegments` is named |
| C-FEATURE | not applicable | no features |
| C-WORD-ORDER | met | `NoteError`, `MemorySmallerThanFile`, `ProgramHeadersOutOfBounds` |
| C-COMMON-TRAITS | not met | `NoteSegments` and `NoteSearch` derive nothing (P1-4) |
| C-CONV-TRAITS | not applicable | no value type converts to another; `PageBytes::new` follows `NonZero::new` |
| C-COLLECT | not applicable | no collection |
| C-SERDE | not applicable | the types borrow a file and have no serialized form of their own |
| C-SEND-SYNC | met | every public type is `Send` and `Sync`; none holds a pointer or a cell |
| C-GOOD-ERR | not met | both enums implement `Display` and `core::error::Error`, but they are exhaustive (P0-1), merge causes and carry no data (P0-2), and overlap (P0-3) |
| C-NUM-FMT | not applicable | no numeric type of its own beyond `PageBytes`, which is read with `get` |
| C-RW-VALUE | not applicable | no reader or writer; the input is a byte slice |
| C-EVOCATIVE | not applicable | no macros |
| C-MACRO-ATTR | not applicable | no macros |
| C-ANYWHERE | not applicable | no macros |
| C-MACRO-VIS | not applicable | no macros |
| C-MACRO-TY | not applicable | no macros |
| C-CRATE-DOC | not met | the crate page is eight lines that send the reader to the README (P1-6) |
| C-EXAMPLE | not met | `parse_for_machine`, `parse_with`, `Elf::note`, `NoteSearch` and `NoteSegments` have none (P1-6) |
| C-QUESTION-MARK | not met | the two examples that parse call `unwrap` (P1-6) |
| C-FAILURE | not met | seven functions return a `Result` and none has an `# Errors` section (P1-2); no public function panics |
| C-LINK | met | items link to each other and to the constants they test |
| C-METADATA | not met | description, license, repository, readme, keywords and categories are set; `documentation` and an `include` list are not (P1-5) |
| C-RELNOTES | met | `CHANGELOG.md` has one line for the unreleased first version |
| C-HIDDEN | met | nothing is `doc(hidden)`; the test builder and the proofs are private |
| C-SMART-PTR | not applicable | no smart pointer |
| C-CONV-SPECIFIC | not applicable | no conversion between types |
| C-METHOD | met | every operation with a receiver is a method |
| C-NO-OUT | met | no out-parameter; a lookup returns the descriptor it found |
| C-OVERLOAD | not applicable | no operator |
| C-DEREF | not applicable | no `Deref` |
| C-CTOR | met | `Elf::parse` and its two siblings, `PageBytes::new`, `NoteSearch::new`, `NoteSegments::from_head` |
| C-INTERMEDIATE | met | `NoteSegments` and `NoteSearch` expose the two steps of `Elf::note` |
| C-CALLER-CONTROL | met | the parse borrows the caller's bytes and copies none; the caller names the machine and the page size |
| C-GENERIC | met | the input is `&[u8]`, the one form every caller holds |
| C-OBJECT | not applicable | no trait |
| C-NEWTYPE | met | `PageBytes` holds a nonzero power of two; the machine is the specification's own `u16` |
| C-CUSTOM-TYPE | not met | `page_range` returns a bare `(u64, u64)` (P0-5) |
| C-BITFLAG | met | `READABLE`, `WRITABLE` and `EXECUTABLE` are `u32` constants of the field's width, combined with `\|` |
| C-BUILDER | not applicable | no type with many optional parts |
| C-VALIDATE | met | `Elf::parse` checks everything before it returns, and `PageBytes::new` refuses a bad size |
| C-DTOR-FAIL | not applicable | no destructor |
| C-DTOR-BLOCK | not applicable | no destructor |
| C-DEBUG | not met | `NoteSegments` and `NoteSearch` implement no `Debug` (P1-4) |
| C-DEBUG-NONEMPTY | met | each output names its type; `Elf`'s and `Segment`'s print every byte they borrow (P1-1) |
| C-SEALED | not applicable | no trait |
| C-STRUCT-PRIVATE | not met | `Segment` and `NoteSegment` have public fields and cannot grow (P0-4) |
| C-NEWTYPE-HIDE | met | `Elf`, `PageBytes`, `NoteSegments` and `NoteSearch` keep their fields private |
| C-STRUCT-BOUNDS | not applicable | no generic struct |
| C-STABLE | met | no dependencies |
| C-PERMISSIVE | met | MIT OR Apache-2.0 |

Totals: 21 met, 11 not met, 22 not applicable.
