# The API Guidelines checklist

An appendix to [the milestone](../1212-jh7110-clock-and-reset-release-review.md), giving a verdict on each
of the 54 items of the [Rust API Guidelines checklist](https://rust-lang.github.io/api-guidelines/checklist.html)
for `partsfoundry/jh7110_clock_and_reset` at `1606151b`. A finding named in a row is the block's.

| code | verdict | why |
|---|---|---|
| C-CASE | met | `DevicePlan`, `gmac0_transmit_parent`, `ENTROPY_BRING_UP` |
| C-CONV | met | `with_parent` and `with_divider` return a changed copy, as the standard library's `with_` methods do |
| C-GETTER | met | `plan` and `fallback`, with no `get_` prefix |
| C-ITER | not applicable | no collection type |
| C-ITER-TY | not applicable | no iterator type; P0-4 asks for one |
| C-FEATURE | not applicable | no features |
| C-WORD-ORDER | met | `COMPATIBLE_` and `MAXIMUM_` lead their constants throughout, and each plan ends `_BRING_UP` |
| C-COMMON-TRAITS | not met | `BringUpReport` has no `PartialEq`, and no value type has `Hash` (P1-4) |
| C-CONV-TRAITS | not applicable | no value type converts to another |
| C-COLLECT | not applicable | no collection |
| C-SERDE | not applicable | register words and plans have no serialized form here |
| C-SEND-SYNC | met | every public type is plain data, so `Send` and `Sync` |
| C-GOOD-ERR | not met | no error type; a refusal is a variant inside `Ok`, a `None` or a flag (P0-4, P0-5) |
| C-NUM-FMT | not applicable | no numeric type of its own |
| C-RW-VALUE | not applicable | no reader or writer; a lookup is a closure taken by value |
| C-EVOCATIVE | not applicable | no macros |
| C-MACRO-ATTR | not applicable | no macros |
| C-ANYWHERE | not applicable | no macros |
| C-MACRO-VIS | not applicable | no macros |
| C-MACRO-TY | not applicable | no macros |
| C-CRATE-DOC | met | the crate page names its sources at pinned commits and explains the two device trees |
| C-EXAMPLE | not met | 18 of 23 public functions appear in no example (P1-2) |
| C-QUESTION-MARK | not met | both examples call `unwrap`, and no example calls a function that returns a `Result` (P1-2) |
| C-FAILURE | met | the three functions that return a `Result` each have an `# Errors` section, and no public function panics |
| C-LINK | met | items link to each other and to their sources |
| C-METADATA | met | description, license, repository, documentation, readme, keywords, categories and an `include` list |
| C-RELNOTES | met | `CHANGELOG.md` has a line for 0.1.0-pre.1; the package leaves the file out (P1-3) |
| C-HIDDEN | met | nothing is `doc(hidden)`; the private identifiers and the proofs stay private |
| C-SMART-PTR | not applicable | no smart pointer |
| C-CONV-SPECIFIC | not applicable | no conversion between types |
| C-METHOD | not met | `is_clock_enabled`, `clock_divider`, `with_parent` and `with_divider` are free functions over a clock word (P0-7) |
| C-NO-OUT | met | no out-parameter |
| C-OVERLOAD | not applicable | no operator |
| C-DEREF | not applicable | no `Deref` |
| C-CTOR | met | `DevicePlan::from_specifiers`, `PowerManagementChipBus::from_nodes` and `without_power_management_chip`, `WindowLocation::from_regions` |
| C-INTERMEDIATE | met | a plan from a tree reports what it skipped and whether the tree or a constant supplied it |
| C-CALLER-CONTROL | met | the caller owns the device-tree reader, the register access and every bound |
| C-GENERIC | met | the lookup is `impl FnMut(u32, &[u8]) -> Result<Option<&[u8]>, E>` |
| C-OBJECT | not applicable | no trait |
| C-NEWTYPE | not met | clock and reset identifiers and the clock word are bare `u32`s (P0-2, P0-7) |
| C-CUSTOM-TYPE | not met | a window is a bare `(u64, u64)`, and `clocks` and `resets` are adjacent `Option<&[u8]>` (P0-3, P0-11) |
| C-BITFLAG | met | `CLOCK_ENABLE` and `CLOCK_MULTIPLEXER_MASK` are `u32` constants of the word's width |
| C-BUILDER | not applicable | no type with many optional parts |
| C-VALIDATE | met | `clock_offset` and `reset_bit` bound every identifier, and a specifier outside the domain never becomes a step |
| C-DTOR-FAIL | not applicable | no destructor |
| C-DTOR-BLOCK | not applicable | no destructor |
| C-DEBUG | met | every public type derives `Debug` |
| C-DEBUG-NONEMPTY | met | each output names its type and fields |
| C-SEALED | not applicable | no trait |
| C-STRUCT-PRIVATE | not met | six structs have public fields and cannot grow (P0-9), and `BringUpReport` has 16 that the caller fills (P0-6) |
| C-NEWTYPE-HIDE | met | `DevicePlan` and `PowerManagementChipBus` keep their step arrays private |
| C-STRUCT-BOUNDS | not applicable | no generic struct |
| C-STABLE | met | no dependencies |
| C-PERMISSIVE | met | MIT OR Apache-2.0 |

Totals: 23 met, 8 not met, 23 not applicable.
