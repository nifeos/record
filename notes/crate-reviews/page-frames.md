# Review package: `page_frames`

*Name: provisional, minted by lane 1103-renames-package. The `page_frames` package of
[crate-reviews.md](../crate-reviews.md), in its own file because the packages together outgrow the
page.*

This package holds the crate's public names ruled on 2026-11-20 (UTC) and 2026-12-27 (UTC), and the clearance of the
crate for its move to its own repository. It follows
[milestone 1103 (what an outside maintainer would fix before 0.1.0)](../../design/roadmap/1103-page-frames-outside-review.md)
and describes the crate as `main` plus this branch leaves it.

## In one paragraph

A physical page frame allocator. It manages a bitmap of one bit per 4 KiB frame over a span of RAM,
and the caller lends the bitmap, so the crate needs no allocator of its own. Every frame starts
used, and boot code declares frames free from the memory map, so an unknown address is never
handed out. It allocates single frames and contiguous runs for direct memory access, frees them,
reports the longest free run (free frames and contiguity are different numbers) and reports counts.
The crate is `no_std` with no dependency, `#![forbid(unsafe_code)]`, and has ten Kani harnesses,
each with a falsification patch. Nothing in it points back into nife. The public names ruled on
2026-11-20 (UTC) and 2026-12-27 (UTC) are ratified.

## Identity

| item | value |
|---|---|
| crate | `page_frames`, ratified 2026-08-23 (a kernel-dependency crate naming review) |
| version | `0.1.0`; no tag |
| edition, `rust-version` | 2024; `rust-version = "1.87"`, the first release with `u64::is_multiple_of` in a `const fn` |
| license | `MIT OR Apache-2.0`, with `LICENSE-MIT` and `LICENSE-APACHE` beside the manifest |
| `publish` | `false` |
| dependencies | none |
| size | `src/lib.rs` of 798 lines (the library and its Kani harnesses) and `tests/allocator.rs` of 563 lines |
| layout | no identity values: the crate is in-process logic and has no wire format, magic or interface number |

## Who in nife depends on it

Two crates, each by a git pin (`nifeos/nife#5064`) with `version = "0.1.0"`: `kernel` and
`system_tests`. In `kernel`, only `kernel/src/memory.rs` uses the allocator (`PageFrameAllocator`).
The other files that mention the crate (55 in all, outside the crate) use `FRAME_BYTES` and
`PageFrame::from_physical_address`. No program in `components`, no other crate, no fuzz target
and no tool depends on it. In nife's tooling, `.cargo/mutants-baseline.txt` and
`helpers/trust_boundary_crates.tsv` keep a row for it.

What references back into nife from the crate: nothing. The manifest writes its own `license`,
`lints` and `rust-version`.

## The bar for leaving

The rule is that a crate leaves only if it is publishable or used by more than one repository.
Today the only consumers are the kernel and `system_tests`, both in this repository, so the second
test does not hold and the crate leaves only on the first. The case for publishable: it is a
general bitmap frame allocator with no `unsafe`, no nife vocabulary in its code, no dependency, a
borrowed bitmap, contiguous-run allocation and ten proofs. The case against: nothing outside
nife uses it yet, and a kernel-specific allocator is a small crate a stranger may prefer to
write. The architect weighs these; this package does not.

## What was run

| check | result |
|---|---|
| `cargo test -p page_frames` | 25 host tests pass; no doctest |
| `cargo clippy -p page_frames --all-targets -- -D warnings` | no warning |
| `cargo doc -p page_frames --no-deps` with `RUSTDOCFLAGS=-D warnings` | no warning |
| `cargo build -p page_frames --lib` for `aarch64-unknown-none-softfloat`, `x86_64-unknown-none`, `riscv64imac-unknown-none-elf` | passes on all three |
| a copy outside the tree, with the manifest's `license` and `lints` written out, `cargo test` on 1.87.0 and on 1.88.0 | 25 host tests pass on both |
| `cargo miri test -p page_frames` | 25 host tests pass |
| `cargo kani -p page_frames` | 9 harnesses verified, 0 failures, 1 min 51 s, 476 MB peak; the slowest is `the_used_count_is_the_number_of_set_bits` at 50 s |
| the falsification patches (`patch -p1 --dry-run -F0`) | each of the nine applies at no offset |
| `script/crate-standalone --no-kani page_frames` | seven failures, all the move lane's (see below); the build passes on the host and three targets |
| `script/crate-move --dry-run` | stages; four findings, all for the move lane. There is no README. The manifest inherits from the workspace, so `cargo generate-lockfile` fails in the copy. The licenses are absent. The scaffolded README exceeds the prose caps until it is written |
| `script/names page_frames` and `python3 helpers/name_release.py --draft page_frames` | the crate name ratified; 21 names, all ratified |
| the template's naming checks (`question_shape`, `contract_names`, `spelled_out`, `unit_symbols`, `register_names`, `british_spelling`) | each judges 120 names and refuses none |
| `abbreviations` (report only) | finds one component, `allocator`, eight times, which its word list does not hold; open question 2 accepts the word |

