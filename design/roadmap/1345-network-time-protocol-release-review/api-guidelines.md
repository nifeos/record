# The API Guidelines checklist

An appendix to [the milestone](../1345-network-time-protocol-release-review.md), giving a verdict on each of the 54 items of the [Rust API Guidelines checklist](https://rust-lang.github.io/api-guidelines/checklist.html) for `partsfoundry/network_time_protocol` at `53ca3f0`. A finding named in a row is the block's.

| code | verdict | why |
|---|---|---|
| C-CASE | met | `Timestamp`, `ShortFormat`, `Interval`, `Packet`, `Sample`, `Reject`, `Query`, the constants and the methods follow the case rules |
| C-CONV | met | `from_bits`, `bits`, `from_unix`, `to_unix`, `from_ticks`, `ticks` and `to_bytes` use the standard conversion prefixes |
| C-GETTER | met | accessors such as `seconds`, `fraction`, `bits`, `nanoseconds`, `nonce` and `sent` carry no `get_` prefix |
| C-ITER | not applicable | no collection type; a packet is a fixed record |
| C-ITER-TY | not applicable | no public iterator type |
| C-FEATURE | not applicable | no features |
| C-WORD-ORDER | not met | `PACKET_BYTES`, `MAXIMUM_UNIX_SECONDS`, `DEFAULT_POLL_EXPONENT` and `MAXIMUM_ROOT_DISTANCE` put the subject first and the unit or kind last; `Reject` does not end in `Error` (P0-3) |
| C-COMMON-TRAITS | not met | `Packet`, `Sample`, `Query` and `Reject` lack `Hash` (P1-2) |
| C-CONV-TRAITS | not applicable | no conversion between the crate's own types; `Timestamp::since` returns an `Interval` |
| C-COLLECT | not applicable | no collection |
| C-SERDE | not applicable | no serialized form; the wire bytes are the RFC 5905 layout and the crate has no serde dependency |
| C-SEND-SYNC | met | every public type holds integers, arrays or values of those types, so all are `Send` and `Sync` |
| C-GOOD-ERR | not met | `Reject` lacks `Display` and `core::error::Error`, and `Timestamp::from_unix` answers `Option` (P0-2, P0-3) |
| C-NUM-FMT | not applicable | the three newtypes are wire values with unit accessors; the protocol defines no decimal display |
| C-RW-VALUE | not applicable | no reader or writer over a caller buffer; packets return fixed arrays |
| C-EVOCATIVE | not applicable | no macro |
| C-MACRO-ATTR | not applicable | no macro |
| C-ANYWHERE | not applicable | no macro |
| C-MACRO-VIS | not applicable | no macro |
| C-MACRO-TY | not applicable | no macro |
| C-CRATE-DOC | not met | the crate page gives no code example (P1-1) |
| C-EXAMPLE | not met | only `Reject` and `Query` carry an example among the public items (P1-1) |
| C-QUESTION-MARK | not met | both examples call `unwrap` and none uses `?` (P1-1) |
| C-FAILURE | not met | `Packet::parse`, `Query::accept` and `Timestamp::from_unix` lack `# Errors` sections (P0-2, P1-1) |
| C-LINK | met | items link to each other, to the constants and to the README and `docs/` pages |
| C-METADATA | met | the manifest has `include`; `documentation` is optional, and crates.io links docs.rs by default |
| C-RELNOTES | met | `CHANGELOG.md` has a `0.1.0-pre.1` section and a `BUGS` section |
| C-HIDDEN | met | the tests and Kani harnesses stay private; nothing is `doc(hidden)` |
| C-SMART-PTR | not applicable | no smart pointer |
| C-CONV-SPECIFIC | not applicable | no conversion between two crate types |
| C-METHOD | met | methods take `self`, `&self` or `&mut self`; constructors are associated functions |
| C-NO-OUT | met | no out-parameter; requests and packets return arrays |
| C-OVERLOAD | not applicable | no operator overload today; P2-1 proposes `Add`, `Sub` and `Neg` |
| C-DEREF | not applicable | no `Deref` |
| C-CTOR | met | `from_bits`, `from_unix`, `from_ticks` and `with_nonce` are named constructors |
| C-INTERMEDIATE | met | `Timestamp`, `ShortFormat`, `Interval`, `Packet` and `Sample` expose the intermediate values a caller holds |
| C-CALLER-CONTROL | met | the caller chooses the nonce, the poll, the local times, the socket and the clock policy |
| C-GENERIC | not applicable | no generic type parameter |
| C-OBJECT | not applicable | no trait |
| C-NEWTYPE | met | `Timestamp`, `ShortFormat` and `Interval` are distinct types over private integers |
| C-CUSTOM-TYPE | met | the time and packet values have their own types rather than bare tuples or arrays |
| C-BITFLAG | not applicable | `mode` and `leap` are wire field values, not a public bit mask type |
| C-BUILDER | not applicable | no type with many optional parts; `Query` has one optional poll setting |
| C-VALIDATE | not met | `Packet` and `Sample` expose public fields that a caller can set to any state (P0-1) |
| C-DTOR-FAIL | not applicable | no destructor |
| C-DTOR-BLOCK | not applicable | no destructor |
| C-DEBUG | met | every public type derives `Debug` |
| C-DEBUG-NONEMPTY | met | the derived output names the fields and prints values |
| C-SEALED | not applicable | no trait |
| C-STRUCT-PRIVATE | not met | `Packet` and `Sample` have public fields and no `#[non_exhaustive]` (P0-1) |
| C-NEWTYPE-HIDE | met | `Timestamp`, `ShortFormat` and `Interval` keep their single fields private |
| C-STRUCT-BOUNDS | not applicable | no generic struct with bounds |
| C-STABLE | met | no dependency, so no unstable or 0.x type appears in a signature |
| C-PERMISSIVE | met | MIT OR Apache-2.0, with both texts in the package |

Totals: 20 met, 9 not met, 25 not applicable.
