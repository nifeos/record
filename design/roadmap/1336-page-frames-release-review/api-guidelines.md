# The API Guidelines checklist

An appendix to [the milestone](../1336-page-frames-release-review.md), giving a verdict on each of the 54 items of the [Rust API Guidelines checklist](https://rust-lang.github.io/api-guidelines/checklist.html) for `partsfoundry/page_frames` at `362e3fa`. A finding named in a row is the block's.

| code | verdict | why |
|---|---|---|
| C-CASE | met | `PageFrame`, `PageFrameAllocator`, `FRAME_BYTES` and `alloc_contiguous_aligned` follow the case rules |
| C-CONV | not applicable | no `as_`, `to_` or `into_` conversion; `physical_address` is a getter and the constructors are `const` |
| C-GETTER | met | `physical_address` and `free_frames` carry no `get_` prefix |
| C-ITER | not applicable | no collection type; the caller owns the bitmap |
| C-ITER-TY | not applicable | no public iterator type (P2-3) |
| C-FEATURE | not applicable | no features |
| C-WORD-ORDER | met | `FRAME_BYTES`, `bitmap_size_bytes`, `page_frames_covering` and `alloc_contiguous_aligned` put the subject first and the unit or kind last |
| C-COMMON-TRAITS | not met | `Stats` lacks `Hash` (P1-2) |
| C-CONV-TRAITS | not applicable | no conversion between the crate's own types; `PageFrame` reads its address through a `const` getter and `memory_address_kinds` offers no `From` or `Into` by design |
| C-COLLECT | not applicable | no collection |
| C-SERDE | not applicable | no serialized form |
| C-SEND-SYNC | met | `PageFrame` and `Stats` are plain data, and `PageFrameAllocator` holds `&mut [u8]` and integers, so all are `Send` and `Sync` |
| C-GOOD-ERR | not met | the crate has no error type; `try_aligned` and the contiguous allocations answer `Option` for refusals (P0-2, P0-3) |
| C-NUM-FMT | not applicable | no numeric type of its own; `PageFrame` prints through the dependency's hexadecimal `Debug` |
| C-RW-VALUE | not applicable | no reader or writer over a caller buffer; the bitmap is allocator state |
| C-EVOCATIVE | not applicable | no macro |
| C-MACRO-ATTR | not applicable | no macro |
| C-ANYWHERE | not applicable | no macro |
| C-MACRO-VIS | not applicable | no macro |
| C-MACRO-TY | not applicable | no macro |
| C-CRATE-DOC | not met | the crate page gives no example (P1-3) |
| C-EXAMPLE | not met | two of 23 public items carry an example (P1-3) |
| C-QUESTION-MARK | not met | the `PageFrameAllocator` example calls `expect`, and none uses `?` (P1-3) |
| C-FAILURE | not met | `alloc` and `alloc_contiguous` do not state when they answer `None`; P0-2 and P0-3 add `Result` entry points that need `# Errors`; `new` does not document a span past `2^64` (P1-4) |
| C-LINK | met | items link to each other and to `PhysicalMemoryAddress` |
| C-METADATA | not met | the manifest has every metadata key including `documentation`, but no `include` list; the package ships 53 files (P1-5) |
| C-RELNOTES | met | `CHANGELOG.md` has an `Unreleased` section with one entry per change |
| C-HIDDEN | met | the tests and proofs stay private; nothing is `doc(hidden)` |
| C-SMART-PTR | not applicable | no smart pointer |
| C-CONV-SPECIFIC | not applicable | no conversion between types |
| C-METHOD | met | `PageFrame`, `Stats` and `PageFrameAllocator` methods take `self`, `&self` or `&mut self`; the three frame-arithmetic functions are associated functions |
| C-NO-OUT | met | no out-parameter; the borrowed bitmap is the allocator's caller-owned state |
| C-OVERLOAD | not applicable | no operator |
| C-DEREF | not applicable | no `Deref` |
| C-CTOR | met | `PageFrame::from_physical_address`, `try_aligned` and `containing` construct a frame; `PageFrameAllocator::new` constructs an allocator |
| C-INTERMEDIATE | met | `PageFrame`, `Stats` and `PageFrameAllocator` expose the intermediate values a caller holds |
| C-CALLER-CONTROL | met | the caller owns the bitmap, chooses the base, total and ranges, and decides each request (P2-2 adds placement) |
| C-GENERIC | not applicable | no generic type parameter; `PageFrameAllocator` carries a lifetime only |
| C-OBJECT | not applicable | no trait |
| C-NEWTYPE | met | `PageFrame` is a distinct type over `PhysicalMemoryAddress`; `Stats` holds named counts; addresses stay typed |
| C-CUSTOM-TYPE | met | `PageFrame` is a newtype and `Stats` a structured value |
| C-BITFLAG | not applicable | no public bit mask or flag constant |
| C-BUILDER | not applicable | no type with many optional parts |
| C-VALIDATE | not met | `new` accepts a span past the 64-bit address space (P1-4), and the contiguous allocations fold a bad request into `None` (P0-3) |
| C-DTOR-FAIL | not applicable | no destructor |
| C-DTOR-BLOCK | not applicable | no destructor |
| C-DEBUG | not met | `PageFrameAllocator` implements no `Debug` (P1-2) |
| C-DEBUG-NONEMPTY | met | the derived `Stats` output names the fields, and `PageFrame` prints its address in hexadecimal |
| C-SEALED | not applicable | no trait |
| C-STRUCT-PRIVATE | not met | `Stats` has two public fields and no `#[non_exhaustive]` (P0-1) |
| C-NEWTYPE-HIDE | met | `PageFrame` hides its address and keeps the alignment invariant; `PageFrameAllocator` keeps every field private |
| C-STRUCT-BOUNDS | not applicable | no generic struct with bounds |
| C-STABLE | not met | `PhysicalMemoryAddress` from `memory_address_kinds` 0.1.0-pre.1 appears in every signature (P2-1) |
| C-PERMISSIVE | met | MIT OR Apache-2.0, with both texts at the crate root |

Totals: 17 met, 11 not met, 26 not applicable.
