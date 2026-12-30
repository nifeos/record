---
status: BUILT
raised: 2026-12-26
built: 2026-12-30
delivered_by: partsfoundry/page_frames#21, partsfoundry/page_frames#26
milestone_dependencies: 1129, 1103
decision_dependencies: 329
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1336. `page_frames`: the release review's findings

*(The number and the slug are provisional.)*

The release review of `partsfoundry/page_frames` at commit `362e3fad6135e384b4494caa78449c7e803b7648`, version 0.1.0, under milestone 1129 (the combine review: each crate's interface against the best in its space), whose [block](1129-crate-interfaces-best-in-class.md) sets its form. The crate moved to partsfoundry after 1129 measured its scope and joins at its move. The baseline is milestone 1103 (`page_frames`: what an outside maintainer would fix before 0.1.0), [its block](1103-page-frames-outside-review.md), and the cleared package [`notes/crate-reviews/page-frames.md`](../../notes/crate-reviews/page-frames.md). The package, the bitmap design, the all-used start, the rounded-in and rounded-out range rules, and the ten Kani harnesses stay closed. The review reopens the public `Stats` fields, the two refusal paths that answer `Option`, the three provisional names, and one ratified parameter name, `bytes`.

Reuse: the prior-art table below and the outside review's reading of the Linux, FreeBSD, OpenBSD, seL4 and Zephyr allocators.

## The combine question

The verdict of the combine question is that the crate stays standalone. No comparator offers its combination of a borrowed bitmap, typed physical addresses, no `unsafe`, no allocation, and ten Kani proofs with falsification patches. The comparators serve different contracts: `buddy_system_allocator` owns free lists in a global allocator, `bitmap-allocator` allocates bit indices with no address type, and `free-list` owns ranges in a `SmallVec` and makes deallocation `unsafe`. `customizable-buddy` hands out raw pointers over memory that it takes through an unsafe call. None replaces `page_frames`, and none shares an interface shape with it. [The prior art](#prior-art) gives each difference.

## Finding status

- P0-1, `Stats` exposes public fields: Done, partsfoundry/page_frames@c96c9fd459b65b5af3e49ca969e3cd09891b6628 (partsfoundry/page_frames#21).
- P0-2, `try_aligned` answers `Option` for a refusal: Done, partsfoundry/page_frames@c96c9fd459b65b5af3e49ca969e3cd09891b6628 (partsfoundry/page_frames#21).
- P0-3, the contiguous allocations fold refusals into `None`: Done, partsfoundry/page_frames@c96c9fd459b65b5af3e49ca969e3cd09891b6628 (partsfoundry/page_frames#21).
- P1-1, three public names await a names round: Done, partsfoundry/page_frames@c96c9fd459b65b5af3e49ca969e3cd09891b6628 (partsfoundry/page_frames#21).
- P1-2, the value types lack traits: Done, partsfoundry/page_frames@c96c9fd459b65b5af3e49ca969e3cd09891b6628 (partsfoundry/page_frames#21).
- P1-3, the crate page and public items lack examples: Done, partsfoundry/page_frames@5a37bacdc383427db81fad04dd6af88111a97509 (partsfoundry/page_frames#26).
- P1-4, a span past `2^64` breaks the top frame: Done, partsfoundry/page_frames@5a37bacdc383427db81fad04dd6af88111a97509 (partsfoundry/page_frames#26).
- P1-5, the package ships repository files: Done, partsfoundry/page_frames@5a37bacdc383427db81fad04dd6af88111a97509 (partsfoundry/page_frames#26).
- P2-1, a 0.x dependency appears in every signature: Will not fix: ruled 2026-12-30 ([provisional](https://github.com/nifeos/record/pull/1081#issuecomment-8215049390)); condition 3 of [the 1.0.0 rule](../../notes/first-publish.md#from-0x-to-100) holds it for the 1.0 release.
- P2-2, allocation takes no placement or upper bound: Will not fix: ruled 2026-12-30 ([provisional](https://github.com/nifeos/record/pull/1081#issuecomment-8215049390)); it may follow 0.1.0 as a two-way addition.
- P2-3, no iterator over free frames or runs: Will not fix: ruled 2026-12-30 ([provisional](https://github.com/nifeos/record/pull/1081#issuecomment-8215049390)); it may follow 0.1.0 as a two-way addition.
- P2-4, contiguous allocation scans from frame 0 each call: Will not fix: ruled 2026-12-30 ([provisional](https://github.com/nifeos/record/pull/1081#issuecomment-8215049390)); it may follow 0.1.0 as a two-way fix.
- P2-5, the proof surface has gaps: Will not fix: ruled 2026-12-30 ([provisional](https://github.com/nifeos/record/pull/1081#issuecomment-8215049390)); it may follow 0.1.0 as a two-way addition.

## Open decisions

None; D1 to D4 carry rulings. D1 (private fields with `frames` and `used_frames` accessors) and D4 (the renames and `PhysicalAddressError`) are ruled 2026-12-27 (UTC) in [the ruling comment](https://github.com/partsfoundry/page_frames/pull/21#issuecomment-8127450339). D2 reads `Result<Self, PhysicalAddressError>` and D3 `Result<PageFrame, AllocateError>`, confirmed by [the second ruling](https://github.com/partsfoundry/page_frames/pull/21#issuecomment-8132529385) of the same day. Each is under [One-way doors](#one-way-doors).

## Goal

A stranger with a physical memory map picks this crate over the buddy, segment-tree and free-list crates and over writing an allocator beside an operating system. The allocator borrows the caller's bitmap, hands out typed `PageFrame` values, refuses bad requests with named errors, starts every frame used, and proves its invariants with Kani.

## What the review read and ran

[The appendix](1336-page-frames-release-review/what-was-checked.md) lists the files, commands, comparators and the comparison on each axis.
[The guidelines table](1336-page-frames-release-review/api-guidelines.md) marks all 54 items.

## Prior art

Measured from the crates.io API on 2026-12-26 (UTC). A stranger wants to allocate 4 KiB physical frames in a bare-metal program. Three Rust crates solve the same problem and rank by 90-day downloads; `free-list`, `frame-alloc` and `osdk-frame-allocator` sit below the third and do not rank. `x86_64` and `bootloader_api` serve neighboring problems, so they do not rank either, and `buddy-alloc` is a heap allocator and a neighbor. `memory_address_kinds` 0.1.0-pre.1 is the crate's dependency and has no crates.io release.

| crate or system | role | version read | total | 90 days | reverse dependencies | updated |
|---|---|---|---|---|---|---|
| `buddy_system_allocator` | ranked 1: buddy frame and heap allocator | 0.13.0 | 4,402,749 | 1,188,642 | 21 | 2026-03-30 |
| `customizable-buddy` | ranked 2: buddy allocator over interchangeable buddy lines | 0.0.4 | 178,282 | 89,496 | 25 | 2026-04-01 |
| `bitmap-allocator` | ranked 3: segment-tree bitmap allocator | 0.4.6 | 185,735 | 42,658 | 3 | 2026-06-03 |
| `free-list` | measured and read, not ranked: free-list page allocator | 0.3.4 | 145,711 | 21,311 | 0 | 2026-09-12 |
| `frame-alloc` | measured and read, not ranked: buddy frame allocator | 0.1.0 | 14,387 | 11,880 | 0 | 2026-07-28 |
| `osdk-frame-allocator` | measured, not read, not ranked: SDK frame allocator | 0.19.0 | 10,784 | 3,177 | 0 | 2026-10-12 |
| `x86_64` | neighbor and integration: typed frame and unsafe allocator trait | 0.15.5 | 6,634,763 | 1,269,472 | 86 | 2026-07-11 |
| `bootloader_api` | neighbor: boot memory map | 0.11.17 | 280,124 | 120,872 | 7 | 2026-07-27 |
| `buddy-alloc` | neighbor: heap allocator with a buddy list and a fast list | 0.6.0 | 575,829 | 64,065 | 7 | 2024-10-15 |

The `updated` column gives the publish date of the version read.

### What `page_frames` does better

- Than `buddy_system_allocator`: it borrows a caller-owned bitmap and allocates nothing, where `FrameAllocator` owns a `BTreeSet` per order and needs a global allocator. It hands out exact counts and typed `PageFrame` values, where the buddy rounds a request to a power of two and returns a bare frame number. It proves its invariants with Kani, which the buddy crate does not.
- Than `customizable-buddy`: it hands out typed `PageFrame` values over `PhysicalMemoryAddress`, has no `unsafe` in its interface and proves its invariants with Kani. `customizable-buddy` returns raw pointers and lengths with `align_order` and `size` arguments, marks `transfer` and `deallocate_layout` unsafe, and has no Kani proof.
- Than `bitmap-allocator`: it wraps the bitmap in a validated allocator with a base address, typed physical frames, bounds on every range, and ten Kani proofs. `bitmap-allocator` exposes a trait over bit indices, with bare `usize` inputs and no address type.
- Than `free-list`: it has no `unsafe` in its interface and no dependency beyond the address types. `free-list` depends on `smallvec` and `align-address`, can spill past N ranges into a global allocator, and makes `deallocate` unsafe. The page-range type of `free-list` is closer to a range allocator than a frame type.
- Than `frame-alloc`: it has no `unsafe`, no provenance trait and no metadata in managed memory. `frame-alloc` requires an unsafe `Provenance` strategy and keeps its bitmap in the pool, and its interface requires `unsafe` deallocation. The `frame-alloc` validation uses tests, Miri and TSan, while `page_frames` ships Kani proofs and falsification patches.
- Than `x86_64`, `bootloader_api` and `osdk-frame-allocator`: it stays architecture-neutral and stands alone, while `x86_64` types frames for x86 only, `bootloader_api` reports the boot memory map, and `osdk-frame-allocator` belongs to one SDK.
- Than every comparator: its range rules round usable memory inward and reserved memory outward.

## The items

Effort is XS (under half a day), S (half a day), M (a day or two) or L (longer). P0 changes a public item 0.1.0 would freeze. P1 lands before the first release, and P2 may follow.

### P0: the 0.1.0 interface

#### P0-1. `Stats` exposes public fields

Verified in source (C-STRUCT-PRIVATE).
`Stats` has public `frames` and `used_frames` fields and no `#[non_exhaustive]`. A caller can build `Stats { frames: 0, used_frames: 1 }`, and `free_frames` then underflows. A later field breaks every caller that builds or destructures the struct. `free-list` keeps `PageRange`'s fields private behind `start`, `end`, `len` and `pages`, and `x86_64` keeps `PhysFrame`'s address private behind `start_address` and `pfn`. Change: private fields with `const fn frames(&self) -> usize` and `const fn used_frames(&self) -> usize` accessors, beside `free_frames`, or another choice of D1. Door: one-way (D1). Effort: XS.

#### P0-2. `try_aligned` answers `Option` for a refusal

Verified in source (C-GOOD-ERR).
`PageFrame::try_aligned` returns `Option<Self>` and answers `None` for an unaligned address. Rule 1 of §329 (one error convention for the library crates) calls what the input decides a refusal. `x86_64` 0.15.5 returns `Result<PhysFrame, AddressNotAligned>` from `from_start_address` for the same check. Change: `Result<Self, AlignmentError>` with `# Errors` on `try_aligned`, and an `AlignmentError` struct marked `#[non_exhaustive]` whose `Display` reads `address is not frame-aligned` and which implements `core::error::Error`, `Debug`, `Clone`, `Copy`, `PartialEq` and `Eq`. Door: settled by §329 rule 1 (recorded as D2). Effort: S.

#### P0-3. The contiguous allocations fold refusals into `None`

Verified in source (C-GOOD-ERR, C-VALIDATE, C-FAILURE).
`alloc_contiguous(count)` answers `None` for `count == 0`, for `count > total`, and for a span with no run. `alloc_contiguous_aligned(count, align_frames)` answers `None` for those causes too, beside an alignment that is not a power of two and alignment multiplication that overflows. A caller cannot tell a bad request from exhausted memory, and rule 1 of §329 (one error convention for the library crates) calls an input decision a refusal. `frame-alloc` 0.1.0 returns `Result<usize, AllocError>` with `OutOfMemory`, `InvalidPageSize` and `RequestTooLarge`; `free-list` 0.3.4 validates its `PageLayout` before `allocate` returns `Result<PageRange, AllocError>`. Change: `alloc_contiguous` and `alloc_contiguous_aligned` return `Result<PageFrame, AllocError>` with `# Errors` sections. `AllocError` is a `#[non_exhaustive]` enum with variants `OutOfMemory`, `ZeroFrames`, `RequestTooLarge`, `AlignmentNotPowerOfTwo` and `AlignmentOverflow`, and it implements `Debug`, `Display`, `core::error::Error`, `Clone`, `Copy`, `PartialEq` and `Eq`. `alloc` keeps `Option<PageFrame>`, because a full pool is an absence with one cause. Door: settled by §329 rule 1 (recorded as D3). Effort: S.

### P1: before the first release

#### P1-1. Three public names await a names round

Verified in the package and the source.
`bitmap_size_bytes`, `alloc_contiguous_aligned` and `free_contiguous` carry `Name: provisional. The name may still change.` in `src/lib.rs`. They arrived after the 2026-11-20 (UTC) ruling that ratified the package's names. [`notes/crate-reviews/page-frames.md`](../../notes/crate-reviews/page-frames.md#names) lists them as provisional and asks for a names round, while condition 2 of the first-publish appendix reads met. Change: hold the names round of D4; the review recommends keeping all three spellings. Rename the `bytes` parameter of `mark_free` and `mark_used` to `size_bytes` (Names). Door: one-way (D4). Effort: XS.

#### P1-2. The value types lack traits

Verified in source (C-COMMON-TRAITS, C-DEBUG).
`Stats` derives `Debug`, `Clone`, `Copy`, `PartialEq` and `Eq` and no `Hash`. `PageFrameAllocator` implements no `Debug`. `PageFrame` derives eight common traits including `Hash`, and `free-list`'s `PageRange` and `x86_64`'s `PhysFrame` derive `Hash` beside the others. A caller cannot use a `Stats` as a map key or print an allocator in a test. Change: derive `Hash` on `Stats`, and give `PageFrameAllocator` a `Debug` that prints the base, total, used count and hint. Door: two-way. Effort: S.

#### P1-3. The crate page and public items lack examples

Verified in source (C-CRATE-DOC, C-EXAMPLE, C-QUESTION-MARK).
The crate page in `src/lib.rs` has no code example. Only `PageFrame` and `PageFrameAllocator` carry an `# Examples` section among 23 public items, so the methods, constants and `Stats` have none. The README's examples are not doctests, because the crate does not include the README in its documentation, and the `PageFrameAllocator` example calls `expect` where no example uses `?`. `free-list` 0.3.4 gives most public methods an example, and `x86_64` 0.15.5 gives `PhysFrame` and its constructors examples. Change: add a crate-level example, one example on each public item a caller starts from, and a doctest for the README. Use `?` in examples that return `Option` or `Result`. Door: two-way. Effort: S.

#### P1-4. A span past `2^64` breaks the top frame

Verified in source and by a run (C-VALIDATE, C-FAILURE).
`PageFrameAllocator::new` checks the base alignment and the bitmap size and never checks the span end. `whole_frames_in` and `page_frame_range` add the length with `u64::saturating_add`. Both clamp a range that ends at `2^64` to `u64::MAX`. `whole_frames_in` rounds that end down, so `mark_free` loses the last frame. `page_frame_range` rounds it up, so `mark_used` still covers it. A scratch binary showed that `mark_free` of the frame at `0xFFFF_FFFF_FFFF_F000` left no frame free, that two frames ending at `2^64` left one free, and that `new` accepted a span of three frames there. The Kani harnesses assume the span fits in a `u64`. Change: compute both range ends in `u128`, so a span ending at `2^64` keeps its last frame. Refuse in `new` any span whose last frame is past `u64::MAX`, with a panic stated under `# Panics`, and add a host test and a Kani harness for the top frame. Door: two-way, because no correct caller relies on a wrap. Effort: S.

#### P1-5. The package ships repository files

Verified by `cargo package --list --allow-dirty` (C-METADATA).
The list has 53 files, including `.github/`, `.githooks/`, `CODEOWNERS`, `CONTRIBUTING.md`, `SECURITY.md`, `_typos.toml`, `deny.toml`, `docs/`, `falsifications/` and `rustfmt.toml`. The manifest has a `documentation` key and no `include` list. `jh7110_watchdog` and `file_allocation_table` carry an `include` list that names the source, the tests and the falsification patches. Change: add an `include` list naming `/src/**`, `/tests/**`, `/falsifications/**`, `/README.md`, `/CHANGELOG.md`, `/LICENSE-APACHE` and `/LICENSE-MIT`. Door: two-way. Effort: XS.

### P2: may follow

The P2 items are in [the appendix](1336-page-frames-release-review/later-items.md). Each is a two-way fix or addition.

### Measured performance

On this Linux x86_64 host with an Intel Xeon Platinum 8160 CPU and rustc 1.101.0, in a scratch crate with the release profile, over 65,536 frames (256 MiB). The command is `cargo run --release --quiet`. The figures are the median of seven runs for one-frame operations and the median of five for runs of eight frames. Both include the loop's bookkeeping, and the comparators carry their own shapes.

| operation | `page_frames` | `bitmap-allocator` 0.4.6 | `buddy_system_allocator` 0.13.0 | `free-list` 0.3.4 |
|---|---|---|---|---|
| allocate one frame, all 65,536 | 9.97 ns | 21.29 ns | 122.45 ns | 38.81 ns |
| allocate and free one frame, 200,000 times | 18.51 ns | 35.21 ns | 40.69 ns | 34.97 ns |
| allocate 4,096 runs of 8 frames | 43,534.6 ns | 299.8 ns | 109.3 ns | 34.7 ns |
| free 4,096 runs of 8 frames | 44.8 ns | 50.4 ns | 58.3 ns | 28.5 ns |

The crate is fastest at one-frame allocation and frees a run about as fast as `bitmap-allocator` and slower than `free-list`. Its contiguous scan costs 43,534.6 ns per run against 109.3 ns for the leading comparator, because it starts at frame 0 on every call (P2-4). `largest_free_run` over 65,536 frames takes 147,450.2 ns, and no comparator exposes the same query. `buddy_system_allocator` rounds every request up to a power of two and needs a global allocator; `bitmap-allocator` returns bit indices; `free-list` returns page ranges with unsafe deallocation.

## One-way doors

- D1, the `Stats` fields (P0-1). Ruled 2026-12-27 (UTC): private fields with `const fn frames(&self) -> usize` and `const fn used_frames(&self) -> usize` accessors, as [the ruling](https://github.com/partsfoundry/page_frames/pull/21#issuecomment-8127450339) records. A private field can become public later, and a public one cannot become private.
- D2, the `try_aligned` refusal (P0-2). Confirmed 2026-12-27 (UTC) by [the second ruling](https://github.com/partsfoundry/page_frames/pull/21#issuecomment-8132529385): `Result<Self, PhysicalAddressError>`. The shape follows §329 rules 2, 4 and 9. Rule 10 asks a type for a bad value to name the value, so the error names the address.
- D3, the contiguous refusals (P0-3). Confirmed 2026-12-27 (UTC) by [the second ruling](https://github.com/partsfoundry/page_frames/pull/21#issuecomment-8132529385): `Result<PageFrame, AllocateError>` with the five variants. Rules 4, 5, 8 and 9 settle the enum's shape.
- D4, the names (P1-1). Ruled 2026-12-27 (UTC) in [the ruling](https://github.com/partsfoundry/page_frames/pull/21#issuecomment-8127450339): `alloc`, `alloc_contiguous` and `alloc_contiguous_aligned` become `allocate`, `allocate_contiguous` and `allocate_contiguous_aligned`; `AllocError` becomes `AllocateError`; the error of `PageFrame::try_aligned` is `PhysicalAddressError`; and `bitmap_size_bytes`, `free_contiguous`, `Stats::frames`, `Stats::used_frames` and the five variants stand as recommended. The names for P2-2 and P2-3 stay provisional.

## Names

The names that the 2026-11-20 (UTC) ruling ratified stand, except one parameter. The rule of 2026-12-09 (UTC) in [the naming guide](../naming.md#units) puts a quantity word before `_bytes`, and it covers parameters. The `bytes` parameter of `mark_free` and `mark_used` therefore becomes `size_bytes`, provisionally. A parameter name is no part of the interface that semver protects, so this is a two-way door. Three public names that the crate built later are provisional: `bitmap_size_bytes`, `alloc_contiguous_aligned` and `free_contiguous` (P1-1). [The appendix](1336-page-frames-release-review/provisional-names.md) lists them, the names this review adds and the names P2-2 and P2-3 propose. D4 asks for the round.

## Evidence for the shared decisions

[The appendix](1336-page-frames-release-review/shared-decisions.md) gives this crate's evidence for each shared decision.

## Follow-on

- **Done.** P0-1 to P0-3 and P1-1 to P1-5 in partsfoundry/page_frames#21 merged at `partsfoundry/page_frames@c96c9fd459b65b5af3e49ca969e3cd09891b6628` and partsfoundry/page_frames#26 merged at `partsfoundry/page_frames@5a37bacdc383427db81fad04dd6af88111a97509`, and the rulings for D1 to D4.
- **Recorded.** The P0 changes broke the interface of a crate that nife pins, so the pull request that made them in `partsfoundry/page_frames` carried the `needs-architect` label, under [the documentation standard](../tenets/documentation-standard.md#a-break-needs-an-architect).
- **Recorded.** P2-1 to P2-5 are ruled Will not fix for 0.1.0 provisionally and may follow 0.1.0 as two-way fixes and additions.
- **Recorded.** The first-publish appendix [1103](1103-page-frames-outside-review/first-publish.md) records condition 2 met, condition 3 met with this block as its source, and condition 4 met, its item 5c having no proposed break.

## Done when

The review closes once its P0 and P1 items read Done or Will not fix and `script/review-status` lists BUILT.

## BUGS

- The review ran no Kani, mutation, fuzz or bare-metal build; the crate's workflows and the 2026-12-23 stranger run carried those.
- The benchmark compares four crates with different request shapes, so the allocation and contiguous rows show each crate's contract and not a drop-in replacement.
- The crates.io figures move after the measurement date.
- The review read `memory_address_kinds` at its tag `v0.1.0-pre.1`; the crate has no published archive.

## Index row

The release review of `page_frames` against `buddy_system_allocator` 0.13.0, `customizable-buddy` 0.0.4, `bitmap-allocator` 0.4.6, `free-list` 0.3.4, `frame-alloc` 0.1.0, `osdk-frame-allocator` 0.19.0, `x86_64` 0.15.5, `bootloader_api` 0.11.17 and `buddy-alloc` 0.6.0. It finds that the crate stays standalone: it borrows its bitmap, carries typed physical frames, has no `unsafe` and proves its invariants with Kani. Three P0 items and five P1 items come before 0.1.0, and P0-1 to P0-3 and P1-1 to P1-5 are done. Five P2 items may follow, and D1 to D4 are ruled.
