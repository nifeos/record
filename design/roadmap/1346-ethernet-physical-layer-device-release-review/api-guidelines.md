# The API Guidelines checklist

An appendix to [the milestone](../1346-ethernet-physical-layer-device-release-review.md), giving a verdict on each of the 54 items of the [Rust API Guidelines checklist](https://rust-lang.github.io/api-guidelines/checklist.html) for `partsfoundry/ethernet_physical_layer_device` at `61760cb`. A finding named in a row is the block's.

| code | verdict | why |
|---|---|---|
| C-CASE | met | `PhysicalLayerDeviceBusAddress`, `ClauseTwentyTwoRegister`, `ManageableDeviceAddress`, `ClauseFortyFiveRegister`, `ManagementDataIo` and the functions follow the case rules |
| C-CONV | met | `from_bits` and `to_bits` on the register values, and `new` and `get` on the four address types, use the standard conversion names |
| C-GETTER | met | `get`, `organizationally_unique_id`, `model_number` and `revision_number` carry no `get_` prefix; the bit accessors name their field |
| C-ITER | not applicable | no collection type; the crate exposes fixed register words |
| C-ITER-TY | not applicable | no public iterator type |
| C-FEATURE | not applicable | no features |
| C-WORD-ORDER | met | `PhysicalLayerDeviceBusAddress`, `ClauseTwentyTwoRegister`, `ManageableDeviceAddress`, `ClauseFortyFiveRegister` and the register types put the subject first |
| C-COMMON-TRAITS | met | every public type derives `Debug`, `Clone`, `Copy`, `PartialEq`, `Eq` and `Hash` |
| C-CONV-TRAITS | not met | the register values and `PhysicalLayerDeviceId` have no conversion to or from their integer (P2-6) |
| C-COLLECT | not applicable | no collection |
| C-SERDE | not applicable | no serialized form |
| C-SEND-SYNC | met | every public type holds a word or address, so all are `Send` and `Sync` |
| C-GOOD-ERR | not applicable | no error type of the crate; every fallible function returns the caller's bus error, bounded `Debug` by door G5b group 1 |
| C-NUM-FMT | not applicable | the register values offer no `\|` or `&`, and `to_bits` gives the integer, which prints in hexadecimal and binary |
| C-RW-VALUE | not applicable | no reader or writer over a caller buffer |
| C-EVOCATIVE | not applicable | no macro |
| C-MACRO-ATTR | not applicable | no macro |
| C-ANYWHERE | not applicable | no macro |
| C-MACRO-VIS | not applicable | no macro |
| C-MACRO-TY | not applicable | no macro |
| C-CRATE-DOC | not met | the crate page in `src/lib.rs` gives no example and carries the README only as `ReadmeExamples` (P1-2) |
| C-EXAMPLE | not met | no public item carries an `# Examples` section (P1-2) |
| C-QUESTION-MARK | not met | the README examples call `unwrap` on `PhysicalLayerDeviceBusAddress::new(0)` (P1-2) |
| C-FAILURE | met | all nine fallible functions and four trait methods carry `# Errors`, and no public function panics |
| C-LINK | not met | no doc comment links a register constant or the README, and `read_link` names `Link::Down` twice without a link (P1-2) |
| C-METADATA | not met | no `documentation` key and no `include` list; 54 files ship (P1-1) |
| C-RELNOTES | met | `CHANGELOG.md` has an `0.1.0-pre.1` section |
| C-HIDDEN | met | the tests and Kani harness stay private; nothing is `doc(hidden)` |
| C-SMART-PTR | not applicable | no smart pointer |
| C-CONV-SPECIFIC | met | `from_bits` and `to_bits` convert a register word to and from its typed value |
| C-METHOD | met | methods take `self`, `&self` or `&mut self`, and constructors are associated functions |
| C-NO-OUT | met | no out-parameter; reads return `Result<u16, B::Error>` or `Result<T, B::Error>` |
| C-OVERLOAD | not applicable | no operator overload |
| C-DEREF | not applicable | no `Deref` |
| C-CTOR | met | `new` on the four addresses and `from_bits` on each register value are named constructors |
| C-INTERMEDIATE | met | the register values and `PhysicalLayerDeviceId` expose the intermediate values a caller holds |
| C-CALLER-CONTROL | met | the caller owns the bus, chooses the function and drives each read and write |
| C-GENERIC | met | `read_register`, `write_register`, `modify_register` and the functions accept `B: ManagementDataIo + ?Sized` |
| C-OBJECT | met | `ManagementDataIo` works as `dyn ManagementDataIo<Error = E>` |
| C-NEWTYPE | met | the four address types and each register value are distinct types over private integers |
| C-CUSTOM-TYPE | met | the addresses and register values have their own types rather than bare integers |
| C-BITFLAG | not applicable | hand-written register newtypes with typed accessors; door G5a |
| C-BUILDER | not applicable | each register value has its `with_` setters and no builder type |
| C-VALIDATE | met | the three address constructors refuse values over 31, and `RegisterLocation` and `ProtocolSelector` are `#[non_exhaustive]` |
| C-DTOR-FAIL | not applicable | no destructor |
| C-DTOR-BLOCK | not applicable | no destructor |
| C-DEBUG | met | every public type derives `Debug` |
| C-DEBUG-NONEMPTY | met | the derived output names the fields and prints values |
| C-SEALED | met | `RegisterValue` is sealed; `ManagementDataIo` is a driver trait open on purpose |
| C-STRUCT-PRIVATE | met | every register value and `PhysicalLayerDeviceId` keeps its field private |
| C-NEWTYPE-HIDE | met | each newtype keeps its single field private behind constructors and accessors |
| C-STRUCT-BOUNDS | not applicable | no generic struct with bounds |
| C-STABLE | not met | the interface names `Link` and `MegabitsPerSecond` from `ethernet_link_state` 0.1.0-pre.1, a 0.x crate (P2-4) |
| C-PERMISSIVE | met | `(MIT OR Apache-2.0) AND BSD-2-Clause` |

Totals: 26 met, 7 not met, 21 not applicable.