Not run, and so not claimed: a mutation census, which runs only between 08:00 and 13:00 UTC; the
baseline row (101 caught, 3 missed, 1 timeout, 12 unviable) predates the renames, which change no
logic. `cargo-semver-checks` has no baseline for a first release. The stranger test and the
template's workflows run in the new repository.

## Public API

| kind | items |
|---|---|
| constant | `FRAME_BYTES` (4096) |
| a frame | `PageFrame`: `from_physical_address`, `try_aligned` (returns `Result<Self, PhysicalAddressError>`), `containing`, `physical_address` |
| counts | `Stats` with private fields behind `frames()` and `used_frames()` accessors, and `free_frames()` |
| errors | `PhysicalAddressError`, the error of `try_aligned`; `AllocateError` (`OutOfMemory`, `ZeroFrames`, `RequestTooLarge`, `AlignmentNotPowerOfTwo`, `AlignmentOverflow`), the error of the contiguous allocations |
| the allocator | `PageFrameAllocator<'a>`: `bitmap_size_bytes`, `page_frames_in`, `page_frames_covering`, `new(base, total, bitmap)`, `stats`, `mark_free(start, size_bytes)`, `mark_used(start, size_bytes)`, `allocate`, `allocate_contiguous(count)` and `allocate_contiguous_aligned`, the last two returning `Result<PageFrame, AllocateError>`, `largest_free_run`, `free`, `free_contiguous`, `is_used` |

No nife type, capability or handoff appears in a public signature.

What a stranger may find surprising:

- The allocator starts with every frame used. `mark_free` frees only whole frames inside the
  range, and `mark_used` claims every frame the range touches. An edge mistake wastes a frame
  and never hands out a held one.
- `from_physical_address` panics on an unaligned address; `try_aligned` returns
  `Result<Self, PhysicalAddressError>` and `containing` rounds down.
- `page_frames_in` is the whole frames in a span and `page_frames_covering` rounds up.
- `free` panics on a frame that is already free (a double free) and on a frame outside the span;
  `free_contiguous` panics on the same two cases for a run. The allocator's bitmap records one
  bit per frame, used or free, and not how a frame became used, so `free` and `free_contiguous`
  cannot refuse a frame that `new` left used or `mark_used` reserved. A caller frees only frames
  an allocation returned, one at a time with `free` or as a run with `free_contiguous`.

## Proofs

Ten Kani harnesses, each with a falsification patch. They prove that an allocated frame is aligned and in range. Two allocations differ. A contiguous run was free and is now used, and an aligned run is also aligned. `mark_free` frees only whole frames inside its range, and `mark_used` claims exactly the frames it touches. The used count is the number of set bits. `index_of` inverts frame addressing, `bitmap_size_bytes` covers every frame and `containing` rounds down within a frame. Each patch breaks the property
it names and fails its harness.

## Names

Ratified 2026-11-20 (UTC): every public name as it stood then, as built, except the names the
2026-12-27 (UTC) ruling renames. The rename lane applied the two rulings of 2026-11-19 UTC and
2026-11-14 UTC and the two-way renames of item 8, with no alias of an old spelling.

