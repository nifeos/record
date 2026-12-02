# The API Guidelines checklist

An appendix to [the milestone](../1211-pci-configuration-space-release-review.md), giving a verdict on each
of the 54 items of the [Rust API Guidelines checklist](https://rust-lang.github.io/api-guidelines/checklist.html)
for `partsfoundry/pci_configuration_space` at `911ec372`. A finding named in a row is the block's.

| code | verdict | why |
|---|---|---|
| C-CASE | met | `BusDeviceFunction`, `read_bars`, `COMMAND_BUS_MASTER_ENABLE` |
| C-CONV | met | `ecam_offset` and `requester_id` compute a value and claim no `as_`, `to_` or `into_` cost |
| C-GETTER | met | no `get_` prefix; `MsiCapability::data` returns an offset under a value's name (P0-12) |
| C-ITER | not applicable | no collection type |
| C-ITER-TY | not applicable | no iterator type; every sequence arrives through a callback (P0-3) |
| C-FEATURE | not applicable | no features |
| C-WORD-ORDER | met | `MsixCapability`, `MsiCapability`, `VirtualIoCapability`; `BarRefusal` takes the `Error` ending of §329 (one error convention for the library crates) under P0-4 |
| C-COMMON-TRAITS | not met | `BusDeviceFunction` has no `Display`, `Hash` or `Ord` (P1-4) |
| C-CONV-TRAITS | not applicable | no value type converts to another |
| C-COLLECT | not applicable | no collection |
| C-SERDE | not applicable | decoded register values have no serialized form of their own |
| C-SEND-SYNC | met | every public type is plain data, so `Send` and `Sync` |
| C-GOOD-ERR | not met | `BarRefusal` implements neither `Display` nor `core::error::Error` and reaches the caller through a closure (P0-4) |
| C-NUM-FMT | not applicable | no numeric type of its own |
| C-RW-VALUE | not applicable | no reader or writer in the standard library's sense |
| C-EVOCATIVE | not applicable | no macros |
| C-MACRO-ATTR | not applicable | no macros |
| C-ANYWHERE | not applicable | no macros |
| C-MACRO-VIS | not applicable | no macros |
| C-MACRO-TY | not applicable | no macros |
| C-CRATE-DOC | met | the crate page says what the crate decodes, what it refuses and where the two examples are |
| C-EXAMPLE | not met | seven public functions have none (P1-7) |
| C-QUESTION-MARK | not applicable | no public function returns a `Result`, so no example has an error to propagate |
| C-FAILURE | met | no public function returns a `Result` or panics; `read_bars` and `intx_interrupt_number` document what they do outside their contract |
| C-LINK | met | items link to each other and to the constants they read |
| C-METADATA | not met | description, license, repository, readme, keywords and categories are set; `documentation` and an `include` list are not (P1-6) |
| C-RELNOTES | met | `CHANGELOG.md` has one line for the unreleased first version |
| C-HIDDEN | met | nothing is `doc(hidden)`; the bus queue and the shared walk are private |
| C-SMART-PTR | not applicable | no smart pointer |
| C-CONV-SPECIFIC | not applicable | no conversion between types |
| C-METHOD | not met | `bridge_buses`, `read_bars`, `msi_capability` and `msix_capability` each take the function and its access as leading arguments (P0-2) |
| C-NO-OUT | not met | `read_bars` returns its refusals through a closure, and `walk` its functions (P0-3, P0-4) |
| C-OVERLOAD | not applicable | no operator |
| C-DEREF | not applicable | no `Deref` |
| C-CTOR | not met | `BusDeviceFunction` has no constructor; a caller writes the struct literal (P0-6) |
| C-INTERMEDIATE | met | `walk` hands over each function's header type and bridge buses, which `enumerate` drops |
| C-CALLER-CONTROL | met | the caller owns every access and names the buses it can read; nothing allocates |
| C-GENERIC | not met | the accessors are `&mut dyn FnMut` where a generic would take the same callers (P0-2) |
| C-OBJECT | not applicable | no trait |
| C-NEWTYPE | not met | `enumerate` hands over a vendor and a device as two `u16`s, and `intx_interrupt_number` takes a device and a pin as two `u8`s (P0-3, P0-8) |
| C-CUSTOM-TYPE | not met | `memory_window_32_bit` returns a bare `(u64, u64)` (P0-9) |
| C-BITFLAG | met | the command and message-control bits are `u16` constants of the register's width, combined with `\|` |
| C-BUILDER | not applicable | no type with many optional parts |
| C-VALIDATE | met | every function is total over what a device answers, and `read_bars` refuses a size it cannot trust |
| C-DTOR-FAIL | not applicable | no destructor |
| C-DTOR-BLOCK | not applicable | no destructor |
| C-DEBUG | met | every public type derives `Debug` |
| C-DEBUG-NONEMPTY | met | each output names its type and fields |
| C-SEALED | not applicable | no trait |
| C-STRUCT-PRIVATE | not met | eight structs have public fields and cannot grow (P0-5, P0-6) |
| C-NEWTYPE-HIDE | not applicable | no newtype |
| C-STRUCT-BOUNDS | not applicable | no generic struct |
| C-STABLE | met | no dependencies |
| C-PERMISSIVE | met | MIT OR Apache-2.0 |

Totals: 18 met, 11 not met, 25 not applicable.
