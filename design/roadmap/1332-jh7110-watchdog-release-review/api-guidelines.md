# The API Guidelines checklist

An appendix to [the milestone](../1332-jh7110-watchdog-release-review.md), giving a verdict on each
of the 54 items of the [Rust API Guidelines checklist](https://rust-lang.github.io/api-guidelines/checklist.html)
for `partsfoundry/jh7110_watchdog` at `0157be70`. A finding named in a row is the block's.

| code | verdict | why |
|---|---|---|
| C-CASE | met | `ClocksAndResets`, `DiscoverErrorKind`, `arm_sequence` and `CORE_CLOCK_HERTZ` |
| C-CONV | not applicable | no conversion method |
| C-GETTER | met | `plan` and `kind`, with no `get_` prefix |
| C-ITER | not applicable | no collection type; sequences return fixed arrays |
| C-ITER-TY | not applicable | no iterator type |
| C-FEATURE | not applicable | no features |
| C-WORD-ORDER | met | `COMPATIBLE_` leads its constants, and names end `_seconds`, `_tenths`, `_hertz` and `_address` |
| C-COMMON-TRAITS | not met | five value types have no `Hash`, and `DiscoverError` has no `Copy` (P1-3) |
| C-CONV-TRAITS | not applicable | no conversion between own types |
| C-COLLECT | not applicable | no collection |
| C-SERDE | not applicable | no serialized form |
| C-SEND-SYNC | met | every public type is plain data, so `Send` and `Sync` |
| C-GOOD-ERR | not met | both error types implement `Display` and `core::error::Error`, but an over-long node and a specifier that is not a SYS-domain step are flags inside `Ok` (P0-2) |
| C-NUM-FMT | not applicable | no numeric type of its own |
| C-RW-VALUE | not applicable | no reader or writer over a caller buffer |
| C-EVOCATIVE | not applicable | no macro |
| C-MACRO-ATTR | not applicable | no macro |
| C-ANYWHERE | not applicable | no macro |
| C-MACRO-VIS | not applicable | no macro |
| C-MACRO-TY | not applicable | no macro |
| C-CRATE-DOC | not met | the crate page gives no example (P1-2) |
| C-EXAMPLE | not met | ten of eleven public functions have no example (P1-2) |
| C-QUESTION-MARK | not met | the README example calls `expect`, and the `discover` example matches and panics (P1-2) |
| C-FAILURE | met | `load_for` and `discover` each have an `# Errors` section, and no public function panics |
| C-LINK | met | items link to each other and to their sources |
| C-METADATA | not met | no `documentation` key and no `include` list (P1-1) |
| C-RELNOTES | met | `CHANGELOG.md` has a section for 0.2.0-pre.1, 0.1.0 and 0.1.0-pre.1 |
| C-HIDDEN | met | nothing is `doc(hidden)`; the tests and proofs stay private |
| C-SMART-PTR | not applicable | no smart pointer |
| C-CONV-SPECIFIC | not applicable | no conversion between types |
| C-METHOD | met | `plan` and `kind` are methods; the sequence and timing functions act on plain words with no receiver type |
| C-NO-OUT | met | no out-parameter |
| C-OVERLOAD | not applicable | no operator |
| C-DEREF | not applicable | no `Deref` |
| C-CTOR | not applicable | no public constructor function; `discover` finds a value rather than constructing one |
| C-INTERMEDIATE | met | `Access` holds one step, and `discover` returns a structured `Discovered` |
| C-CALLER-CONTROL | met | the caller maps the window, owns the tree and walks each sequence |
| C-GENERIC | not applicable | no generic parameter in the interface |
| C-OBJECT | not applicable | no trait |
| C-NEWTYPE | met | `Access`, `LoadError`, `DiscoverErrorKind` and `ClocksAndResets` are distinct types, and identifiers come typed from `jh7110_clock_and_reset` |
| C-CUSTOM-TYPE | met | `Access` is an enum of the three access kinds, and `ClocksAndResets` holds the steps |
| C-BITFLAG | met | `CONTROL_ENABLE` and `CONTROL_RESET_ENABLE` are `u32` constants of the word's width |
| C-BUILDER | not applicable | no type with many optional parts |
| C-VALIDATE | met | `load_for` refuses zero and overflow, and `discover` refuses the malformed nodes its `# Errors` section lists; it does not read a second `reg` region |
| C-DTOR-FAIL | not applicable | no destructor |
| C-DTOR-BLOCK | not applicable | no destructor |
| C-DEBUG | met | every public type derives `Debug` |
| C-DEBUG-NONEMPTY | met | each output names its type and fields |
| C-SEALED | not applicable | no trait |
| C-STRUCT-PRIVATE | not met | `Discovered` has four public fields; `ClocksAndResets` has two, which leave under P0-2 (P0-3) |
| C-NEWTYPE-HIDE | met | `ClocksAndResets` keeps its step array private and `DiscoverError` its cause |
| C-STRUCT-BOUNDS | not applicable | no generic struct |
| C-STABLE | not met | the interface names types from `device_tree_blob` 0.2.0 and `jh7110_clock_and_reset` 0.1.0, both 0.x (P2-1) |
| C-PERMISSIVE | met | MIT OR Apache-2.0, with both texts at the crate root |

Totals: 20 met, 8 not met, 26 not applicable.