Ratified 2026-12-27 (UTC), in [the ruling comment](https://github.com/partsfoundry/page_frames/pull/21#issuecomment-8127450339):
the fields of `Stats` are private behind the const accessors `frames` and `used_frames`; `alloc`,
`alloc_contiguous` and `alloc_contiguous_aligned` become `allocate`, `allocate_contiguous` and
`allocate_contiguous_aligned`; `AllocError` becomes `AllocateError` with the variants `OutOfMemory`,
`ZeroFrames`, `RequestTooLarge`, `AlignmentNotPowerOfTwo` and `AlignmentOverflow`; the error of
`PageFrame::try_aligned` is `PhysicalAddressError`; and `bitmap_size_bytes` and `free_contiguous`
stand as the review recommended. The naming rule of 2026-12-09 (UTC) makes the parameter `bytes` of
`mark_free` and `mark_used` `size_bytes`. Every public name is ratified.

| item | kind | spelling and reason | status |
|---|---|---|---|
| `page_frames` | crate | ratified 2026-08-23 | ratified |
| `FRAME_BYTES` | constant | unit on the name, as `PAGE_BYTES` does elsewhere in the tree (was `FRAME_SIZE`) | ratified |
| `PageFrame` | struct | the standard term; also the kernel's capability name | ratified |
| `PageFrame::from_physical_address` | function | spelled out (was `from_addr`) | ratified |
| `PageFrame::try_aligned` | function | returns `Result<Self, PhysicalAddressError>` on an unaligned address | ratified 2026-12-27 (UTC) |
| `PageFrame::containing` | function | rounds down to the frame holding an address; kept | ratified |
| `PageFrame::physical_address` | function | spelled out (was `addr`) | ratified |
| `PhysicalAddressError` | struct | the error of `try_aligned`, named after the value; was `AlignmentError` | ratified 2026-12-27 (UTC) |
| `Stats` | struct | counts of frames | ratified |
| `Stats::frames`, `Stats::used_frames` | accessors | const accessors over private fields, the unit is the frame (were fields `total`, `used`) | ratified 2026-12-27 (UTC) |
| `Stats::free_frames` | function | free count (was `free`) | ratified |
| `PageFrameAllocator` | struct | names what it allocates; the abbreviations helper accepts `allocator` | ratified |
| `bitmap_size_bytes` | function | bytes of bitmap for a frame count (was `bitmap_bytes`) | ratified 2026-12-27 (UTC) |
| `page_frames_in` | function | whole frames in a span of bytes; parameter `span_bytes` | ratified |
| `page_frames_covering` | function | frames a span reaches, rounding up; provisional block from item 9 | ratified |
| `new` | function | construction from the base, the total and a lent bitmap | ratified |
| `stats` | function | the counts | ratified |
| `mark_free`, `mark_used` | functions | parameters `start` and `size_bytes` (was `bytes`) | ratified |
| `allocate`, `allocate_contiguous` | functions | `allocate` is the std spelling for allocation; renamed 2026-12-27 (UTC) | ratified 2026-12-27 (UTC) |
| `allocate_contiguous_aligned` | function | returns `Result<PageFrame, AllocateError>`; renamed 2026-12-27 (UTC) | ratified 2026-12-27 (UTC) |
| `AllocateError` | enum | the refusal of the contiguous allocations, with `OutOfMemory`, `ZeroFrames`, `RequestTooLarge`, `AlignmentNotPowerOfTwo` and `AlignmentOverflow`; was `AllocError` | ratified 2026-12-27 (UTC) |
| `largest_free_run` | function | the longest run of free frames | ratified |
| `free`, `is_used` | functions | free one frame; the used state of a frame, `None` outside the span | ratified |
| `free_contiguous` | function | free a contiguous run | ratified 2026-12-27 (UTC) |

Private names renamed with them: `is_index_used` (was `get`, which the template's `question_shape`
gate refused), the harness locals `bitmap`, `allocator`, `first` and `second`, and the test
`an_unaligned_physical_address_is_refused_without_a_panic`.

## License

`MIT OR Apache-2.0`, written in the manifest, with both texts in the crate directory. The crate
adapts no source from elsewhere. The design follows the common bitmap allocator and borrows
no text.

## What still blocks

The move landed in `nifeos/nife#5064`: `partsfoundry/page_frames` stands at
`1554790c81baffbe94d0bb292bbf494729d944b9` as `publish = false`, with no tag and no publication, and
nife pins it by `rev`. The remaining work is in the crate repository:

| item | owner |
|---|---|
| Run the stranger test and record its date in `docs/stranger-test.md`. | crate repository |
| Bring the weekly workflow to green (`partsfoundry/page_frames#2`). | crate repository |
| Bring the first scheduled run of the `mutation` workflow to green. | crate repository |

## Open questions

1. Whether the crate leaves at all, given that only the kernel and `system_tests` use it: it leaves,
   so the proofs and the falsification patches run in a repository whose gates a stranger can read.
   Approved: repository `nifeos/page_frames` as `publish = false`, with no tag and no publish.
2. Whether the abbreviations helper's word list gains `allocator`: it does. The helper comes
   from `partsfoundry/crate-workflows` (a vendored copy), so the word and the helper's selftest land there and the pin
   moves to that commit.

## Recommendation

Cleared for the move on 2026-11-20 (UTC) and moved to `partsfoundry/page_frames` on
2026-12-18 (UTC), as `publish = false`, with no tag and no publication.
