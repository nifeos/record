# The API Guidelines checklist

An appendix to [the milestone](../1333-jh7110-audio-output-release-review.md), giving a verdict on
each of the 54 items of the [Rust API Guidelines
checklist](https://rust-lang.github.io/api-guidelines/checklist.html) for
`partsfoundry/jh7110_audio_output` at `b8f4e21`. A finding named in a row is the block's.

| code | verdict | why |
|---|---|---|
| C-CASE | met | `LoopingChain`, `control_word` and `VISIONFIVE_2_JACK` follow the case rules |
| C-CONV | met | `FieldStore::apply` returns a changed value of its own type, and no method converts between types |
| C-GETTER | met | `number`, `left`, `right` and `frames` carry no `get_` prefix |
| C-ITER | not applicable | no collection type; P2-1 asks for an iterator over the chain |
| C-ITER-TY | not applicable | no iterator type; P2-1 adds `Descriptors` |
| C-FEATURE | not applicable | no features |
| C-WORD-ORDER | met | `MAXIMUM_DIVIDER` and `DEFAULT_BLOCK_MILLISECONDS` keep the modifier before the noun |
| C-COMMON-TRAITS | not met | no value type derives `Hash`, and `FrameRun` and `Position` would add two more (P1-1) |
| C-CONV-TRAITS | not applicable | no value type converts to another |
| C-COLLECT | not applicable | no collection |
| C-SERDE | not applicable | register words and descriptors have no serialized form here |
| C-SEND-SYNC | met | every public type is plain data, so `Send` and `Sync` |
| C-GOOD-ERR | not met | `ChainError` folds causes, and `Ring::engine_at` answers `Finished` for a slot past the ring (P0-2, P0-12) |
| C-NUM-FMT | not applicable | no numeric type of its own |
| C-RW-VALUE | not applicable | no reader or writer; a caller stores the values |
| C-EVOCATIVE | not applicable | no macros |
| C-MACRO-ATTR | not applicable | no macros |
| C-ANYWHERE | not applicable | no macros |
| C-MACRO-VIS | not applicable | no macros |
| C-MACRO-TY | not applicable | no macros |
| C-CRATE-DOC | met | the crate page names its sources at pinned commits and explains the three modules |
| C-EXAMPLE | not met | no public item carries an example, and the crate page has none (P1-2) |
| C-QUESTION-MARK | not met | the README's example calls `unwrap`, and no example calls a function that returns a `Result` (P1-2) |
| C-FAILURE | met | `control_word`, `sample_rate_hertz`, `adjust`, `Geometry::new`, `Pad::new`, `StereoPads::new` and `LoopingChain::new` each carry an `# Errors` section, and no public function panics |
| C-LINK | met | items link to each other and to their sources |
| C-METADATA | not met | the manifest has no `include` list or `documentation` key (P1-3) |
| C-RELNOTES | met | `CHANGELOG.md` has a line for 0.1.0-pre.2 |
| C-HIDDEN | met | nothing is `doc(hidden)`; the private identifiers and the proof stay private |
| C-SMART-PTR | not applicable | no smart pointer |
| C-CONV-SPECIFIC | not applicable | no conversion between types |
| C-METHOD | not met | `control_word` and `sample_rate_hertz` take a bare divider and check it (P0-4) |
| C-NO-OUT | met | no out-parameter |
| C-OVERLOAD | not applicable | no operator |
| C-DEREF | not applicable | no `Deref` |
| C-CTOR | met | `Pad::new`, `StereoPads::new`, `Geometry::new`, `Ring::new` and `LoopingChain::new` |
| C-INTERMEDIATE | met | `adjust`, `nearest_divider` and `playback_configuration` hand back the intermediate values a driver stores |
| C-CALLER-CONTROL | met | the caller owns the region, the ring, the pads, the duty cycle and every limit |
| C-GENERIC | not applicable | no generic type; P0-9 recommends a layout value instead |
| C-OBJECT | not applicable | no trait |
| C-NEWTYPE | not met | a divider is a bare `u32`, a run and a position are bare pairs, and the chain's channel is fixed (P0-4, P0-5, P0-6) |
| C-CUSTOM-TYPE | not met | a run and a position are bare pairs, and `adjust` and `LoopingChain::new` take adjacent values of one type (P0-5, P0-6, P0-8, P0-9) |
| C-BITFLAG | met | `CONTROL_ENABLE`, `CONTROL_DUTY_CYCLE_SHIFT` and `CONTROL_DESCRIPTOR_VALID` are typed constants of the register's width |
| C-BUILDER | not applicable | no type with many optional parts; P0-9 recommends one |
| C-VALIDATE | met | constructors bound every divider, pad, channel, index and geometry, and `LoopingChain::new` checks its region |
| C-DTOR-FAIL | not applicable | no destructor |
| C-DTOR-BLOCK | not applicable | no destructor |
| C-DEBUG | met | every public type derives `Debug` |
| C-DEBUG-NONEMPTY | met | each output names its type and fields |
| C-SEALED | not applicable | no trait |
| C-STRUCT-PRIVATE | not met | `FieldStore` has public fields and cannot grow (P0-7) |
| C-NEWTYPE-HIDE | met | `Descriptor` and `LoopingChain` keep their fields private |
| C-STRUCT-BOUNDS | not applicable | no generic struct |
| C-STABLE | met | no dependencies |
| C-PERMISSIVE | met | MIT OR Apache-2.0 |

Totals: 20 met, 9 not met, 25 not applicable.
