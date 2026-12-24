# The API Guidelines checklist

An appendix to [the milestone](../1334-jh7110-clock-and-reset-devices-release-review.md), giving a
verdict on each of the 54 items of the
[Rust API Guidelines checklist](https://rust-lang.github.io/api-guidelines/checklist.html) for
`partsfoundry/jh7110_clock_and_reset_devices` at `bab9ea6`. A finding named in a row is the
block's.

| code | verdict | why |
|---|---|---|
| C-CASE | met | `WindowName`, `SystemTopGroup`, `GMAC1_BRING_UP` and `USED_WINDOW_BYTES` |
| C-CONV | not applicable | no conversion method |
| C-GETTER | met | `Rate::before`, `after`, `parent_hertz` and `hertz`, with no `get_` prefix |
| C-ITER | not applicable | no collection type; `DEVICES` and `parts` are slices |
| C-ITER-TY | not applicable | no public iterator type |
| C-FEATURE | not applicable | no features |
| C-WORD-ORDER | met | `USED_WINDOW_BYTES` and the plan constants lead with their subject and end with their kind, and names carry their units |
| C-COMMON-TRAITS | not met | the seven value types derive no `Hash` (P1-1) |
| C-CONV-TRAITS | not applicable | no conversion between own types |
| C-COLLECT | not applicable | no collection |
| C-SERDE | not applicable | no serialized form |
| C-SEND-SYNC | met | every public type is plain data over integers, slices and the dependency's `Copy` types |
| C-GOOD-ERR | met | `Error` and `BringUpError` implement `Display` and `core::error::Error`, give each cause a variant, carry the refused word or index, are `#[non_exhaustive]` and derive `Clone`, `Copy`, `PartialEq` and `Eq` under §329 (one error convention for the library crates) rule 9 |
| C-NUM-FMT | not applicable | no numeric type of its own |
| C-RW-VALUE | not applicable | no reader or writer over a caller buffer |
| C-EVOCATIVE | not applicable | no macro |
| C-MACRO-ATTR | not applicable | no macro |
| C-ANYWHERE | not applicable | no macro |
| C-MACRO-VIS | not applicable | no macro |
| C-MACRO-TY | not applicable | no macro |
| C-CRATE-DOC | not met | the crate page gives no example (P1-2) |
| C-EXAMPLE | not met | no public item carries an example (P1-2) |
| C-QUESTION-MARK | not met | the README examples call `expect` and `expect_err`, and no example uses `?` (P1-2) |
| C-FAILURE | met | `bring_up`, `read_clock`, `read_reset` and `set_rate` each have an `# Errors` section, and no public function panics for the eight devices in the table; a caller's own plan of 256 or more clocks or resets overflows a `u8` count |
| C-LINK | met | items link to each other and to the dependency's types |
| C-METADATA | not met | the manifest has no `documentation` key and no `include` list; the package names 80 files (P1-3) |
| C-RELNOTES | met | `CHANGELOG.md` has an `Unreleased` section and the `0.1.0-pre.1` line |
| C-HIDDEN | met | the tests, the proofs and the compile-fail examples are private; nothing is `doc(hidden)` |
| C-SMART-PTR | not applicable | no smart pointer |
| C-CONV-SPECIFIC | not applicable | no conversion between types |
| C-METHOD | met | `Device` and `Rate` methods and the `Registers` methods take the receiver; no public free function |
| C-NO-OUT | met | no out-parameter; `Registers` is a caller-owned collaborator |
| C-OVERLOAD | not applicable | no operator |
| C-DEREF | not applicable | no `Deref` |
| C-CTOR | met | `Device::at` is a static associated function; `Device::set_rate` builds `Rate` |
| C-INTERMEDIATE | met | `Part` holds one plan and its domain, `Device` the table, and `Rate` the before and after words and rates |
| C-CALLER-CONTROL | met | the caller implements `Registers`, maps the windows and chooses the poll bound and the rate |
| C-GENERIC | met | the `Device` methods are generic over `impl Registers` |
| C-OBJECT | met | `Registers` is object safe, with `&self` and `&mut self` methods |
| C-NEWTYPE | met | `WindowName`, `Part`, `Device`, `Counts`, `Rate` and both errors are distinct types, and the identifiers use the dependency's `ClockId`, `ResetId` and `Plan` |
| C-CUSTOM-TYPE | met | `WindowName` is an enum, `Part` an enum of domain plans, and `Counts` and `Rate` structured values |
| C-BITFLAG | not applicable | no public bit mask or bitflag constant; the dependency's `ClockWord` holds the word's bits |
| C-BUILDER | not applicable | no type with many optional parts |
| C-VALIDATE | met | `Device::set_rate` checks the words and bounds the rate, the reads refuse an index past the device's own, and a `poll_limit` of zero polls once |
| C-DTOR-FAIL | not applicable | no destructor |
| C-DTOR-BLOCK | not applicable | no destructor |
| C-DEBUG | met | every public type derives `Debug` |
| C-DEBUG-NONEMPTY | met | each output names its type and fields |
| C-SEALED | met | `Registers` is the caller's implementation point, so it stays open; the crate has no other trait |
| C-STRUCT-PRIVATE | met | `Rate` keeps its fields private; `Device`, `Counts` and `BringUpError` keep public fields under 1330 D1 and §329 rule 4, and each is `#[non_exhaustive]` |
| C-NEWTYPE-HIDE | met | `Rate` hides its fields behind accessors, and `BringUpError` keeps its shape behind `#[non_exhaustive]` |
| C-STRUCT-BOUNDS | not applicable | no generic struct |
| C-STABLE | not met | the interface names types from `jh7110_clock_and_reset` 0.1.0, a 0.x crate (P2-1) |
| C-PERMISSIVE | met | MIT OR Apache-2.0, with both texts at the crate root |

Totals: 25 met, 6 not met, 23 not applicable.
