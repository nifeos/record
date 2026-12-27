# The API Guidelines checklist

An appendix to [the milestone](../1344-ethernet-link-state-release-review.md), giving a verdict on
each of the 54 items of the [Rust API Guidelines
checklist](https://rust-lang.github.io/api-guidelines/checklist.html) for
`partsfoundry/ethernet_link_state` at `af1b093`. A finding named in a row is the block's.

| code | verdict | why |
|---|---|---|
| C-CASE | met | `Link`, `Up`, `MegabitsPerSecond`, `Duplex`, `Down`, `Half`, `Full`, `new`, `speed`, `duplex` and `get` follow the case rules |
| C-CONV | not applicable | no `as_`, `to_` or `into_` method; the crate has no conversion of its own |
| C-GETTER | met | no method carries a `get_` prefix; `MegabitsPerSecond::get` is the newtype getter, as `NonZero::get` |
| C-ITER | not applicable | no collection type |
| C-ITER-TY | not applicable | no iterator type |
| C-FEATURE | not applicable | no Cargo features |
| C-WORD-ORDER | met | `ethernet_link_state`, `MegabitsPerSecond`, `Link`, `Up` and `Duplex` put the thing before its kind or unit |
| C-COMMON-TRAITS | met | every type derives `Debug`, `Clone`, `Copy`, `PartialEq`, `Eq` and `Hash`; `MegabitsPerSecond` also derives `PartialOrd` and `Ord` |
| C-CONV-TRAITS | not met | no `From` or `TryFrom` between `MegabitsPerSecond` and `u32` (P2-1) |
| C-COLLECT | not applicable | no collection |
| C-SERDE | not applicable | no serialized form |
| C-SEND-SYNC | met | all four types hold plain data, so all are `Send` and `Sync` |
| C-GOOD-ERR | not applicable | no error type and no fallible public function; `Option` marks an unknown speed or duplex |
| C-NUM-FMT | not applicable | `MegabitsPerSecond` is a quantity type, which the guideline says probably needs no bit formatters |
| C-RW-VALUE | not applicable | no reader or writer type |
| C-EVOCATIVE | not applicable | no macro |
| C-MACRO-ATTR | not applicable | no macro |
| C-ANYWHERE | not applicable | no macro |
| C-MACRO-VIS | not applicable | no macro |
| C-MACRO-TY | not applicable | no macro |
| C-CRATE-DOC | met | the crate page in `src/lib.rs` states the contract and gives two worked examples |
| C-EXAMPLE | not met | only the crate page, `Up` and `MegabitsPerSecond` give an example; `Link`, `Duplex` and the five methods give none (P1-2) |
| C-QUESTION-MARK | met | no example calls `unwrap`, and no public function returns `Result` |
| C-FAILURE | met | no public function panics, and no function can fail |
| C-LINK | met | items link to each other and to `Link`, `Up`, `MegabitsPerSecond`, `Duplex` and `None` |
| C-METADATA | not met | the manifest lacks `documentation` and an `include` list; the package ships 48 files (P1-1) |
| C-RELNOTES | met | `CHANGELOG.md` has an `0.1.0-pre.1` section with the first version |
| C-HIDDEN | met | the tests and proofs stay private, and nothing is `doc(hidden)` |
| C-SMART-PTR | not applicable | no smart pointer |
| C-CONV-SPECIFIC | not applicable | no conversion between types |
| C-METHOD | met | the constructors and accessors act on their own value or take the values they report |
| C-NO-OUT | met | no out-parameter; constructors and accessors return their values |
| C-OVERLOAD | not applicable | no operator overload |
| C-DEREF | not applicable | no `Deref` |
| C-CTOR | met | `Up::new` and `MegabitsPerSecond::new` construct, and the enums have their variants |
| C-INTERMEDIATE | not applicable | no multi-step computation with intermediate values |
| C-CALLER-CONTROL | met | the caller chooses the rate, duplex and link state and owns every value |
| C-GENERIC | not applicable | no generic type or function |
| C-OBJECT | not applicable | no trait |
| C-NEWTYPE | met | `MegabitsPerSecond` is a distinct type over its private `u32` |
| C-CUSTOM-TYPE | met | the API takes `MegabitsPerSecond`, `Duplex`, `Up` and `Link`, never a primitive rate |
| C-BITFLAG | not applicable | no bit flag constant |
| C-BUILDER | not applicable | no type with optional parts |
| C-VALIDATE | met | every `u32` is a valid rate, and no constructor admits an invalid value |
| C-DTOR-FAIL | not applicable | no destructor |
| C-DTOR-BLOCK | not applicable | no destructor |
| C-DEBUG | met | every public type derives `Debug` |
| C-DEBUG-NONEMPTY | met | the derived output names every variant and field, and the tests assert it |
| C-SEALED | not applicable | no trait |
| C-STRUCT-PRIVATE | met | `Up` and `MegabitsPerSecond` keep every field private |
| C-NEWTYPE-HIDE | met | `MegabitsPerSecond` hides its `u32` behind `get` |
| C-STRUCT-BOUNDS | not applicable | no generic struct with bounds |
| C-STABLE | met | no dependencies |
| C-PERMISSIVE | met | MIT OR Apache-2.0, with both texts at the crate root |

Totals: 24 met, 3 not met, 27 not applicable.
